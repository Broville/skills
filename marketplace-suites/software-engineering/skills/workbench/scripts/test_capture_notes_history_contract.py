"""Illustrative offline contract checks, not product or provider execution."""
from copy import deepcopy
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def owner_note_transition(note, action, revision, *, owner, linked=False,
                          text=None, confirm=False):
    """Synthetic expected lifecycle; never accesses a real Workbench record."""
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


if __name__ == "__main__":
    unittest.main()
