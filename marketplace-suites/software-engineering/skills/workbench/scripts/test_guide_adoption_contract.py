"""Offline example of link state; not an actual Guide or ACL verification."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def projection(known=False, fresh=False, status=None, native=False, pending=False):
    if fresh and status == "exists":
        return "external"
    if native:
        return "native"
    if pending:
        return "pending"
    if fresh and status == "absent" and not known:
        return "absent"
    return "stale" if known else "unavailable"

def can_link(existing_url, new_url, current_rev, expected, pending_id=None, supplied_id=None):
    return (current_rev == expected and (not existing_url or existing_url == new_url)
            and (not pending_id or pending_id == supplied_id))

class GuideAdoptionExamples(unittest.TestCase):
    def test_external_and_native_link_not_duplicate(self):
        self.assertEqual(projection(known=True, fresh=True, status="exists"), "external")
        self.assertEqual(projection(native=True), "native")
        self.assertEqual(projection(known=True, status="unavailable"), "stale")

    def test_verified_absence_pending_then_verified_link(self):
        self.assertEqual(projection(fresh=True, status="absent"), "absent")
        self.assertEqual(projection(pending=True), "pending")
        self.assertFalse(can_link(None, "guide", 2, 2, "request", "other"))
        self.assertTrue(can_link(None, "guide", 2, 2, "request", "request"))
        self.assertEqual(projection(known=True, fresh=True, status="exists", pending=True), "external")

    def test_unknown_stale_identity_and_revision(self):
        self.assertEqual(projection(), "unavailable")
        self.assertEqual(projection(known=True, fresh=True, status="absent"), "stale")
        self.assertFalse(can_link("original", "other", 2, 2))
        self.assertFalse(can_link("original", "original", 3, 2))

    def test_actual_contract_documented(self):
        self.assertIn("(references/guide-adoption.md)", (ROOT/"SKILL.md").read_text())
        ref = (ROOT/"references/guide-adoption.md").read_text()
        for term in ("guide.link", "guide.request", "expectedRevision", "24 hours",
                     "owner_verified", "public_verified", "requestId", "historical", "candidate",
                     "verified absence", "guideLinkRevision"):
            self.assertIn(term.lower(), ref.lower())

if __name__ == "__main__":
    unittest.main()
