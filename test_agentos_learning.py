"""Regression tests for the synthetic benchmark and saved classifier versions."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import agentos
import agentos_learning as learning
from agentos_knowledge import retrieve, terms


def cli(db, *args):
    output = subprocess.check_output(
        [sys.executable, "-B", str(Path(learning.__file__).resolve()), *args],
        env={**os.environ, "AGENTOS_DATABASE": str(db)}, text=True,
    )
    return json.loads(output)


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.version, artifact, self.metrics = learning.candidate()
        self.model = json.loads(artifact)

    def test_training_and_benchmark_are_disjoint(self):
        training_tickets = {frozenset(terms(row[0])) for row in learning.TRAINING}
        benchmark_tickets = {frozenset(terms(row[0])) for row in learning.HOLDOUT}
        self.assertGreaterEqual(len(training_tickets), 200)
        self.assertFalse(training_tickets & benchmark_tickets)
        self.assertEqual(self.model["vocabulary"], sorted(set().union(*training_tickets)))
        self.assertNotIn("toner", self.model["vocabulary"])
        for name in ("category", "priority"):
            matrix = self.metrics[f"{name}_confusion_matrix"]
            self.assertEqual(sum(sum(row.values()) for row in matrix.values()), len(learning.HOLDOUT))
            self.assertGreater(self.metrics[f"{name}_correct"], self.metrics[f"baseline_{name}_correct"])

    def test_security_and_billing_regressions(self):
        cases = (
            ("A suspicious invoice email asks recipients to verify credentials.", "security", "KB-SEC"),
            ("The vendor invoice shows a duplicate payment and needs a refund.", "billing", "KB-BILL"),
            ("An unauthorized sign-in triggered a malware alert.", "security", "KB-SEC"),
            ("A cancelled subscription still shows a monthly billing charge.", "billing", "KB-BILL"),
        )
        for ticket, category, reference in cases:
            with self.subTest(ticket=ticket):
                self.assertEqual(learning.predict(self.model, ticket)["category"], category)
                self.assertIn(reference, dict(retrieve(ticket)))
                self.assertEqual(agentos.validate(category, "low", "Synthetic decision")["category"], category)

    def test_references_ignore_filler_words(self):
        self.assertEqual(retrieve("Can you change my job title in the staff directory? No rush."), [])
        self.assertEqual(retrieve("Our card was declined on the invoice payment")[0][0], "KB-BILL")

    def test_ollama_draft_is_cross_checked_by_the_classifier(self):
        ticket = "The printer is jammed, so we are using a slower manual method on another floor."
        draft = agentos.validate("hardware", "low", "Printer jam.")
        combined = agentos.combine_with_classifier(draft, ticket)
        self.assertEqual(learning.predict(self.model, ticket)["priority"], "medium")
        self.assertEqual(combined["category"], "hardware")
        self.assertEqual(combined["priority"], "medium")
        self.assertIn("raised to medium", combined["rationale"])
        disagreement = agentos.combine_with_classifier(agentos.validate("billing", "high", "x" * 500), ticket)
        self.assertEqual(disagreement["category"], "billing")
        self.assertIn("Review: the local classifier suggested hardware.", disagreement["rationale"])
        self.assertLessEqual(len(disagreement["rationale"]), 500)
        agreed = agentos.combine_with_classifier(agentos.validate("hardware", "medium", "Printer jam."), ticket)
        self.assertEqual(agreed["rationale"], "Printer jam.")

    def test_review_when_evidence_is_missing(self):
        result = learning.predict(self.model, "zzxyqq vbbqqq")
        self.assertTrue(result["requires_human_review"])
        self.assertIn("insufficient_known_terms", result["review_reasons"])
        for score in result["confidence"].values():
            self.assertGreater(score, 0)
            self.assertLessEqual(score, 1)

    def test_contained_payment_phishing_is_low_priority_security(self):
        training_keys = {frozenset(terms(row[0])) for row in learning.TRAINING}
        cases = (
            ("A bogus payment notice asks for corporate credentials. It was quarantined before anyone opened it.", ["security", "low"]),
            ("Please email a copy of last quarter's invoice for our records. No payment is due and no work is affected.", ["billing", "low"]),
        )
        for ticket, expected in cases:
            with self.subTest(ticket=ticket):
                self.assertNotIn(frozenset(terms(ticket)), training_keys)
                self.assertEqual(learning.classify(self.model, ticket), expected)

    def test_revoked_dispatch_permissions_are_account_access(self):
        training_keys = {frozenset(terms(row[0])) for row in learning.TRAINING}
        cases = (
            ("Access to the only dispatch account was revoked by mistake and all shipments have stopped.", "high"),
            ("Dispatch permissions were removed in error. Staff can continue with a manual workaround.", "medium"),
        )
        for ticket, priority in cases:
            with self.subTest(ticket=ticket):
                self.assertNotIn(frozenset(terms(ticket)), training_keys)
                self.assertEqual(learning.classify(self.model, ticket), ["other", priority])

    def test_routine_editor_maintenance_is_low_priority_software(self):
        training_keys = {frozenset(terms(row[0])) for row in learning.TRAINING}
        tickets = (
            "Please schedule the standard document editor update for the next maintenance window.",
            "Apply the latest word processor software patch to the spare computer next month.",
        )
        for ticket in tickets:
            with self.subTest(ticket=ticket):
                self.assertNotIn(frozenset(terms(ticket)), training_keys)
                self.assertEqual(learning.classify(self.model, ticket), ["software", "low"])

    def test_cosmetic_laptop_damage_is_low_priority_hardware(self):
        training_keys = {frozenset(terms(row[0])) for row in learning.TRAINING}
        tickets = (
            "Please log a cosmetic dent in the retired laptop for next month's asset review.",
            "A dent in the laptop casing needs documenting for inventory. No active work is affected.",
        )
        for ticket in tickets:
            with self.subTest(ticket=ticket):
                self.assertNotIn(frozenset(terms(ticket)), training_keys)
                self.assertEqual(learning.classify(self.model, ticket), ["hardware", "low"])

    def test_copier_faults_use_work_impact_for_priority(self):
        training_keys = {frozenset(terms(row[0])) for row in learning.TRAINING}
        cases = (
            ("The floor copier keeps jamming. The print room is handling jobs more slowly.", "medium"),
            ("Paper is stuck in the photocopier feed tray, but we can finish print jobs on another machine at reduced speed.", "medium"),
            ("All registration stopped because the printer and copier jammed and staff have no workaround.", "high"),
        )
        for ticket, priority in cases:
            with self.subTest(ticket=ticket):
                self.assertNotIn(frozenset(terms(ticket)), training_keys)
                self.assertEqual(learning.classify(self.model, ticket), ["hardware", priority])

    def test_feedback_preview_uses_only_label_corrections_and_keeps_benchmark_fixed(self):
        with TemporaryDirectory() as directory:
            path = Path(directory, "feedback.sqlite3")
            ticket = "doublesettlement vendorledger"
            empty = cli(path, "feedback-preview", ticket)
            self.assertEqual(empty["corrections_used"], 0)
            self.assertEqual(empty["baseline"], empty["preview"])
            self.assertFalse(path.exists())
            draft = agentos.validate("other", "low", "Draft")
            db = sqlite3.connect(path)
            with db:
                db.execute(agentos.SCHEMA)
                rows = (
                    ("a", ticket, agentos.validate("hardware", "medium", "Earlier correction")),
                    ("b", "Vendorledger DOUBLESETTLEMENT!", agentos.validate("billing", "high", "Correction")),
                    ("c", "Another request", draft),
                    ("d", "Rationale update", agentos.validate("other", "low", "Different rationale")),
                    ("e", learning.HOLDOUT[0][0], agentos.validate("hardware", "high", "Benchmark match")),
                )
                db.executemany(
                    """INSERT INTO runs (id, ticket, model, prompt_version, draft, decision, reviewed_at)
                       VALUES (?, ?, 'local', 3, ?, ?, '2026-01-01')""",
                    [(run, text, json.dumps(draft), json.dumps(decision)) for run, text, decision in rows],
                )
            db.close()
            snapshot = path.read_bytes()
            result = cli(path, "feedback-preview", ticket)
            self.assertEqual(result["corrections_used"], 1)
            self.assertEqual(result["baseline"], empty["baseline"])
            self.assertEqual(result["preview"]["category"], "billing")
            self.assertEqual(result["preview"]["priority"], "high")
            self.assertEqual(path.read_bytes(), snapshot)
            evaluation = cli(path, "evaluate")
            self.assertEqual(evaluation, {"version": self.version, **self.metrics})

    def test_legacy_prediction_promotion_and_rollback(self):
        # An unversioned artifact and the original SQLite tables predate V2.
        legacy = learning.train([("Router offline", "network", "high")])
        for head, labels in zip(legacy["models"], (agentos.CATEGORIES[:4], agentos.PRIORITIES)):
            head["labels"] = labels
            head["counts"] = {label: head["counts"][label] for label in labels}
        with TemporaryDirectory() as directory:
            path = Path(directory, "test.sqlite3")
            db = sqlite3.connect(path)
            with db:
                db.execute("CREATE TABLE learning_versions (version TEXT PRIMARY KEY, artifact TEXT NOT NULL, metrics TEXT NOT NULL)")
                db.execute("CREATE TABLE learning_history (id INTEGER PRIMARY KEY, version TEXT NOT NULL)")
                db.execute("INSERT INTO learning_versions VALUES (?, ?, ?)", ("old", json.dumps(legacy), "{}"))
                db.execute("INSERT INTO learning_history (version) VALUES ('old')")
                db.execute(agentos.SCHEMA)
                db.execute(
                    "INSERT INTO runs (id, ticket, model, prompt_version, decision) VALUES (?, ?, ?, ?, ?)",
                    ("reviewed", "The copier had left uniqueparaphrase toner streaks; issue resolved.",
                     "local", 2, json.dumps(agentos.validate("hardware", "low", "Reviewed"))),
                )
            db.close()
            prior = cli(path, "predict", "Router offline")
            self.assertIn("legacy_model", prior["review_reasons"])
            self.assertEqual(prior["category"], "network")
            self.assertEqual(cli(path, "evaluate")["version"], self.version)
            cli(path, "promote", self.version)
            cli(path, "promote", self.version)
            result = cli(path, "predict", "The vendor invoice has a duplicate charge")
            self.assertEqual((result["version"], result["category"]), (self.version, "billing"))
            self.assertEqual(cli(path, "rollback")["active_version"], "old")
            self.assertEqual(cli(path, "predict", "Router offline"), prior)


if __name__ == "__main__":
    unittest.main()
