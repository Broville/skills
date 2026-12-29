"""Read-only illustrations of evidence freshness; no provider calls or status writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def current_evidence(required, receipt):
    """Synthetic examples: prior source evidence is historical, not erased."""
    if not receipt or not receipt.get("available"):
        return "unavailable"
    if receipt.get("source") != required.get("source"):
        return "stale"
    if receipt.get("kind") != required.get("kind"):
        return "unqualified"
    if receipt.get("context") != required.get("context"):
        return "unqualified"
    if receipt.get("state") != "success":
        return "unqualified"
    return "current"


class ReconciliationExamples(unittest.TestCase):
    def test_matching_check_event_and_changed_head(self):
        required = dict(kind="check", source="head-a", context="PR7/required")
        receipt = dict(required, available=True, state="success")
        self.assertEqual(current_evidence(required, receipt), "current")
        self.assertEqual(current_evidence(dict(required, source="head-b"), receipt), "stale")
        self.assertEqual(current_evidence(required, dict(receipt, context="main")), "unqualified")
        self.assertEqual(current_evidence(required, dict(receipt, state="cancelled")), "unqualified")
        self.assertEqual(current_evidence(required, dict(receipt, state="failure")), "unqualified")

    def test_guide_pointer_move_and_missing_deployment(self):
        required = dict(kind="guide", source="release-a", context="current")
        receipt = dict(required, available=True, state="success")
        self.assertEqual(current_evidence(dict(required, source="release-b"), receipt), "stale")
        self.assertEqual(current_evidence(dict(kind="deployment", source="digest-a", context="prod"), None), "unavailable")
        self.assertEqual(current_evidence(required, dict(receipt, available=False)), "unavailable")
        self.assertEqual(receipt["source"], "release-a")  # historical receipt retained

    def test_doc_routes_and_scope_boundaries(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        ref = (ROOT / "references/reconciliation.md").read_text(encoding="utf-8")
        self.assertIn("(references/reconciliation.md)", entry)
        for required in ("issue.adapter", "worker.lifecycle", "pm.showcase",
                         "adapter.event", "adapter.observe", "adapter.due",
                         "not required for ordinary reporting", "before an exact PM review",
                         "at least once per minute", "Stop at terminal state",
                         "not an external write permit", "Never mutate grants",
                         "never retry an ambiguous provider write blindly"):
            self.assertIn(required, ref)


if __name__ == "__main__":
    unittest.main()
