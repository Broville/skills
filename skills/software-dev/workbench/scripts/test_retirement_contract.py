"""Offline illustrative retirement decisions; does not call Workbench or GitHub."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def eligible_scope(*, selected=True, batch=False, owner_decision=True,
                   source_matches=True, worker_stopped=True, checkpoint=True):
    return all((selected, not batch, owner_decision, source_matches,
                worker_stopped, checkpoint))


def disposition(*, fresh_permit=False, attempt_exists=False,
                provider_authorized=False, observed_state="open",
                observed_reason=None, exact_receipt=True):
    """Illustration of one-shot provider authorization and actual reconciliation."""
    if not exact_receipt:
        return "unresolved"
    if attempt_exists:
        if observed_state == "closed" and observed_reason == "not_planned":
            return "verified_retirement_receipt"
        return "lookup_only"
    if fresh_permit and provider_authorized and observed_state == "open":
        return "one_not_planned_attempt"
    return "unresolved"


class RetirementExamples(unittest.TestCase):
    def test_owner_scope_and_stopped_worker_gate(self):
        self.assertTrue(eligible_scope())
        for field in ("selected", "owner_decision", "source_matches",
                      "worker_stopped", "checkpoint"):
            self.assertFalse(eligible_scope(**{field: False}))
        self.assertFalse(eligible_scope(batch=True))

    def test_single_attempt_and_lost_response(self):
        self.assertEqual(disposition(fresh_permit=True, provider_authorized=True), "one_not_planned_attempt")
        self.assertEqual(disposition(fresh_permit=True), "unresolved")
        self.assertEqual(disposition(fresh_permit=True, provider_authorized=True, attempt_exists=True), "lookup_only")
        self.assertEqual(disposition(attempt_exists=True, observed_state="closed", observed_reason="not_planned"), "verified_retirement_receipt")
        self.assertEqual(disposition(attempt_exists=True, observed_state="closed", observed_reason="completed"), "lookup_only")
        self.assertEqual(disposition(attempt_exists=True, observed_state="closed", observed_reason="not_planned", exact_receipt=False), "unresolved")

    def test_local_site_and_authority_boundaries_documented(self):
        entry=(ROOT/"SKILL.md").read_text(encoding="utf-8")
        ref=(ROOT/"references/retirement.md").read_text(encoding="utf-8")
        self.assertIn("(references/retirement.md)", entry)
        for term in ("selected non-batch root", "retire_scope", "retirementPermit:true",
                     "retire_lookup", "stateReason", "not_planned", "attemptId",
                     "omit provider receipt and external attempt", "Only verified retirement",
                     "selection alone is not execution", "no repeated retirement permit",
                     "No PR closure, merge, release, delete", "both routine gates"):
            self.assertIn(term, ref)


if __name__ == "__main__":
    unittest.main()
