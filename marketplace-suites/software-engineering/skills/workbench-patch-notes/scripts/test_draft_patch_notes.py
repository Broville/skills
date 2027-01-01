import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from draft_patch_notes import render, normalize, unique_json_pairs

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = json.loads((ROOT / "references/fictional-comparison.json").read_text())


class DraftTest(unittest.TestCase):
    def changed(self, **values):
        obj = copy.deepcopy(FIXTURE)
        obj.update(values)
        return obj

    def row_changed(self, **values):
        obj = copy.deepcopy(FIXTURE)
        obj["changes"][0].update(values)
        return obj

    def test_duplicate_pr_outcome_collapses(self):
        self.assertEqual(len(normalize(FIXTURE)), 3)
        self.assertEqual(render(FIXTURE).count("PR #12"), 1)

    def test_exact_workbench_grammar(self):
        self.assertEqual(render(FIXTURE, True).splitlines(), [
            "Patch notes",
            "Added: Added a compact inventory view for smaller screens.",
            "Fixed: Fixed a menu that could lose its selection.",
            "Removed: Removed the redundant inventory shortcut.",
        ])

    def test_source_not_installed(self):
        self.assertIn("Installed / deployed: unverified.", render(FIXTURE))
        self.assertIn("formatter did not inspect repository", render(FIXTURE))

    def test_two_outcomes_same_pr(self):
        obj = copy.deepcopy(FIXTURE)
        obj["changes"][1].update(summary="Improved the inventory layout.", category="Changed")
        self.assertEqual(len(normalize(obj)), 4)

    def test_pr_commit_overlap_rejected(self):
        with self.assertRaises(ValueError):
            normalize(self.row_changed(pr=None))

    def test_duplicate_outcome_category_conflict(self):
        obj = copy.deepcopy(FIXTURE)
        obj["changes"][1]["category"] = "Changed"
        with self.assertRaises(ValueError):
            normalize(obj)

    def test_reject_incomplete_and_diverged(self):
        for values in (dict(coverage="partial"), dict(ancestry="unknown"), dict(ancestry="diverged")):
            with self.subTest(values=values), self.assertRaises(ValueError):
                normalize(self.changed(**values))

    def test_strict_immutable_scope(self):
        for values in (dict(repository="https://other.test/a"), dict(branch="../main"), dict(base="main"),
                       dict(head="short"), dict(start="2027-01-01T00:00:00"), dict(end="2026-01-01T00:00:00Z"),
                       dict(redaction_reviewed=False), dict(extra="secret")):
            with self.subTest(values=values), self.assertRaises(ValueError):
                normalize(self.changed(**values))

    def test_base_outside_range(self):
        with self.assertRaises(ValueError):
            normalize(self.row_changed(commits=[FIXTURE["base"]]))

    def test_invalid_unsafe_notes(self):
        for note in ("<script>no</script>", "line\nSecurity: other", "https://secret.test/a", "token=abc",
                     "file:///private/secret", "secret /private/path", "bearer abc", "a"*241):
            with self.subTest(note=note), self.assertRaises(ValueError):
                normalize(self.row_changed(summary=note))

    def test_no_changes_vs_incomplete(self):
        self.assertIn("No notable net changes", render(self.changed(changes=[])))
        with self.assertRaises(ValueError):
            render(self.changed(changes=[]), True)

    def test_identical_head_base_no_entries(self):
        with self.assertRaises(ValueError):
            normalize(self.changed(base=FIXTURE["head"]))

    def test_deprecation_separate(self):
        obj = copy.deepcopy(FIXTURE)
        obj["changes"][2]["category"] = "Deprecated"
        self.assertIn("## Deprecated", render(obj))
        with self.assertRaises(ValueError):
            render(obj, True)

    def test_unknown_field(self):
        with self.assertRaises(ValueError):
            normalize(self.row_changed(payload="private"))

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            unique_json_pairs([("base", "1"), ("base", "2")])

    def test_cli_invalid_does_not_echo(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/draft_patch_notes.py")],
            input=b'{"secret":"hidden-value"}', capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(b"hidden-value", result.stderr)
        self.assertFalse(result.stdout)

    def test_cli_fixture_entrypoint(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/draft_patch_notes.py"), "--workbench-summary"],
            input=json.dumps(FIXTURE).encode(), capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.decode().strip(), render(FIXTURE, True))


if __name__ == "__main__":
    unittest.main()
