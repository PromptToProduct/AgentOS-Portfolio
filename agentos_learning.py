"""Evaluate, promote, and roll back local classifiers for synthetic tickets."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from math import log
import sqlite3

import agentos
from agentos_knowledge import retrieve, terms

TRAINING = [
    ("Wi-Fi offline blocks work", "network", "high"),
    ("Router offline and work blocked", "network", "high"),
    ("Wireless is slow but usable", "network", "medium"),
    ("Monitor power failure blocks work", "hardware", "high"),
    ("Printer intermittent but usable", "hardware", "medium"),
    ("Keyboard works with an intermittent key", "hardware", "medium"),
    ("Software application crash blocks work", "software", "high"),
    ("Routine software update request", "software", "low"),
    ("Application slow but usable", "software", "medium"),
    ("Routine account access request", "other", "low"),
    ("Routine onboarding permissions request", "other", "low"),
    ("Routine account change request", "other", "low"),
]
HOLDOUT = [
    ("Branch Wi-Fi offline and nobody can work", "network", "high", "KB-NET"),
    ("Shared printer has intermittent failures but is still usable", "hardware", "medium", "KB-HW"),
    ("Routine request to update software on a spare computer", "software", "low", "KB-SW"),
    ("New employee needs routine onboarding access", "other", "low", "KB-REQ"),
    ("Application crash prevents staff from completing work", "software", "high", "KB-SW"),
    ("Wireless on the second floor is slow but remains usable", "network", "medium", "KB-NET"),
]


def train(rows):
    models = []
    vocabulary = set()
    for column, labels in enumerate((agentos.CATEGORIES, agentos.PRIORITIES), start=1):
        counts = {label: Counter() for label in labels}
        totals = Counter()
        for row in rows:
            label = row[column]
            words = terms(row[0])
            totals[label] += 1
            counts[label].update(words)
            vocabulary.update(words)
        models.append({"counts": counts, "totals": totals, "labels": labels})
    return {"models": models, "vocabulary": sorted(vocabulary)}


def classify(model, ticket):
    vocabulary = set(model["vocabulary"])
    words = terms(ticket) & vocabulary
    predictions = []
    for head in model["models"]:
        def score(label):
            counts = head["counts"][label]
            numerator = head["totals"].get(label, 0) + 1
            denominator = sum(counts.values()) + len(vocabulary)
            return log(numerator) + sum(log((counts.get(word, 0) + 1) / denominator) for word in sorted(words))
        predictions.append(max(head["labels"], key=score))
    return predictions


def evaluate(model):
    hits = [0, 0]
    baseline = [0, 0]
    reference_hits = 0
    for ticket, category, priority, key in HOLDOUT:
        expected = (category, priority)
        for index, predicted in enumerate(classify(model, ticket)):
            hits[index] += int(predicted == expected[index])
            totals = model["models"][index]["totals"]
            majority = max(model["models"][index]["labels"], key=lambda label: totals.get(label, 0))
            baseline[index] += int(majority == expected[index])
        reference_hits += int(any(reference == key for reference, _ in retrieve(ticket)))
    return {"held_out": len(HOLDOUT), "category_correct": hits[0], "priority_correct": hits[1],
            "baseline_category_correct": baseline[0], "baseline_priority_correct": baseline[1],
            "reference_recall_at_2": reference_hits}


def candidate(db):
    db.execute(agentos.SCHEMA)
    held_out = {frozenset(terms(row[0])) for row in HOLDOUT}
    rows = {frozenset(terms(row[0])): row for row in TRAINING}
    for ticket, decision in db.execute("SELECT ticket, decision FROM runs WHERE decision IS NOT NULL ORDER BY reviewed_at, id"):
        words = frozenset(terms(ticket))
        if words and words not in held_out:
            value = json.loads(decision)
            rows[words] = (ticket, value["category"], value["priority"])
    model = train(rows.values())
    artifact = json.dumps(model, sort_keys=True)
    return sha256(artifact.encode()).hexdigest()[:16], artifact, evaluate(model)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("evaluate")
    promote = commands.add_parser("promote")
    promote.add_argument("version")
    commands.add_parser("rollback")
    predict = commands.add_parser("predict")
    predict.add_argument("ticket")
    args = parser.parse_args()
    with closing(sqlite3.connect(agentos.DATABASE)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS learning_versions (
            version TEXT PRIMARY KEY, artifact TEXT NOT NULL, metrics TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS learning_history (
            id INTEGER PRIMARY KEY, version TEXT NOT NULL)""")
        if args.action in ("promote", "rollback"):
            db.execute("BEGIN IMMEDIATE")
        if args.action in ("evaluate", "promote"):
            version, artifact, metrics = candidate(db)
            if args.action == "promote":
                if version != args.version:
                    parser.error("Candidate changed. Evaluate it again before promotion.")
                if any(metrics[name] <= metrics["baseline_" + name] for name in ("category_correct", "priority_correct")):
                    parser.error("Candidate must beat both majority baselines.")
                db.execute("INSERT OR IGNORE INTO learning_versions VALUES (?, ?, ?)", (version, artifact, json.dumps(metrics)))
                db.execute("""INSERT INTO learning_history (version) SELECT ?
                    WHERE ? IS NOT (SELECT version FROM learning_history ORDER BY id DESC LIMIT 1)""", (version, version))
            result = {"version": version, **metrics}
        else:
            history = db.execute("SELECT id, version FROM learning_history ORDER BY id DESC LIMIT 2").fetchall()
            if args.action == "rollback":
                if len(history) < 2:
                    parser.error("No earlier promotion is available.")
                db.execute("DELETE FROM learning_history WHERE id = ?", (history[0][0],))
                result = {"active_version": history[1][1]}
            else:
                if not history:
                    parser.error("Evaluate and promote a candidate first.")
                version = history[0][1]
                artifact = db.execute("SELECT artifact FROM learning_versions WHERE version = ?", (version,)).fetchone()[0]
                category, priority = classify(json.loads(artifact), args.ticket)
                result = {"version": version, "category": category, "priority": priority,
                          "references": [key for key, _ in retrieve(args.ticket)]}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
