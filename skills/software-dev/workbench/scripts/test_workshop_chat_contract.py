"""Offline source-contract examples, not actual owner/agent dispatch or provider writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def mode_choice(configured, disposable, requested=None):
    if requested == "live" and (not configured or disposable):
        return "unavailable"
    return requested or "inbox"

def eligible_anchors(messages, session, snapshot, prior_through, already):
    return [m["id"] for m in messages if m["session"] == session
            and m["role"] == "owner" and prior_through < m["seq"] <= snapshot
            and m["id"] not in already]

def proposals_valid(messages, session, snapshot, new, proposals, clarification=False):
    source = [m for m in messages if m["session"] == session and m["seq"] <= snapshot]
    used = set()
    for p in proposals:
        ids, sources = p["decisionIds"], p["sourceMessageIds"]
        if (not ids or len(set(ids)) != len(ids) or set(ids) & used or not set(ids) <= set(new)
                or len(set(sources)) != len(sources) or not set(ids) <= set(sources)
                or not p.get("decisionEvidence", "").strip()):
            return False
        selected = [m for m in source if m["id"] in sources]
        if [m["id"] for m in selected] != sources:
            return False
        if not any(m["role"] == "owner" for m in selected):
            return False
        if not any(m["role"] == "agent" and m.get("reporterId") and m.get("reporterLabel") for m in selected):
            return False
        used.update(ids)
    return used == set(new) or clarification

def revision_path(approved, external, current_rev, expected):
    if current_rev != expected:
        return "reconcile"
    return "new-linked-draft" if approved or external else "ordinary-draft-revision"

def live_terminal(mode, response, duplicate, cancelled):
    if mode != "live" or duplicate or cancelled:
        return None
    return response.get("text") if response.get("done") and not response.get("error") and not response.get("tool") else None

class WorkshopExamples(unittest.TestCase):
    def setUp(self):
        self.messages = [
            dict(id="a:1", session="a", role="owner", seq=1),
            dict(id="a:2", session="a", role="agent", reporterId="a-agent", reporterLabel="Agent", seq=2),
            dict(id="a:3", session="a", role="owner", seq=3),
            dict(id="a:4", session="a", role="agent", reporterId="a-agent", reporterLabel="Agent", seq=4),
            dict(id="b:1", session="b", role="owner", seq=1),
            dict(id="a:5", session="a", role="owner", seq=5),
        ]

    def proposal(self, ids, sources):
        return dict(decisionIds=ids, sourceMessageIds=sources, decisionEvidence="Actual attributed workshop agreement interpreted for owner review.")

    def test_natural_anchors_without_manual_tags(self):
        self.assertEqual(eligible_anchors(self.messages,"a",4,0,set()), ["a:1","a:3"])
        self.assertEqual(eligible_anchors(self.messages,"a",5,4,{"a:1"}), ["a:5"])
        self.assertEqual(eligible_anchors(self.messages,"a",4,4,set()), [])

    def test_exact_attributed_source_and_dedup(self):
        valid = self.proposal(["a:1"], ["a:1","a:2"])
        other = self.proposal(["a:3"], ["a:3","a:4"])
        self.assertTrue(proposals_valid(self.messages,"a",4,["a:1","a:3"],[valid,other]))
        self.assertFalse(proposals_valid(self.messages,"a",4,["a:1","a:3"],[valid,valid]))
        for invalid in (self.proposal(["a:1"],["a:1","b:1"]),
                        self.proposal(["a:1"],["a:2","a:1"]),
                        self.proposal(["a:1"],["a:1","a:2","a:5"]),
                        self.proposal(["a:1"],["a:1","a:1","a:2"])):
            self.assertFalse(proposals_valid(self.messages,"a",4,["a:1"],[invalid]))

    def test_unresolved_conflicting_or_missing_reply_requires_clarification(self):
        self.assertFalse(proposals_valid(self.messages,"a",1,["a:1"],[self.proposal(["a:1"],["a:1"])]))
        self.assertFalse(proposals_valid(self.messages,"a",4,["a:1","a:3"],[]))
        self.assertTrue(proposals_valid(self.messages,"a",4,["a:1","a:3"],[],clarification=True))
        spoofed = [dict(m, reporterId=None) for m in self.messages]
        self.assertFalse(proposals_valid(spoofed,"a",4,["a:1"],[self.proposal(["a:1"],["a:1","a:2"])]))
        p = self.proposal(["a:1"],["a:1","a:2"])
        p["decisionEvidence"] = ""
        self.assertFalse(proposals_valid(self.messages,"a",4,["a:1"],[p]))

    def test_scope_revision_never_rewrites_approved(self):
        self.assertEqual(revision_path(False,False,1,1),"ordinary-draft-revision")
        self.assertEqual(revision_path(True,False,2,2),"new-linked-draft")
        self.assertEqual(revision_path(False,True,2,2),"new-linked-draft")
        self.assertEqual(revision_path(False,False,2,1),"reconcile")

    def test_conditional_mode_and_no_fabricated_provider_reply(self):
        self.assertEqual(mode_choice(False,False),"inbox")
        self.assertEqual(mode_choice(False,False,"live"),"unavailable")
        self.assertEqual(mode_choice(True,True,"live"),"unavailable")
        self.assertEqual(mode_choice(True,False,"live"),"live")
        self.assertEqual(mode_choice(True,False,"inbox"),"inbox")
        self.assertEqual(live_terminal("live",{"done":True,"text":"ok"},False,False),"ok")
        for args in (("inbox",{"done":True,"text":"ok"},False,False),
                     ("live",{"done":False,"text":"partial"},False,False),
                     ("live",{"done":True,"text":"ok","tool":True},False,False),
                     ("live",{"done":True,"text":"ok","error":True},False,False),
                     ("live",{"done":True,"text":"ok"},True,False),
                     ("live",{"done":True,"text":"ok"},False,True)):
            self.assertIsNone(live_terminal(*args))

    def test_actual_source_scope_and_api_fields(self):
        ref = (ROOT/"references/workshop-chat.md").read_text()
        for term in ("7f8f0a6b37c593f692ad0ab013d34daa3bd9bfd2","workshop.observe","workshop.claim","workshop.reply",
                     "workshop.generate","workshop.generation_claim","workshop.generated","snapshotSequence",
                     "sourceMessageIds","decisionEvidence","revisesIssueId","expectedDraftRevision","5-minute",
                     "approval:false","createPermit:false","executionPermit:false","makes it read-only",
                     "not** a worker lease","does not itself","/api/workshop/provider","/api/workshop/live/cancel",
                     "WORKSHOP_OLLAMA_API_KEY","WORKSHOP_OLLAMA_MODEL","Codex/ChatGPT","not a Codex token",
                     "Disposable Canary","no attachment metadata/bytes","no redundant Inbox label",
                     "no fresh owner anchor","new owner anchor","Pending Owner Review","no manual decision checkbox"):
            self.assertIn(term.lower().replace("no manual decision checkbox","not a manual decision checkbox"),ref.lower())

if __name__ == "__main__":
    unittest.main()
