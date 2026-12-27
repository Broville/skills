#!/usr/bin/env python3
"""Cross-platform smoke tests for the Broville skill installer."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = REPO_ROOT / "scripts" / "install_skills.py"
EXPECTED_SKILL_NAMES = {
    skill_file.parent.name for skill_file in (REPO_ROOT / "skills").glob("*/*/SKILL.md")
}
EXPECTED_PATHS = {
    "codex": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
    "copilot": Path(".agents/skills"),
    "cursor": Path(".cursor/skills"),
    "gemini": Path(".agents/skills"),
    "opencode": Path(".agents/skills"),
    "generic": Path(".agents/skills"),
}


def run(*arguments: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(
        [sys.executable, str(INSTALLER), *arguments],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != expected:
        raise AssertionError(
            f"installer returned {completed.returncode}, expected {expected}\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
        )
    return completed


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="broville-skills-") as temporary:
        temp_root = Path(temporary)
        for agent, relative_root in EXPECTED_PATHS.items():
            workspace = temp_root / agent
            run("--agent", agent, "--workspace", str(workspace))
            installed = workspace / relative_root
            installed_skill_names = {
                skill_file.parent.name for skill_file in installed.glob("*/SKILL.md")
            }
            assert installed_skill_names == EXPECTED_SKILL_NAMES
            assert (installed / "playwright" / "SKILL.md").is_file()
            assert (installed / "playwright" / "references" / "cli.md").is_file()
            assert (installed / "web-accessibility" / "SKILL.md").is_file()
            assert (installed / "security-incident-audit" / "scripts" / "audit_state.py").is_file()
            assert (installed / "security-incident-audit" / "templates" / "report-template.md").is_file()
            assert not list(installed.glob("*/.codex-plugin"))

        explicit = temp_root / "explicit"
        run("--target", str(explicit), "--skill", "playwright")
        run("--target", str(explicit), "--skill", "playwright", expected=1)
        run("--target", str(explicit), "--skill", "playwright", "--force")
        assert (explicit / "playwright" / "SKILL.md").is_file()

        # A force request is not permission to delete an unrelated directory.
        unrelated = temp_root / "unrelated"
        unrelated.mkdir()
        target = unrelated / "playwright"
        target.mkdir()
        keep = target / "personal.txt"
        keep.write_text("keep", encoding="utf-8")
        run("--target", str(unrelated), "--skill", "playwright", "--force", expected=1)
        assert keep.read_text(encoding="utf-8") == "keep"
        run("--target", str(REPO_ROOT / "skills"), "--skill", "playwright", "--dry-run", expected=1)
        # Source and destination symlinks are refused without dereferencing content.
        source_root = temp_root / "source"
        candidate = source_root / "software-dev" / "safe-test"
        candidate.mkdir(parents=True)
        (candidate / "SKILL.md").write_text("# Test", encoding="utf-8")
        outside = temp_root / "outside.txt"
        outside.write_text("do not copy", encoding="utf-8")
        try:
            (candidate / "linked.txt").symlink_to(outside)
        except OSError:
            pass  # Windows environments may not permit symlink creation.
        else:
            dest = temp_root / "source-test"
            run("--source-root", str(source_root), "--target", str(dest), "--dry-run", expected=1)
            assert not dest.exists()

        dry_run = temp_root / "dry-run"
        run("--target", str(dry_run), "--skill", "playwright", "--dry-run")
        assert not dry_run.exists()

    print("Installer smoke tests passed for all supported discovery adapters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
