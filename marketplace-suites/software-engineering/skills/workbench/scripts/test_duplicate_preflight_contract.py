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

    def test_actual_two_stage_provisional_receipt_boundaries(self):
        # Fictional report shape. Provider observation grants no permit; only a
        # post-approval exact current source check can make reserve eligible.
        coverage = dict(openIssuesComplete=True, relatedClosedExamined=True,
                        openPRLinksChecked=True, workbenchQueueChecked=True)
        def stage(current, observed, stage, outcome, coverage, *, approved_at=None, observed_at=50, now=60, candidates_count=0, issues_examined=0):
            if current != observed or now - observed_at > 60 or not all(coverage.values()) or candidates_count > min(issues_examined, 20):
                return ("duplicate_pending", False)
            if stage == "draft":
                return ({"distinct":"draft", "regression":"draft", "match":"duplicate_match"}.get(outcome, "duplicate_pending"), False)
            if approved_at is None or observed_at < approved_at or outcome not in ("distinct","regression"):
                return ("hold", False)
            return ("eligible_for_native_reserve", False)
        self.assertEqual(stage(2, 2, "draft", "distinct", coverage), ("draft", False))
        self.assertEqual(stage(2, 2, "draft", "match", coverage), ("duplicate_match", False))
        self.assertEqual(stage(2, 1, "draft", "distinct", coverage), ("duplicate_pending", False))
        self.assertEqual(stage(2, 2, "draft", "distinct", coverage | {"openPRLinksChecked":False}), ("duplicate_pending",False))
        self.assertEqual(stage(2, 2, "create", "distinct", coverage, approved_at=55), ("hold",False))
        self.assertEqual(stage(2, 2, "create", "match", coverage, approved_at=40), ("hold",False))
        self.assertEqual(stage(2, 2, "create", "distinct", coverage, approved_at=40), ("eligible_for_native_reserve",False))
        self.assertEqual(stage(2, 2, "create", "distinct", coverage, approved_at=40, now=120), ("duplicate_pending",False))
        self.assertEqual(stage(2, 2, "draft", "distinct", coverage, candidates_count=2, issues_examined=1), ("duplicate_pending",False))
        self.assertEqual(stage(2, 2, "draft", "distinct", coverage, candidates_count=2, issues_examined=2), ("draft",False))

    def test_exact_local_scope_reservation_guard(self):
        # The real reducer additionally normalizes exact approved title/body
        # under the atomic local reservation. Semantic review is still required.
        def norm(value):
            return " ".join(value.split()).lower()
        def local_conflict(title, body, other_title, other_body, earlier_or_materialized):
            return earlier_or_materialized and norm(title) == norm(other_title) and norm(body) == norm(other_body)
        self.assertTrue(local_conflict("Save case", "Line  one", " save CASE ", "line one", True))
        self.assertFalse(local_conflict("Save case", "Line one", "Save case", "Line two", True))
        self.assertFalse(local_conflict("Save case", "Line one", "Save case", "Line one", False))

    def test_entrypoint_and_each_intake_reference_preflight(self):
        text = (ROOT / "SKILL.md").read_text()
        self.assertGreaterEqual(text.count("references/duplicate-issue-preflight.md"), 2)
        self.assertIn("duplicate-issue-preflight.md",
                      (ROOT / "references/issue-drafts.md").read_text())
        ref = (ROOT / "references/duplicate-issue-preflight.md").read_text()
        for term in ("every", "canonical URL", "all relevant pages", "title, body",
                     "linked PR", "closed issues", "ordinary exact Issue Draft Approval", "issue.duplicate_check", "duplicate_pending", "duplicate_match", "createPermit:false", "openIssuesComplete", "relatedClosedExamined",
                     "immediately before", "lookup-only", "never POST again", "candidates.length", "issuesExamined", "normalized title/body", "atomic local reservation"):
            self.assertIn(term, ref)


if __name__ == "__main__":
    unittest.main()
