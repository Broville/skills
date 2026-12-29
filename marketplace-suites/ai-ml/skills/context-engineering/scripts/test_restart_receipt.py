"""Read-only, synthetic handoff decisions. This cannot grant real authority."""
from copy import deepcopy
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]


def assess_fixture(receipt, actual_source, verified_authority):
    """The independent current-source and authority inputs are simulated here."""
    if receipt.get("checkpoint") != "completed":
        return "reconcile_incomplete"
    if not all(receipt.get(k) for k in ("accepted_scope", "completed_task", "next_task", "source", "risk")):
        return "reconcile_incomplete"
    if not isinstance(receipt.get("unresolved_approvals"), list):
        return "reconcile_incomplete"
    expected = receipt["source"]
    if not all(k in expected for k in (
        "repository", "branch", "head", "tree", "git_status", "changed_files", "content_evidence"
    )) or (expected["git_status"] and not expected["content_evidence"]):
        return "reconcile_incomplete"
    if expected != actual_source:
        return "reconcile_source"
    scope = receipt["accepted_scope"]
    action = receipt["next_task"]["action"]
    # A matching handoff string is not enough: current authority is independent.
    if (not verified_authority or verified_authority.get("reference") != scope["reference"]
            or action not in scope["allowed_actions"]
            or action not in verified_authority.get("allowed_actions", [])
            or action in receipt.get("unresolved_approvals", [])):
        return "verify_authority_or_wait"
    outcomes = receipt.get("verification", [])
    if not outcomes or any(not row.get("evidence") or row.get("outcome") != "passed"
                           or row.get("source_head") != expected["head"]
                           or row.get("source_tree") != expected["tree"]
                           or row.get("content_evidence") != expected["content_evidence"] for row in outcomes):
        return "reverify"
    return "resume_scoped_task"


class RestartFixture(unittest.TestCase):
    def setUp(self):
        self.receipt = json.loads((ROOT / "references/restart-receipt.example.json").read_text(encoding="utf-8"))
        self.source = deepcopy(self.receipt["source"])
        self.authority = deepcopy(self.receipt["accepted_scope"])
        self.assertTrue(self.receipt["fixture_only"])

    def test_verified_completed_checkpoint_can_resume_next_task_only(self):
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "resume_scoped_task")
        self.assertEqual(self.receipt["next_task"]["action"], "verify")
        self.assertIn("merge", self.receipt["unresolved_approvals"])

    def test_same_status_but_changed_content_requires_reconciliation(self):
        self.source["content_evidence"]["unstaged_diff_sha256"] = "4" * 64
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "reconcile_source")

    def test_changed_head_or_status_requires_reconciliation(self):
        for field, value in (("head", "5" * 40), ("git_status", [])):
            with self.subTest(field=field):
                source = deepcopy(self.source)
                source[field] = value
                self.assertEqual(assess_fixture(self.receipt, source, self.authority), "reconcile_source")

    def test_untrusted_receipt_does_not_grant_authority(self):
        self.assertEqual(assess_fixture(self.receipt, self.source, None), "verify_authority_or_wait")
        self.authority["reference"] = "different-scope"
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "verify_authority_or_wait")

    def test_pending_merge_approval_blocks_that_action(self):
        self.receipt["next_task"]["action"] = "merge"
        self.receipt["accepted_scope"]["allowed_actions"].append("merge")
        self.authority["allowed_actions"].append("merge")
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "verify_authority_or_wait")

    def test_crashed_or_missing_state_is_not_completed(self):
        self.receipt["checkpoint"] = "crashed"
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "reconcile_incomplete")
        self.receipt["checkpoint"] = "completed"
        self.receipt["source"]["content_evidence"] = {}
        self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "reconcile_incomplete")

    def test_missing_or_failed_verification_requires_reverification(self):
        stale_source = deepcopy(self.receipt["verification"][0])
        stale_source["source_head"] = "8" * 40
        for outcome in ([], [{"outcome": "failed", "evidence": "synthetic-error"}], [stale_source]):
            with self.subTest(outcome=outcome):
                self.receipt["verification"] = outcome
                self.assertEqual(assess_fixture(self.receipt, self.source, self.authority), "reverify")


if __name__ == "__main__":
    unittest.main(verbosity=2)
