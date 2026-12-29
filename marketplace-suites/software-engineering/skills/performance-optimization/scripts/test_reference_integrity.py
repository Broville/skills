"""Deterministic read-only fixture: route reference examples and decisions."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def example_verdict(baseline, candidate, noise, same_conditions, correctness):
    """Synthetic lower-is-better metric, no live measurement."""
    if not same_conditions:
        return "remeasure"
    if not correctness:
        return "revert"
    return "keep" if baseline - candidate > noise else "revert"


def anchors(text):
    return {
        re.sub(r"[^\w\- ]", "", line.lower()).replace(" ", "-")
        for line in re.findall(r"^#{1,6} (.+)$", text, re.M)
    }


class ReferenceFixture(unittest.TestCase):
    def test_each_reference_link_and_anchor_resolves(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((references/[^)]+)\)", skill)
        self.assertGreaterEqual(len(links), 10)
        for link in links:
            with self.subTest(link=link):
                path, _, anchor = link.partition("#")
                target = ROOT / path
                self.assertTrue(target.is_file())
                if anchor:
                    self.assertIn(anchor, anchors(target.read_text(encoding="utf-8")))

    def test_examples_and_safeguards_retained(self):
        backend = (ROOT / "references/backend-patterns.md").read_text(encoding="utf-8")
        frontend = (ROOT / "references/frontend-patterns.md").read_text(encoding="utf-8")
        measure = (ROOT / "references/measurement-and-guardrails.md").read_text(encoding="utf-8")
        for expected in ("db.tasks.findMany", "orderBy", "EXPLAIN ANALYZE", "connection ceiling", "tenant", "permission", "Public API data ONLY", "invalidation"):
            with self.subTest(expected=expected):
                self.assertIn(expected.lower(), backend.lower())
        for expected in ("fetchpriority", "srcset", "React.memo", "useMemo", "Suspense", "lazy("):
            with self.subTest(expected=expected):
                self.assertIn(expected, frontend)
        for expected in ("web-vitals", "TTFB", "pool", "Neutral", "Lighthouse", "baseline"):
            if expected == "Neutral":
                self.assertIn("reverted", measure)
            else:
                self.assertIn(expected.lower(), measure.lower())

    def test_meaningful_gain_and_correctness(self):
        self.assertEqual(example_verdict(240, 90, 15, True, True), "keep")
        self.assertEqual(example_verdict(240, 235, 15, True, True), "revert")
        self.assertEqual(example_verdict(240, 225, 15, True, True), "revert")
        self.assertEqual(example_verdict(240, 250, 15, True, True), "revert")
        self.assertEqual(example_verdict(240, 90, 15, True, False), "revert")
        self.assertEqual(example_verdict(240, 90, 15, False, True), "remeasure")


if __name__ == "__main__":
    unittest.main(verbosity=2)
