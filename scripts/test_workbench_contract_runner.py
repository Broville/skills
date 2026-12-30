"""Regression tests for complete Workbench CI fixture inventory and failure propagation."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from run_workbench_contract_fixtures import REVIEWED_FIXTURES, inventory, run_form, verify_forms


class RunnerPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def package(self, name):
        p = self.root / name
        (p / "scripts").mkdir(parents=True)
        for fixture in REVIEWED_FIXTURES:
            (p / "scripts" / fixture).write_text("# reviewed synthetic fixture\n")
        (p / "SKILL.md").write_text("synthetic package")
        return p

    def test_every_reviewed_fixture_runs_once_in_order(self):
        p = self.package("canonical")
        calls = []
        run_form("fixture", p, lambda cmd, **kw: calls.append((cmd, kw)))
        self.assertEqual([Path(c[0][-1]).name for c in calls], list(REVIEWED_FIXTURES))
        self.assertTrue(all(c[1]["check"] and c[1]["cwd"] == p for c in calls))

    def test_missing_or_unreviewed_fixture_fails(self):
        p = self.package("canonical")
        (p / "scripts" / REVIEWED_FIXTURES[0]).unlink()
        with self.assertRaisesRegex(ValueError, "missing="):
            inventory(p)
        (p / "scripts" / REVIEWED_FIXTURES[0]).write_text("# reviewed synthetic fixture\n")
        (p / "scripts/test_new_contract.py").write_text("# unreviewed")
        with self.assertRaisesRegex(ValueError, "unexpected="):
            inventory(p)

    def test_generated_or_installed_drift_fails(self):
        canonical, generated, installed = (self.package(n) for n in ("canonical", "generated", "installed"))
        for package in (canonical, generated):
            (package / ".codex-plugin").mkdir()
            (package / ".codex-plugin/plugin.json").write_text("metadata")
        forms = [("canonical", canonical), ("generated", generated), ("installed", installed)]
        verify_forms(canonical, forms)
        for package in (generated, installed):
            with self.subTest(package=package):
                path = package / "scripts" / REVIEWED_FIXTURES[0]
                path.write_text("# drift")
                with self.assertRaisesRegex(ValueError, "bytes differ"):
                    verify_forms(canonical, forms)
                path.write_text("# reviewed synthetic fixture\n")

    def test_fixture_failure_is_fatal(self):
        p = self.package("canonical")
        calls = []
        def fail(cmd, **kwargs):
            calls.append(cmd)
            raise subprocess.CalledProcessError(1, cmd)
        with self.assertRaises(subprocess.CalledProcessError):
            run_form("fixture", p, fail)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
