"""Fictional active/record/cursor replay; not a Workbench client or execution authority."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
def digest(record):
    # For these fictional JSON values, mirrors JS JSON.stringify insertion order.
    return hashlib.sha256(json.dumps(record, ensure_ascii=False,
        separators=(",", ":")).encode("utf-8")).hexdigest()

def resolve(ref, value, revision, project, credential):
    if value is None or ref["project"] != project or ref["credential"] != credential:
        return None
    if revision != ref["revision"] or value.get("id") != ref["id"]:
        return None
    return value if digest(value) == ref["sha256"] else None

def changes(cursor, *, project, credential, source, active_digest, lease, revision):
    if not cursor or (cursor["project"], cursor["credential"], cursor["source"]) != (
            project, credential, source):
        return {"rejected": True}
    if cursor["active"] != active_digest or cursor["lease"] != lease:
        return {"unchanged": False, "refreshRequired": True}
    return {"unchanged": True, "revision": revision, "cursor": {**cursor, "revision": revision}}

def decision(state):
    # Return the next check, never an execution permit. Full/compact share this.
    if not state.get("complete") or not state.get("records_ok") or not state.get("source_current"):
        return "reconcile"
    if not state.get("draft_approved"):
        return "owner-draft"
    if state.get("receipt_unknown"):
        return "lookup-only"
    if state.get("lease") == "expired":
        return "reconcile-lease"
    if not state.get("checks"):
        return "qualify"
    if not state.get("pm_approved"):
        return "owner-pm"
    if not state.get("release"):
        return "verify-release-scope"
    if not state.get("guide"):
        return "verify-guide"
    if not state.get("closed"):
        return "verify-closure"
    return "reconcile-cleanup"

def compact(full):
    return {k: v for k, v in full.items() if k not in {"historical", "repeat_body", "raw_logs"}}

class CompactExamples(unittest.TestCase):
    def test_same_next_action_across_phases(self):
        base = dict(complete=True, records_ok=True, source_current=True, draft_approved=True,
                    receipt_unknown=False, lease="current", checks=True, pm_approved=True,
                    release=True, guide=True, closed=True, executionPermit=False,
                    historical=["retained history"], repeat_body="duplicate", raw_logs="preserved")
        for changed, expected in (
            ({"draft_approved": False}, "owner-draft"),
            ({"receipt_unknown": True}, "lookup-only"),
            ({"lease": "expired"}, "reconcile-lease"),
            ({"checks": False}, "qualify"),
            ({"pm_approved": False}, "owner-pm"),
            ({"release": False}, "verify-release-scope"),
            ({"guide": False}, "verify-guide"),
            ({"closed": False}, "verify-closure"),
            ({}, "reconcile-cleanup"),
            ({"complete": False}, "reconcile"),
            ({"records_ok": False}, "reconcile"),
        ):
            full = {**base, **changed}
            with self.subTest(changed=changed):
                self.assertEqual(decision(full), expected)
                self.assertEqual(decision(compact(full)), expected)
                self.assertFalse(compact(full)["executionPermit"])
        self.assertIn("historical", base)

    def test_record_digest_and_distinct_authority(self):
        original = {"id": "fictional-pm", "candidate": "C", "decision": "approved", "owner": "human-á"}
        ref = {"id": original["id"], "revision": 10, "sha256": digest(original),
               "project": "P", "credential": "A"}
        self.assertEqual(resolve(ref, original, 10, "P", "A"), original)
        for value, rev, proj, cred in ((None, 10, "P", "A"), (original, 11, "P", "A"),
                (original, 10, "Q", "A"), (original, 10, "P", "B"),
                ({**original, "owner": "agent"}, 10, "P", "A"),
                ({**original, "candidate": "D"}, 10, "P", "A")):
            self.assertIsNone(resolve(ref, value, rev, proj, cred))
        self.assertNotEqual(digest(original), digest({**original, "owner": "agent"}))

    def test_unchanged_cursor_and_real_lease_change(self):
        cursor = dict(project="P", credential="A", source="S", active="D", lease="current", revision=10)
        args = dict(project="P", credential="A", source="S", active_digest="D", lease="current", revision=11)
        same = changes(cursor, **args)
        self.assertTrue(same["unchanged"])
        self.assertEqual(same["cursor"]["revision"], 11)
        self.assertEqual(changes(cursor, **{**args, "lease": "expired", "revision": 10}),
                         {"unchanged": False, "refreshRequired": True})
        self.assertTrue(changes(cursor, **{**args, "active_digest": "E"})["refreshRequired"])
        for key in ("credential", "project", "source"):
            self.assertTrue(changes(cursor, **{**args, key: "foreign"})["rejected"])

    def test_checkpoint_no_loss(self):
        full = dict(member_ids=["I1","I2"], scope_ref="R", head="H", tree="T",
                    worker="W", lease_fence="F", phase=6, next_action="verify-release-scope",
                    blocker=None, owner_gate="PM1", command="test", result="passed",
                    log_digest="L", release_ref="R2", guide_ref="G", rollback="prior",
                    historical=["kept"], raw_logs="kept", repeat_body="same")
        reduced = compact(full)
        for key in full.keys() - {"historical", "raw_logs", "repeat_body"}:
            self.assertEqual(reduced[key], full[key])
        self.assertEqual(full["raw_logs"], "kept")

    def test_guidance_exact_routes_and_boundaries(self):
        rest = (ROOT/"references/rest-agent-access.md").read_text()
        phase = (ROOT/"references/nine-phase-workflow.md").read_text()
        for term in ("/workflow/active", "/workflow/changes", "/workflow/records/",
                     "JSON.stringify(record)", "refreshRequired", "lease expiry",
                     "executionPermit:false", "2,349,962", "93,579", "223",
                     "not billed token", "older supported pinned"):
            self.assertIn(term.lower(), rest.lower())
        for term in ("Phase-Specific Restart Checkpoints", "lease/fence", "rollback",
                     "exact approval", "two", "next permitted action"):
            self.assertIn(term.lower(), phase.lower())

if __name__ == "__main__":
    unittest.main()
