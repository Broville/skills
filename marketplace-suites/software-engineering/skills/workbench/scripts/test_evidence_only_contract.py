"""Offline examples of the documented contract; never call or simulate a provider."""
from pathlib import Path
import re
import unittest

SHA = "0123456789abcdef0123456789abcdef01234567"
ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references/evidence-only.md"
MODE = "Work Mode: Evidence Only (No Repository Changes)"


def eligible(title, body, *, read_only=True, designated_pr=False, batch=False):
    """A conservative example for an already owner-approved scope."""
    return (
        read_only and not designated_pr and not batch
        and bool(re.match(r"^(Audit|Analyze|Assess|Investigate|Inspect|Review)\b", title))
        and MODE in body.splitlines()
    )


def candidate(start, ending, generation, seq, revision):
    if start != ending or not re.fullmatch(r"[0-9a-f]{40}", ending):
        raise ValueError("unchanged full commit required")
    return f"evidence:{ending}:{generation}:{seq}:{revision}"


class EvidenceOnlyExamples(unittest.TestCase):
    def test_read_only_draft(self):
        self.assertTrue(eligible("Audit catalog", f"Scope\n{MODE}\nFindings"))
        self.assertFalse(eligible("Implement catalog", MODE))
        self.assertFalse(eligible("Audit catalog", f"Use {MODE}"))
        self.assertFalse(eligible("Audit catalog", MODE, read_only=False))
        self.assertFalse(eligible("Audit catalog", MODE, designated_pr=True))
        self.assertFalse(eligible("Audit catalog", MODE, batch=True))

    def test_unchanged_source_exact_candidate(self):
        expected = f"evidence:{SHA}:2:7:1"
        self.assertEqual(candidate(SHA, SHA, 2, 7, 1), expected)
        self.assertIn(expected, REFERENCE.read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            candidate(SHA, "f" * 40, 2, 7, 1)
        with self.assertRaises(ValueError):
            candidate("0123456", "0123456", 2, 7, 1)
        self.assertNotEqual(candidate(SHA, SHA, 2, 8, 1), expected)
        self.assertNotEqual(candidate(SHA, SHA, 2, 7, 2), expected)

    def test_document_routes_and_authority_boundary(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        showcase = (ROOT / "references/pm-showcase.md").read_text(encoding="utf-8")
        ref = REFERENCE.read_text(encoding="utf-8")
        self.assertIn("(references/evidence-only.md)", entry)
        self.assertIn("(evidence-only.md)", showcase)
        for required in ("pm.evidence_scope", "noSourceChanges: true",
                         'candidateType:"evidence_only"', "mergeAfterPM:false",
                         "not an execution permit", "actual closed state",
                         "No merge, release or Production authority", "Omit PR/check fields entirely"):
            self.assertIn(required, ref)


if __name__ == "__main__":
    unittest.main()
