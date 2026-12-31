"""Offline decisions only, not provider access, enforcement or creation authority."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def decide(*, exact_repo=True, reliable=True, fresh=True, open_match=False,
           own_record=True, stopped=False, adopt_authorized=False,
           closed_regression=False, prior_attempt=False, approved=False):
    # A prior attempt must always be reconciled read-only, even with new approvals.
    if prior_attempt:
        return "lookup_only"
    if not (exact_repo and reliable and fresh):
        return "hold"
    if open_match:
        if own_record:
            return "reuse"
        return "adopt" if stopped and adopt_authorized else "reference_existing"
    return "eligible_for_native_reserve" if approved else (
        "draft_regression" if closed_regression else "draft_distinct")


class DuplicatePreflightExamples(unittest.TestCase):
    def test_semantic_open_match_reused_not_created(self):
        self.assertEqual(decide(open_match=True, approved=True), "reuse")
        self.assertEqual(decide(open_match=True, own_record=False), "reference_existing")
        self.assertEqual(decide(open_match=True, own_record=False, stopped=True,
                                adopt_authorized=True), "adopt")
        self.assertEqual(decide(open_match=True, own_record=False, stopped=False,
                                adopt_authorized=True), "reference_existing")

    def test_distinct_and_verified_regression(self):
        self.assertEqual(decide(), "draft_distinct")
        self.assertEqual(decide(closed_regression=True), "draft_regression")
        self.assertEqual(decide(approved=True), "eligible_for_native_reserve")

    def test_missing_stale_wrong_source_blocks_draft_and_create(self):
        for field in ("exact_repo", "reliable", "fresh"):
            for approved in (False, True):
                self.assertEqual(decide(**{field: False}, approved=approved), "hold")

    def test_late_match_stops_approved_create(self):
        self.assertEqual(decide(approved=True, open_match=False), "eligible_for_native_reserve")
        self.assertEqual(decide(approved=True, open_match=True), "reuse")

    def test_uncertain_receipt_lookup_only(self):
        self.assertEqual(decide(prior_attempt=True, approved=True), "lookup_only")
        self.assertEqual(decide(prior_attempt=True, reliable=False), "lookup_only")

    def test_entrypoint_and_each_intake_reference_preflight(self):
        text = (ROOT / "SKILL.md").read_text()
        self.assertGreaterEqual(text.count("references/duplicate-issue-preflight.md"), 2)
        self.assertIn("duplicate-issue-preflight.md",
                      (ROOT / "references/issue-drafts.md").read_text())
        ref = (ROOT / "references/duplicate-issue-preflight.md").read_text()
        for term in ("every", "canonical URL", "all relevant pages", "title, body",
                     "linked PR", "closed issues", "ordinary exact Issue Draft Approval",
                     "immediately before", "lookup-only", "never POST again"):
            self.assertIn(term, ref)


if __name__ == "__main__":
    unittest.main()
