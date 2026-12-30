"""Offline examples of the v15 monitoring contract; not a scheduler or live CI."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def classify(state, conclusion, executed, no_runner=False):
    if state != "completed":
        return "pending"
    if conclusion == "success" and executed:
        return "passed"
    if conclusion == "failure" and executed:
        return "failed"
    if conclusion == "cancelled" and not executed and no_runner:
        return "unavailable"
    if conclusion == "cancelled" and executed:
        return "interrupted"
    return "verification_pending"

def observe(current_source, source, old_attempt, attempt, outcome, related):
    if current_source != source or attempt < old_attempt:
        return "historical"
    if outcome == "failed":
        return "selected" if related else "one-deduplicated-draft"
    return outcome

def gate(required_passed, actual_failure, prior_failure):
    return required_passed and not actual_failure and not prior_failure

class MonitoringExamples(unittest.TestCase):
    def test_selected_failure_correction_and_late_old_red(self):
        self.assertEqual(observe("old", "old", 1, 1, "failed", True), "selected")
        self.assertEqual(observe("new", "new", 1, 2, "passed", True), "passed")
        self.assertEqual(observe("new", "old", 2, 1, "failed", True), "historical")

    def test_unrelated_draft_and_pending_retry_does_not_close(self):
        self.assertEqual(observe("main", "main", 1, 2, "failed", False), "one-deduplicated-draft")
        self.assertFalse(gate(True, False, True))
        self.assertTrue(gate(True, False, False))

    def test_outages_and_uncertain_execution(self):
        self.assertEqual(classify("completed", "cancelled", False, True), "unavailable")
        self.assertEqual(classify("completed", "cancelled", True), "interrupted")
        self.assertEqual(classify("completed", "success", False), "verification_pending")
        self.assertEqual(classify("running", None, False), "pending")
        self.assertEqual(classify("completed", "failure", True), "failed")

    def test_guidance_is_discoverable_and_does_not_claim_dispatch(self):
        entry = (ROOT / "SKILL.md").read_text()
        ref = (ROOT / "references/ci-monitoring.md").read_text()
        self.assertIn("(references/ci-monitoring.md)", entry)
        for term in ("ci.observe", "ci.due", "ci.health", "currentHead", "currentTree",
                     "runNumber", "attempt", "noRunnerConfirmed", "providerCheckVerified",
                     "stale after 15 minutes", "unapproved remediation draft", "prior failure",
                     "cannot satisfy a required hosted provider check", "does not itself query GitHub"):
            self.assertIn(term, ref)
if __name__ == "__main__":
    unittest.main()
