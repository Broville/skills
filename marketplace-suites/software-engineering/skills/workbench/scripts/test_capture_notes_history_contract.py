"""Current verified GH123 and older pinned contract examples, not product/provider execution."""
from copy import deepcopy
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def owner_note_transition(note, action, revision, *, owner, linked=False,
                          text=None, confirm=False):
    """Legacy-only synthetic lifecycle; never run these operations on GH123 instances."""
    old_revision = note.get("noteRevision", 0)
    status = note.get("noteStatus", "active")
    if not owner or revision != old_revision or status == "deleted":
        return None
    result = deepcopy(note)
    if action == "edit" and status == "active" and (text or note.get("artifactIds")):
        result["text"] = text or ""
    elif action == "archive" and status == "active":
        result["noteStatus"] = "archived"
    elif action == "restore" and status == "archived":
        result["noteStatus"] = "active"
    elif action == "delete" and confirm and not linked and not note.get("artifactIds"):
        result.update(text="", artifactIds=[], noteStatus="deleted", deletedAt="later")
    else:
        return None
    result.update(noteRevision=old_revision+1, updatedAt="later")
    return result


def note_intake_matches(note, source_id, text, project):
    return (note["id"] == source_id and note.get("noteStatus", "active") != "deleted"
            and note["text"] == text and note["projectId"] in (None, project))



def current_note_scope(scope, *, project, repository, linked, selected, worker,
                       credential, historical=False, historical_authorized=False):
    """Fictional current contract: exact scope and current worker, no project-only context."""
    if not isinstance(scope, dict):
        return False
    if scope.get("kind") == "issue" and set(scope) == {"kind", "issueId", "externalId"}:
        members = [{k: scope[k] for k in ("issueId", "externalId")}]
    elif scope.get("kind") == "batch" and set(scope) == {"kind", "batchId", "members"}:
        members = scope["members"]
        if not isinstance(members, list) or not 2 <= len(members) <= 5:
            return False
    else:
        return False
    if any(set(m) != {"issueId", "externalId"} or not isinstance(m["externalId"], str)
           or not m["externalId"].isdigit() or not m["externalId"].lstrip("0")
           or m["issueId"] not in linked for m in members):
        return False
    issue_ids = [m["issueId"] for m in members]
    if len(set(issue_ids)) != len(issue_ids) or len({m["externalId"] for m in members}) != len(members):
        return False
    issues = [linked[m["issueId"]] for m in members]
    if any(i["project"] != project or i["repository"] != repository or
           i["externalId"] != m["externalId"] or not i["approved"]
           for i, m in zip(issues, members)):
        return False
    if historical:
        return historical_authorized  # distinct caller authorization is a prerequisite
    if not credential or not worker or worker["principal"] != credential or not worker["fresh"] or worker["phase"] != "running" or worker["root"] != selected["root"]:
        return False
    if any(i["state"] != "open" or i["retired"] for i in issues):
        return False
    if scope["kind"] == "issue":
        return issue_ids[0] in selected["members"]
    return scope["batchId"] == selected["batchId"] and issue_ids == selected["members"]


def archive_closed_notes(notes, linked):
    """Synthetic exact completion; retain original contents and once-only history."""
    result = deepcopy(notes)
    for n in result:
        if n["status"] != "active":
            continue
        scope = n.get("scope")
        if not scope:  # legacy unbound archive is separate migration, never guessed here
            continue
        members = ([{k: scope[k] for k in ("issueId", "externalId")}]
                   if scope["kind"] == "issue" else scope["members"])
        if all(m["issueId"] in linked and linked[m["issueId"]]["externalId"] == m["externalId"]
               and linked[m["issueId"]]["state"] == "closed"
               and linked[m["issueId"]]["providerState"] == "closed"
               and linked[m["issueId"]]["stateReason"] == "completed" for m in members):
            n["status"] = "archived"
            n["revision"] += 1
    return result


def routine_notes(notes, scope, *, historical=False, historical_authorized=False):
    """Exact scope only; archived/unbound history excluded from routine context."""
    if not scope or historical and not historical_authorized:
        return []
    return [n["text"] for n in notes if n.get("scope") == scope
            and (n["status"] == "active" or historical and n["status"] == "archived")]

def review_destination(record, active_ids, *, origin="reviews"):
    """Illustrative expected detail, not an implementation of product routing."""
    if not record.get("historical_reference") and record["id"] in active_ids:
        return origin, "actionable", record["id"]
    if record.get("retained"):
        return origin, "readonly", f'history:{record["kind"]}:{record["id"]}:{record["revision"]}'
    return origin, "unavailable", record["id"]


def resolve_detail(origin, detail, *, actual_decision):
    return (origin, None if actual_decision and detail == "actionable" else detail)


class NotesReviewHistoryContract(unittest.TestCase):
    def setUp(self):
        self.note = {"id":"note:fixture","projectId":"fictional","sourceId":"fixture",
                     "channel":"workbench","createdAt":"before","text":"original",
                     "artifactIds":["fictional-private"],"noteRevision":0,"noteStatus":"active"}

    def test_owner_edit_archive_restore_preserve_provenance(self):
        edited=owner_note_transition(self.note,"edit",0,owner=True,text="updated")
        self.assertEqual(edited["text"],"updated")
        archived=owner_note_transition(edited,"archive",1,owner=True)
        self.assertEqual(archived["noteStatus"],"archived")
        self.assertIsNone(owner_note_transition(archived,"edit",2,owner=True,text="changes"))
        restored=owner_note_transition(archived,"restore",2,owner=True)
        self.assertEqual(restored["noteStatus"],"active")
        self.assertEqual(restored["noteRevision"],3)
        for key in ("id","projectId","sourceId","channel","createdAt","artifactIds"):
            self.assertEqual(restored[key],self.note[key])
        self.assertEqual(self.note["text"],"original")

    def test_owner_only_stale_and_legacy_defaults(self):
        for action in ("edit","archive","restore","delete"):
            self.assertIsNone(owner_note_transition(self.note,action,0,owner=False,text="changed",confirm=True))
        self.assertIsNone(owner_note_transition(self.note,"edit",1,owner=True,text="stale"))
        legacy={k:v for k,v in self.note.items() if k not in ("noteRevision","noteStatus")}
        self.assertEqual(owner_note_transition(legacy,"archive",0,owner=True)["noteRevision"],1)

    def test_delete_confirmation_and_retained_evidence_fail_closed(self):
        clean={**self.note,"artifactIds":[]}
        self.assertIsNone(owner_note_transition(clean,"delete",0,owner=True))
        self.assertIsNone(owner_note_transition(clean,"delete",0,owner=True,linked=True,confirm=True))
        self.assertIsNone(owner_note_transition(self.note,"delete",0,owner=True,confirm=True))
        deleted=owner_note_transition(clean,"delete",0,owner=True,confirm=True)
        self.assertEqual(deleted["noteStatus"],"deleted")
        self.assertEqual(deleted["text"],"")
        self.assertEqual(deleted["id"],clean["id"])
        self.assertIsNone(owner_note_transition(deleted,"restore",1,owner=True))
        self.assertFalse(note_intake_matches(deleted,clean["id"],"",clean["projectId"]))
        self.assertEqual(clean["text"],"original")

    def test_note_intake_exact_retained_text_and_project_only(self):
        self.assertTrue(note_intake_matches(self.note,"note:fixture","original","fictional"))
        self.assertFalse(note_intake_matches(self.note,"note:other","original","fictional"))
        self.assertFalse(note_intake_matches(self.note,"note:fixture","rewritten","fictional"))
        self.assertFalse(note_intake_matches(self.note,"note:fixture","original","other"))

    def test_pending_and_exact_history_are_distinct(self):
        record={"id":"pm:fictional:1","kind":"pm_testing","revision":1,"retained":True}
        self.assertEqual(review_destination(record,{record["id"]}),("reviews","actionable",record["id"]))
        self.assertEqual(review_destination(record,set()),("reviews","readonly","history:pm_testing:pm:fictional:1:1"))
        self.assertEqual(review_destination({**record,"retained":False},set()),("reviews","unavailable",record["id"]))

    def test_exact_old_revision_stays_read_only_when_revised_draft_is_pending(self):
        prior={"id":"draft:fictional","kind":"issue_draft","revision":1,
               "retained":True,"historical_reference":True}
        pending={**prior,"revision":2,"historical_reference":False}
        self.assertEqual(review_destination(prior,{prior["id"]}),
                         ("reviews","readonly","history:issue_draft:draft:fictional:1"))
        self.assertEqual(review_destination(pending,{prior["id"]}),("reviews","actionable",prior["id"]))

    def test_internal_detail_and_resolution_preserve_origin(self):
        record={"id":"pm:fictional:1","kind":"pm_testing","revision":1,"retained":True}
        for origin in ("today","projects","issues","reviews","workshops","activity"):
            with self.subTest(origin=origin):
                self.assertEqual(review_destination(record,{record["id"]},origin=origin),
                                 (origin,"actionable",record["id"]))
                self.assertEqual(review_destination(record,set(),origin=origin),
                                 (origin,"readonly","history:pm_testing:pm:fictional:1:1"))
                self.assertEqual(resolve_detail(origin,"actionable",actual_decision=True),(origin,None))
                self.assertEqual(resolve_detail(origin,"actionable",actual_decision=False),(origin,"actionable"))
                self.assertEqual(resolve_detail(origin,"readonly",actual_decision=True),(origin,"readonly"))

    def test_guidance_distinguishes_in_place_deep_link_and_external(self):
        ref=(ROOT/"references/capture-notes-review-history.md").read_text()
        for term in ("active main tab", "#<origin>/detail/<kind>/<encoded-id>",
                     "#reviews/<encoded-id>", "read-only", "typed internal detail stack",
                     "external links", "Do not automatically navigate to Activity",
                     "two routine gates", "actual configured target"):
            self.assertIn(term.lower(),ref.lower())
        self.assertNotIn("route to the corresponding Activity entry",ref)

    def test_actual_guidance_keeps_source_and_authority_boundaries(self):
        ref=(ROOT/"references/capture-notes-review-history.md").read_text()
        for term in ("capture.create","capture.edit","capture.archive","capture.restore","capture.delete",
                     "confirmDelete:true","noteRevision","capture:<id>","capture_note","list_notes",
                     "no separate Capture navigation tab","Archive instead","owner-authenticated",
                     "history:<kind>:<recordId>:<revision>","GET /api/review-history/",
                     "exact retained","no extra routine gates","not fabricate missing historical content",
                     "Issue Library to Revise Draft","new exact pending revision is actionable"):
            with self.subTest(term=term):
                self.assertIn(term.lower(),ref.lower())
        self.assertIn("references/capture-notes-review-history.md",(ROOT/"SKILL.md").read_text())


class CurrentAgentNotesContract(unittest.TestCase):
    def setUp(self):
        self.a = dict(kind="issue", issueId="a", externalId="101")
        self.b = dict(kind="issue", issueId="b", externalId="102")
        self.batch = dict(kind="batch", batchId="batch-a", members=[
            dict(issueId="a", externalId="101"), dict(issueId="b", externalId="102")])
        self.linked = {k: dict(project="project", repository="555", externalId=v,
                              approved=True, state="open", retired=False,
                              providerState="open", stateReason=None)
                       for k, v in (("a", "101"), ("b", "102"))}
        self.selected = dict(root="a", batchId="batch-a", members=["a", "b"])
        self.worker = dict(principal="agent", fresh=True, phase="running", root="a")

    def valid(self, scope, **changes):
        args = dict(project="project", repository="555", linked=self.linked,
                    selected=self.selected, worker=self.worker, credential="agent")
        args.update(changes)
        return current_note_scope(scope, **args)

    def test_exact_issue_and_ordered_batch_only_under_current_worker(self):
        self.assertTrue(self.valid(self.a))
        self.assertTrue(self.valid(self.b))
        self.assertTrue(self.valid(self.batch))
        for scope in (None, {"kind": "project"}, {**self.a, "externalId": "999"},
                      {**self.batch, "members": list(reversed(self.batch["members"]))},
                      {**self.batch, "members": [self.batch["members"][0]] * 2}):
            self.assertFalse(self.valid(scope))
        self.assertFalse(self.valid(self.a, project="other"))
        self.assertFalse(self.valid(self.a, repository="other"))
        self.assertFalse(self.valid(self.a, credential="other"))
        self.assertFalse(self.valid(self.a, worker={**self.worker, "fresh": False}))
        self.assertFalse(self.valid(self.a, worker={**self.worker, "phase": "paused"}))

    def test_completed_issue_archives_once_batch_waits_for_every_member(self):
        notes = [dict(scope=scope, status="active", text=text, revision=0,
                      artifactIds=["original-evidence"]) for scope, text in
                 ((self.a, "one"), (self.batch, "batch"), (None, "unbound"))]
        self.linked["a"].update(state="closed", providerState="closed", stateReason="completed")
        partial = archive_closed_notes(notes, self.linked)
        self.assertEqual([n["status"] for n in partial], ["archived", "active", "active"])
        self.linked["b"].update(state="closed", providerState="closed", stateReason="not_planned")
        self.assertEqual(archive_closed_notes(partial, self.linked), partial)
        self.linked["b"]["stateReason"] = "completed"
        complete = archive_closed_notes(partial, self.linked)
        self.assertEqual([n["status"] for n in complete], ["archived", "archived", "active"])
        self.assertEqual([n["revision"] for n in complete], [1, 1, 0])
        self.assertEqual(archive_closed_notes(complete, self.linked), complete)
        self.assertEqual([n["text"] for n in complete], [n["text"] for n in notes])
        self.assertEqual([n["artifactIds"] for n in complete], [n["artifactIds"] for n in notes])
        self.assertEqual(routine_notes(complete, self.a), [])
        self.assertEqual(routine_notes(complete, None), [])
        self.assertEqual(routine_notes(complete, self.a, historical=True), [])
        self.assertEqual(routine_notes(complete, self.a, historical=True, historical_authorized=True), ["one"])
        self.assertFalse(self.valid(self.a))
        self.assertFalse(self.valid(self.a, historical=True))
        self.assertTrue(self.valid(self.a, historical=True, historical_authorized=True))

    def test_current_guidance_and_legacy_routes_are_distinct(self):
        entry = (ROOT/"SKILL.md").read_text()
        ref = (ROOT/"references/capture-notes-review-history.md").read_text()
        current, legacy = ref.split("## Older Verified Instances Only", 1)
        for term in ("GH123", "Request Issue", "current authenticated running worker lease",
                     'kind:"issue"', 'kind:"batch"', "history=1", "verified completed closure",
                     "never delete records", "archive once", "immutable provenance", "noteScope"):
            self.assertIn(term.lower(), current.lower())
        self.assertIn("capture.edit", legacy)
        self.assertNotIn("capture.edit", current)
        self.assertIn("standalone Workshop and owner Capture/Notes are retired", entry)
        self.assertNotIn("plus to Capture", entry)
        self.assertIn("independently verified older", entry)
        self.assertIn("one **Acceptance Criteria**", (ROOT/"references/issue-drafts.md").read_text())
        self.assertIn("every exact member", (ROOT/"references/nine-phase-workflow.md").read_text())


if __name__ == "__main__":
    unittest.main()
