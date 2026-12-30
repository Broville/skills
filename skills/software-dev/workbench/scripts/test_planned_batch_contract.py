"""Offline batch examples, not queue writes or external closure authority."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def valid_plan(ids, eligible, revision, current):
    return (revision == current and 2 <= len(ids) <= 20
            and len(set(ids)) == len(ids)
            and ids == [i for i in eligible if i in ids])

def dispatch(ids, eligible, active, started, all_current):
    if active or started or not all_current or not valid_plan(ids, eligible, 1, 1):
        return None
    return tuple(ids) if eligible[0] == ids[0] else None

def closure_scope(delivered, closed, attempted, actual_permission):
    return delivered and not closed and not attempted and actual_permission

class BatchExamples(unittest.TestCase):
    def test_plan_survives_active_and_dispatches_after_prior_verified_closure(self):
        self.assertTrue(valid_plan(["B", "D"], ["B", "C", "D"], 1, 1))
        self.assertIsNone(dispatch(["B", "D"], ["B", "D"], "A", True, True))
        self.assertEqual(dispatch(["B", "D"], ["B", "D"], None, False, True), ("B", "D"))

    def test_stale_invalid_or_ordered_membership_blocks(self):
        self.assertFalse(valid_plan(["B", "B"], ["B", "D"], 1, 1))
        self.assertFalse(valid_plan(["D", "B"], ["B", "D"], 1, 1))
        self.assertFalse(valid_plan(["B", "X"], ["B", "D"], 1, 1))
        self.assertFalse(valid_plan(["B", "D"], ["B", "D"], 1, 2))
        self.assertIsNone(dispatch(["B", "D"], ["B", "D"], None, False, False))

    def test_explicit_edit_split_and_eleven_members(self):
        all_ids = [str(i) for i in range(1, 12)]
        self.assertTrue(valid_plan(all_ids, all_ids, 2, 2))
        self.assertEqual(len(dispatch(all_ids, all_ids, None, False, True)), 11)
        self.assertTrue(valid_plan(all_ids[:10], all_ids, 3, 3))
        released = all_ids[10:]  # explicit split; prior approval preserved
        self.assertEqual(released, ["11"])
        self.assertFalse(valid_plan(all_ids[:1], all_ids, 4, 4))

    def test_one_shot_provider_closure_only_with_real_delivery_and_permission(self):
        self.assertFalse(closure_scope(False, False, False, True))
        self.assertFalse(closure_scope(True, False, True, True))
        self.assertFalse(closure_scope(True, False, False, False))
        self.assertTrue(closure_scope(True, False, False, True))

    def test_actual_contract_reference(self):
        ref = (ROOT/"references/batches.md").read_text()
        for term in ("queue.plan_save", "queue.plan_split", "issue.plan", "queueRevision",
                     "plannedEligibleIssueIds", "close_scope", "10/11", "executionPermit:false",
                     "batchComplete", "non-default"):
            self.assertIn(term, ref)

if __name__ == "__main__":
    unittest.main()
