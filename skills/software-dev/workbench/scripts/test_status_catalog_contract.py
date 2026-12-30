"""Offline owner-facing status examples, not real worker state or a status writer."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SHARED = ("Queued", "Working", "Verifying", "Needs Review", "Deploying", "Blocked", "On Hold")
ISSUE = SHARED + ("Closed", "Canceled")
PROJECT = SHARED + ("Idle", "Shelved")

def selected(worker=None, checks=None, review=False, release=None, source_only=False,
             restricted=False, closed=False, canceled=False):
    if closed:
        return "Closed"
    if canceled:
        return "Canceled"
    if restricted:
        return "On Hold"
    if checks == "failed" or release == "blocked" or worker == "failed":
        return "Blocked"
    if review:
        return "Needs Review"
    if release:
        return "Verifying" if source_only or release in ("merged", "verified") else "Deploying"
    if worker == "running-current":
        return "Working"
    if worker == "held":
        return "On Hold"
    if checks == "pending" or worker in ("expired", "succeeded"):
        return "Verifying"
    return "Queued"

class StatusExamples(unittest.TestCase):
    def test_exact_catalog_and_entity_roles(self):
        self.assertEqual(len(set(ISSUE + PROJECT)), 11)
        self.assertNotIn("Closed", PROJECT)
        self.assertNotIn("Idle", ISSUE)

    def test_normal_two_gates_and_delivery(self):
        self.assertEqual(selected(review=True), "Needs Review")
        self.assertEqual(selected(), "Queued")
        self.assertEqual(selected(worker="running-current"), "Working")
        self.assertEqual(selected(checks="pending"), "Verifying")
        self.assertEqual(selected(worker="succeeded", review=True), "Needs Review")
        self.assertEqual(selected(release="publishing"), "Deploying")
        self.assertEqual(selected(release="verified"), "Verifying")
        self.assertEqual(selected(closed=True), "Closed")
        self.assertEqual(selected(release="qualified", source_only=True), "Verifying")

    def test_fail_closed_held_and_historical(self):
        self.assertEqual(selected(worker="expired"), "Verifying")
        self.assertEqual(selected(checks="failed"), "Blocked")
        self.assertEqual(selected(worker="held"), "On Hold")
        self.assertEqual(selected(restricted=True), "On Hold")
        self.assertEqual(selected(canceled=True), "Canceled")

    def test_guidance_links_all_eleven(self):
        self.assertIn("(references/status-catalog.md)", (ROOT/"SKILL.md").read_text())
        ref = (ROOT/"references/status-catalog.md").read_text()
        for label in set(ISSUE+PROJECT):
            self.assertIn(label, ref)
        for term in ("presentationStatus", "one active issue/batch", "provider closure",
                     "raw technical", "not Working", "never manually write"):
            self.assertIn(term.lower(), ref.lower())

if __name__ == "__main__":
    unittest.main()
