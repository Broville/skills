"""Offline readability examples; never generate an approval or amend real history."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def bind(summary, revision, candidate=None):
    if not summary["summary"].strip() or len(summary["summary"]) > 1600:
        return None
    if len(summary.get("whatToTest", [])) > 20 or len(summary.get("limitations", [])) > 10:
        return None
    return dict(summary, revision=revision, candidate=candidate)

def current(record, revision, candidate):
    return record["revision"] == revision and record["candidate"] == candidate

def markdown_summary(body):
    lines = body.splitlines()
    values, active, fenced = [], False, False
    for line in lines:
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.startswith("## "):
            active = line.lower() == "## summary"
        elif active and line.strip():
            values.append(line)
    return "\n".join(values) or None

class OwnerFacingExamples(unittest.TestCase):
    def test_legacy_body_unchanged_and_fence_ignored(self):
        body = "## Summary\nOpen settings without losing your place.\n## Technical Details\n```\n## Summary\nnot real\n```\n- exact source"
        original = body.encode()
        self.assertEqual(markdown_summary(body), "Open settings without losing your place.")
        self.assertEqual(body.encode(), original)
        self.assertIsNone(markdown_summary("## Technical Details\nExisting record"))

    def test_canonical_summary_bound_to_exact_candidate(self):
        rec = bind({"summary":"Try the dialog", "whatToTest":["Open and close"], "limitations":["One test pending"]}, 2, "head-a")
        self.assertTrue(current(rec, 2, "head-a"))
        self.assertFalse(current(rec, 3, "head-a"))
        self.assertFalse(current(rec, 2, "head-b"))
        self.assertIsNone(bind({"summary": "x"*1601}, 2))

    def test_batch_members_and_distinct_blocker(self):
        a = bind({"summary":"Open dialog"}, 1, "combined")
        b = bind({"summary":"Check contrast","limitations":["Check pending"]}, 2, "combined")
        self.assertTrue(current(a, 1, "combined"))
        self.assertTrue(current(b, 2, "combined"))
        self.assertFalse(current(b, 1, "combined"))
        self.assertEqual(b["limitations"], ["Check pending"])

    def test_actual_fields_and_technical_details(self):
        ref = (ROOT/"references/owner-facing-reviews.md").read_text()
        for term in ("ownerSummary", "draftRevision", "Technical Details", "byte-for-byte",
                     "Response Required", "two routine gates", "complete individual acceptance"):
            self.assertIn(term.lower(), ref.lower())

if __name__ == "__main__":
    unittest.main()
