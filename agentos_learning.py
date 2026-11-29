"""Evaluate, promote, and roll back local classifiers for synthetic tickets."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from math import exp, log
import sqlite3

import agentos
from agentos_knowledge import retrieve, terms

from agentos_dataset import BENCHMARK_VERSION, HOLDOUT, TRAINING

ARTIFACT_VERSION = 2
CONFIDENCE_THRESHOLD = 0.75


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


def predict(model, ticket):
    vocabulary = set(model["vocabulary"])
    words = sorted(terms(ticket) & vocabulary)
    labels, confidence = [], []
    for head in model["models"]:
        scores = {}
        for label in head["labels"]:
            counts = head["counts"][label]
            denominator = sum(counts.values()) + len(vocabulary)
            scores[label] = log(head["totals"].get(label, 0) + 1) + sum(
                log((counts.get(word, 0) + 1) / denominator) for word in words
            )
        winner = max(scores, key=scores.get)
        labels.append(winner)
        confidence.append(1 / sum(exp(score - scores[winner]) for score in scores.values()))
    reasons = []
    if model.get("artifact_version", 1) == 1:
        reasons.append("legacy_model")
    if len(words) < 2:
        reasons.append("insufficient_known_terms")
    for name, score in zip(("category", "priority"), confidence):
        if score < model.get("confidence_threshold", CONFIDENCE_THRESHOLD):
            reasons.append(f"low_{name}_confidence")
    return {
        "category": labels[0], "priority": labels[1],
        "confidence": dict(zip(("category", "priority"), confidence)),
        "requires_human_review": bool(reasons), "review_reasons": reasons,
    }


def classify(model, ticket):
    result = predict(model, ticket)
    return [result["category"], result["priority"]]


def label_metrics(matrix):
    metrics = {}
    for label, row in matrix.items():
        true_positives = row[label]
        support = sum(row.values())
        predictions = sum(other[label] for other in matrix.values())
        precision = true_positives / predictions if predictions else 0
        recall = true_positives / support if support else 0
        metrics[label] = {
            "precision": precision, "recall": recall, "support": support,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0,
        }
    return metrics


def evaluate(model):
    predictions = [predict(model, ticket) for ticket, *_ in HOLDOUT]
    metrics = {
        "benchmark_version": BENCHMARK_VERSION, "training_examples": len(TRAINING),
        "held_out": len(HOLDOUT),
        "human_review_count": sum(result["requires_human_review"] for result in predictions),
        "reference_recall_at_2": sum(
            key in {reference for reference, _ in retrieve(ticket)}
            for ticket, _, _, key in HOLDOUT
        ),
    }
    for column, (name, head) in enumerate(zip(("category", "priority"), model["models"]), 1):
        labels = tuple(dict.fromkeys((*head["labels"], *(row[column] for row in HOLDOUT))))
        matrix = {actual: dict.fromkeys(labels, 0) for actual in labels}
        majority = max(head["labels"], key=lambda label: head["totals"].get(label, 0))
        for row, result in zip(HOLDOUT, predictions):
            matrix[row[column]][result[name]] += 1
        by_label = label_metrics(matrix)
        metrics.update({
            f"{name}_correct": sum(matrix[label][label] for label in labels),
            f"baseline_{name}_correct": sum(row[column] == majority for row in HOLDOUT),
            f"{name}_confusion_matrix": matrix,
            f"{name}_by_label": by_label,
            f"{name}_macro_f1": sum(item["f1"] for item in by_label.values()) / len(labels),
        })
    return metrics


def candidate():
    # The benchmark measures only the bundled training set. Saved reviews may
    # contain benchmark cases or paraphrases and cannot enter this candidate.
    model = train(TRAINING)
    model.update(artifact_version=ARTIFACT_VERSION, benchmark_version=BENCHMARK_VERSION,
                 confidence_threshold=CONFIDENCE_THRESHOLD)
    artifact = json.dumps(model, sort_keys=True)
    return sha256(artifact.encode()).hexdigest()[:16], artifact, evaluate(model)


def feedback_preview(database, ticket):
    """Compare a baseline prediction with an in-memory fit on saved corrections."""
    benchmark_keys = {frozenset(terms(row[0])) for row in HOLDOUT}
    corrections = {}
    if database.exists():
        with closing(sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'runs'").fetchone():
                reviews = db.execute(
                    """SELECT ticket, draft, decision FROM runs
                       WHERE draft IS NOT NULL AND decision IS NOT NULL AND reviewed_at IS NOT NULL
                       ORDER BY reviewed_at, id"""
                )
                for text, draft, decision in reviews:
                    key = frozenset(terms(text))
                    if not key or key in benchmark_keys:
                        continue
                    before, after = json.loads(draft), json.loads(decision)
                    labels = after["category"], after["priority"]
                    if labels != (before["category"], before["priority"]):
                        corrections[key] = (text, *labels)

    baseline = train(TRAINING)
    baseline["artifact_version"] = ARTIFACT_VERSION
    preview = train((*TRAINING, *corrections.values()))
    preview["artifact_version"] = ARTIFACT_VERSION
    return {
        "mode": "feedback_preview", "corrections_used": len(corrections),
        "baseline": predict(baseline, ticket), "preview": predict(preview, ticket),
        "references": [key for key, _ in retrieve(ticket)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("evaluate")
    promote = commands.add_parser("promote")
    promote.add_argument("version")
    commands.add_parser("rollback")
    prediction = commands.add_parser("predict")
    prediction.add_argument("ticket")
    feedback = commands.add_parser("feedback-preview", help="Compare predictions using saved synthetic corrections")
    feedback.add_argument("ticket")
    args = parser.parse_args()
    if args.action == "feedback-preview":
        if not 1 <= len(args.ticket.strip()) <= 2000:
            parser.error("Ticket must contain 1 to 2000 characters")
        try:
            result = feedback_preview(agentos.DATABASE, args.ticket)
        except (sqlite3.Error, ValueError, KeyError, TypeError):
            parser.error("Could not read saved reviews from the local database.")
        print(json.dumps(result, indent=2))
        return

    with closing(sqlite3.connect(agentos.DATABASE)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS learning_versions (
            version TEXT PRIMARY KEY, artifact TEXT NOT NULL, metrics TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS learning_history (
            id INTEGER PRIMARY KEY, version TEXT NOT NULL)""")
        if args.action in ("promote", "rollback"):
            db.execute("BEGIN IMMEDIATE")
        if args.action in ("evaluate", "promote"):
            version, artifact, metrics = candidate()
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
                result = {"version": version, **predict(json.loads(artifact), args.ticket),
                          "references": [key for key, _ in retrieve(args.ticket)]}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
