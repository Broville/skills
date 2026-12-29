"""Offline examples for owner-decision procedure; no Workbench or provider writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def next_step(*, needs_owner=True, native_current=False, native_pending=False,
              answered=False, owner_authenticated=False, condition_ready=False,
              exact_scope=True):
    if not needs_owner:
        return "external_wait_no_question"
    if not exact_scope:
        return "reconcile_stale_scope"
    if not native_current:
        return "publish_verify_native_first"
    if condition_ready and native_pending:
        return "hold_ready_obsolete_without_answer"
    if answered and owner_authenticated:
        return "verify_scope_and_platform_authority_before_resume"
    if native_pending:
        return "notify_same_record_wait"
    return "unresolved_no_authority"


class DurableDecisionExamples(unittest.TestCase):
    def test_publish_native_first_and_no_ci_question(self):
        self.assertEqual(next_step(), "publish_verify_native_first")
        self.assertEqual(next_step(needs_owner=False), "external_wait_no_question")
        self.assertEqual(next_step(native_current=True, native_pending=True), "notify_same_record_wait")

    def test_same_record_across_channels_and_no_double_response(self):
        for channel in ("workbench", "chat", "voice"):
            with self.subTest(channel=channel):
                self.assertEqual(next_step(native_current=True, answered=True, owner_authenticated=True),
                                 "verify_scope_and_platform_authority_before_resume")
        self.assertEqual(next_step(native_current=True, answered=True), "unresolved_no_authority")
        self.assertEqual(next_step(native_current=True, answered=True, owner_authenticated=True,
                                   exact_scope=False), "reconcile_stale_scope")

    def test_condition_ready_resolves_without_answer(self):
        self.assertEqual(next_step(native_current=True, native_pending=True, condition_ready=True),
                         "hold_ready_obsolete_without_answer")

    def test_document_routes_and_authority(self):
        entry=(ROOT/"SKILL.md").read_text(encoding="utf-8")
        ref=(ROOT/"references/owner-decisions.md").read_text(encoding="utf-8")
        self.assertIn("(references/owner-decisions.md)", entry)
        for term in ("question.request", "question.observe", "question.respond",
                     "ownerInputRequired:true", "batchIssueIds", "checkpointId",
                     "sourceId", "channel:", "hold_ready", 'op:"obsolete"',
                     "No Longer Required", "reporter cannot submit an owner answer",
                     "mandatory platform confirmation", "not PM approval",
                     "before notifying", "One pending question per exact checkpoint"):
            self.assertIn(term, ref)


if __name__ == "__main__":
    unittest.main()
