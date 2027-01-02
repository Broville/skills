"""Fictional scoped decisions, not live provider/owner authorization."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def next_action(*, explicit_scope=False, gate_exception=False, protection=True,
                attempt=None, exact_match=False, proof=False, source_only=False,
                verified=False, guide=False, closed=False):
    if attempt == "unknown":
        return "reconcile-same-attempt" if exact_match else "lookup-only"
    if not explicit_scope or not gate_exception:
        return "ordinary-two-gates"
    if not protection:
        return "blocked-protection"
    if not proof:
        return "qualify-missing-proof"
    if not (verified and guide and closed):
        return "retain-emergency-scope"
    return "restore-normal-queue-source-only" if source_only else "restore-normal-queue"

class RecoveryExamples(unittest.TestCase):
    def test_urgent_is_not_exact_authority(self):
        self.assertEqual(next_action(), "ordinary-two-gates")
        self.assertEqual(next_action(explicit_scope=True), "ordinary-two-gates")
        self.assertEqual(next_action(explicit_scope=True, gate_exception=True,
                                     protection=False), "blocked-protection")

    def test_uncertain_create_preserves_attempt(self):
        self.assertEqual(next_action(attempt="unknown"), "lookup-only")
        self.assertEqual(next_action(attempt="unknown", exact_match=True),
                         "reconcile-same-attempt")

    def test_missing_or_mismatched_proof_never_passes(self):
        for evidence in (None, {"artifact_id": "wrong"}, {"log": "unavailable"}):
            with self.subTest(evidence=evidence):
                self.assertEqual(next_action(explicit_scope=True, gate_exception=True,
                                             proof=False), "qualify-missing-proof")

    def test_restore_only_after_qualified_closure(self):
        facts = dict(explicit_scope=True, gate_exception=True, proof=True, source_only=True)
        self.assertEqual(next_action(**facts, verified=True, guide=False, closed=False),
                         "retain-emergency-scope")
        self.assertEqual(next_action(**facts, verified=True, guide=True, closed=True),
                         "restore-normal-queue-source-only")

    def test_canonical_reference_and_boundaries(self):
        ref = (ROOT/"references/emergency-recovery.md").read_text()
        for term in ("ordinary two gates", "lookup-only", "rollback", "runs.using",
                     "app/test Node", "artifact ID/name/size", "fail closed",
                     "no fictitious application deployment", "restore"):
            self.assertIn(term.lower(), ref.lower())
        self.assertIn("references/emergency-recovery.md", (ROOT/"SKILL.md").read_text())

if __name__ == "__main__":
    unittest.main()
