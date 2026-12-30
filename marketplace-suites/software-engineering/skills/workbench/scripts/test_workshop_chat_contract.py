"""Offline workshop examples, not actual owner/agent dispatch or provider writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def new_decisions(messages, session, snapshot, already):
    return {m["id"] for m in messages if m["session"] == session
            and m["role"] == "owner" and m["agreed"]
            and m["seq"] <= snapshot and m["id"] not in already}

def proposals_valid(new, proposals, clarification=False):
    used = set()
    for ids in proposals:
        if not ids or len(set(ids)) != len(ids) or set(ids) & used or not set(ids) <= new:
            return False
        used.update(ids)
    return used == new or clarification

def revision_path(approved, external, current_rev, expected):
    if current_rev != expected:
        return "reconcile"
    return "new-linked-draft" if approved or external else "ordinary-draft-revision"

class WorkshopExamples(unittest.TestCase):
    def setUp(self):
        self.messages = [
            dict(id="a:1",session="a",role="owner",agreed=True,seq=1),
            dict(id="a:2",session="a",role="owner",agreed=False,seq=2),
            dict(id="a:3",session="a",role="agent",agreed=True,seq=3),
            dict(id="a:4",session="a",role="owner",agreed=True,seq=4),
            dict(id="b:1",session="b",role="owner",agreed=True,seq=1),
        ]

    def test_only_actual_new_explicit_decisions_exact_snapshot(self):
        self.assertEqual(new_decisions(self.messages,"a",3,set()), {"a:1"})
        self.assertEqual(new_decisions(self.messages,"a",4,{"a:1"}), {"a:4"})
        self.assertEqual(new_decisions(self.messages,"a",4,{"a:1","a:4"}), set())

    def test_multiple_drafts_and_ambiguity_no_duplicates(self):
        ns = new_decisions(self.messages,"a",4,set())
        self.assertTrue(proposals_valid(ns,[["a:1"],["a:4"]]))
        self.assertFalse(proposals_valid(ns,[["a:1"],["a:1"]]))
        self.assertFalse(proposals_valid(ns,[["b:1"]]))
        self.assertFalse(proposals_valid(ns,[["a:1"]]))
        self.assertTrue(proposals_valid(ns,[["a:1"]], clarification=True))
        self.assertTrue(proposals_valid(ns,[], clarification=True))

    def test_revision_does_not_rewrite_approved(self):
        self.assertEqual(revision_path(False,False,1,1),"ordinary-draft-revision")
        self.assertEqual(revision_path(True,False,2,2),"new-linked-draft")
        self.assertEqual(revision_path(False,True,2,2),"new-linked-draft")
        self.assertEqual(revision_path(False,False,2,1),"reconcile")

    def test_actual_scope_and_claim_fields(self):
        ref = (ROOT/"references/workshop-chat.md").read_text()
        for term in ("workshop.observe","workshop.claim","workshop.reply","workshop.generation_claim",
                     "workshop.generated","snapshotSequence","revisesIssueId","expectedDraftRevision",
                     "5-minute","approval:false","createPermit:false","executionPermit:false",
                     "source makes it read-only","not** a worker lease","does not itself"):
            self.assertIn(term.lower(),ref.lower())

if __name__ == "__main__":
    unittest.main()
