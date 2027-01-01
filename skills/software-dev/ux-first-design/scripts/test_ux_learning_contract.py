"""Actual synthetic Git commit/diff tests; no network or publication."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from ux_learning_contract import (ALLOWED, CATEGORY, DOMAIN, GENERATED, LESSONS, SKILL,
                                  SKILL_MD, SKILL_PLUGIN, SUITE_PLUGINS, Refused,
                                  check_lesson, inspect_candidate)

LESSON = "Keep a visible recovery action when a delayed operation leaves the current task uncertain."


class Fixture:
    def __init__(self, path):
        self.path = Path(path)
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_AUTHOR_NAME": "Fictional", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                    "GIT_COMMITTER_NAME": "Fictional", "GIT_COMMITTER_EMAIL": "fixture@example.invalid"}
        self.git("init", "-q")
        self.old = {
            SKILL_MD: '---\nversion: "0.3.0"\n---\nExisting text.\n',
            LESSONS: "# Transferable Principles\n\nExisting evidence only.\n",
            SKILL_PLUGIN: '{\n  "version": "0.3.0",\n  "name": "ux-first-design"\n}\n',
            CATEGORY: '{\n  "version": "1.7.0",\n  "name": "broville-software-dev"\n}\n',
            DOMAIN: 'Suite("design", "Design", "Fictional", version="1.2.0"),\nSuite("other", "Other", "Fictional", version="1.2.0"),\n',
            **{path: '{\n  "version": "1.2.0",\n  "name": "broville-suite-design"\n}\n' for path in SUITE_PLUGINS},
        }
        for p in (SKILL_MD, LESSONS, SKILL_PLUGIN):
            self.old[GENERATED + p[len(SKILL):]] = self.old[p]
        assert set(self.old) == ALLOWED
        self.write(self.old)
        self.write({"README.md": "Unrelated existing data.\n"})
        self.base, _ = self.commit("fictional base")
        self.new = dict(self.old)
        self.new[LESSONS] += "\n- " + LESSON + "\n"
        for p in (SKILL_MD, SKILL_PLUGIN):
            self.new[p] = self.old[p].replace("0.3.0", "0.3.1")
        self.new[CATEGORY] = self.old[CATEGORY].replace("1.7.0", "1.7.1")
        self.new[DOMAIN] = self.old[DOMAIN].replace('version="1.2.0"', 'version="1.2.1"', 1)
        for p in SUITE_PLUGINS:
            self.new[p] = self.old[p].replace("1.2.0", "1.2.1")
        for p in (SKILL_MD, LESSONS, SKILL_PLUGIN):
            self.new[GENERATED + p[len(SKILL):]] = self.new[p]

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.path), "-c", "core.hooksPath=/dev/null", *args],
                                       env=self.env, stderr=subprocess.DEVNULL).decode().strip()

    def write(self, rows):
        for path, content in rows.items():
            f = self.path / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(content)

    def commit(self, title):
        self.git("add", "--all")
        self.git("commit", "-qm", title)
        return self.git("rev-parse", "HEAD"), self.git("rev-parse", "HEAD^{tree}")

    def candidate(self, changes=None):
        self.write({**self.new, **(changes or {})})
        candidate, tree = self.commit("fictional narrow lesson")
        return dict(repository="Broville/skills", base=self.base, observed_main=self.base,
                    candidate=candidate, tree=tree, validation_tree=tree, checks_passed=True,
                    source_kind="pm_changes_requested", evidence_digest="e"*64, lesson=LESSON,
                    transferable=True, privacy_reviewed=True, semantic_deduplicated=True,
                    product_verified=False, initial_policy_approved=True,
                    provider_scope_verified=True, protected_automation_verified=True,
                    shared_coordination_verified=True)


class UXLearningTests(unittest.TestCase):
    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return Fixture(temp.name)

    def test_exact_real_git_diff_local_only_when_product_pending(self):
        f = self.fixture(); r = f.candidate()
        result = inspect_candidate(f.path, r)
        self.assertEqual(result["status"], "local_proposal_only")
        self.assertFalse(result["execution_permit"])
        self.assertEqual(result["version"], "0.3.1")
        self.assertNotIn("lesson", result)
        self.assertEqual(set(result["paths"]), ALLOWED)
        # The exact fixture remains non-authorizing even when all synthetic
        # capability observations are present.
        result = inspect_candidate(f.path, {**r, "product_verified": True})
        self.assertEqual(result["status"], "prepared_for_independently_authorized_adapter")
        self.assertFalse(result["execution_permit"])

    def test_feedback_source_both_outcomes_and_missing_authority(self):
        f = self.fixture(); r = f.candidate()
        for kind in ("skill_use", "pm_approved", "pm_changes_requested"):
            for cap in ("initial_policy_approved", "provider_scope_verified", "protected_automation_verified", "shared_coordination_verified"):
                with self.subTest(kind=kind, cap=cap):
                    self.assertEqual(inspect_candidate(f.path, {**r, "source_kind": kind,
                                                                "product_verified": True, cap: False})["status"], "local_proposal_only")

    def test_stale_head_and_failed_or_different_validation_refused(self):
        f = self.fixture(); r = f.candidate()
        for overrides in ({"observed_main": "a"*40}, {"tree": "a"*40},
                          {"checks_passed": False}, {"validation_tree": "a"*40},
                          {"repository": "other/repo"}, {"source_kind": "raw_feedback"},
                          {"semantic_deduplicated": False}, {"privacy_reviewed": False},
                          {"evidence_digest": "private-text"}):
            with self.subTest(overrides=overrides), self.assertRaises(Refused):
                inspect_candidate(f.path, {**r, **overrides})

    def test_unrelated_paths_and_non_version_changes_refused(self):
        for path, value in (( "README.md", "Unrelated mutation\n"),
                            (DOMAIN, 'Suite("design", "Design", "Changed", version="1.2.1"),\n'),
                            (SKILL_MD, "---\nversion: \"0.3.1\"\n---\nChanged prior content.\n"),
                            (GENERATED+LESSONS[len(SKILL):], "Different generated lesson\n")):
            f = self.fixture(); r = f.candidate({path: value})
            with self.subTest(path=path), self.assertRaises(Refused):
                inspect_candidate(f.path, r)

    def test_scope_privacy_and_duplicate(self):
        for lesson in (LESSON.upper(), "Keep a visible recovery action when a delayed operation leaves the current task uncertain!",
                       "A project-specific value at person@example.invalid should be shown.",
                       "Persist secret: somevalue in a public review."):
            with self.subTest(lesson=lesson), self.assertRaises(Refused):
                check_lesson(lesson, LESSON, transferable=True, privacy_reviewed=True)
        with self.assertRaises(Refused):
            check_lesson(LESSON, "", transferable=False, privacy_reviewed=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
