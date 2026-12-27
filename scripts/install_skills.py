#!/usr/bin/env python3
"""Install complete Broville skill packages into an agent discovery directory."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import tempfile
import sys
from pathlib import Path
from domain_suites import unsafe_canonical_path

AGENT_PATHS = {
    "codex": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
    "copilot": Path(".agents/skills"),
    "cursor": Path(".cursor/skills"),
    "gemini": Path(".agents/skills"),
    "opencode": Path(".agents/skills"),
    "generic": Path(".agents/skills"),
}


def discover(source_root: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for entrypoint in sorted(source_root.glob("*/*/SKILL.md")):
        name = entrypoint.parent.name
        if (entrypoint.is_symlink() or entrypoint.parent.is_symlink()
                or entrypoint.parent.parent.is_symlink() or not entrypoint.is_file()):
            raise SystemExit(f"Unsafe skill source: {entrypoint}")
        if name in found:
            raise SystemExit(f"Duplicate skill name {name!r}: {found[name]} and {entrypoint.parent}")
        found[name] = entrypoint.parent
    if not found:
        raise SystemExit(f"No skills found under {source_root}")
    return found


def validate_source(source: Path, root: Path) -> None:
    for item in (source, *source.rglob("*")):
        if (item.is_symlink() or not item.resolve().is_relative_to(root)
                or not (item.is_dir() or item.is_file())):
            raise SystemExit(f"Unsafe nonregular/out-of-scope skill artifact: {item}")
        if unsafe_canonical_path(item.relative_to(root)):
            raise SystemExit(f"Refusing sensitive/generated artifact: {item}")


def replaceable(target: Path, name: str) -> bool:
    point = target / "SKILL.md"
    if target.is_symlink() or not target.is_dir() or not point.is_file() or point.is_symlink():
        return False
    with point.open("r", encoding="utf-8") as handle:
        # Identity only; no source instructions are interpreted.
        header = handle.read(65536).split("---", 2)
    if len(header) < 3 or header[0].strip():
        return False
    match = re.search(r"^name:\s*([\"']?)([a-z0-9-]+)\1\s*$", header[1], flags=re.M)
    return bool(match and match.group(2) == name)


def install_one(source: Path, target: Path, force: bool) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=".broville-stage-", dir=target.parent.parent))
    staging = work / target.name
    backup = work / "previous-package"
    retain_backup = False
    try:
        def ignore_plugin_metadata(directory: str, names: list[str]) -> set[str]:
            return {".codex-plugin"} if Path(directory) == source else set()
        shutil.copytree(source, staging, symlinks=True, ignore=ignore_plugin_metadata)
        validate_source(staging, work)
        if target.is_symlink() or (target.exists() and not target.is_dir()):
            raise SystemExit(f"Refusing non-directory/symlink target: {target}")
        if target.exists():
            if not force or not replaceable(target, source.name):
                raise SystemExit(f"Refusing to replace unrelated target: {target}")
            os.rename(target, backup)
            try:
                os.rename(staging, target)
            except BaseException:
                try:
                    os.rename(backup, target)
                except OSError:
                    retain_backup = True
                    print(f"Original package retained for recovery: {backup}", file=sys.stderr)
                raise
        else:
            if target.is_symlink() or target.exists():
                raise SystemExit(f"Target appeared during install: {target}")
            os.rename(staging, target)
    finally:
        if not retain_backup:
            shutil.rmtree(work)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=sorted(AGENT_PATHS), default="generic")
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument(
        "--workspace",
        type=Path,
        help="project root; the agent's standard discovery path is appended",
    )
    destination.add_argument(
        "--target",
        type=Path,
        help="explicit skills directory for any standard-compatible host",
    )
    parser.add_argument(
        "--skill", action="append", default=[], help="skill name; repeat as needed"
    )
    parser.add_argument(
        "--force", action="store_true", help="replace existing skill directories"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="print actions without copying"
    )
    parser.add_argument(
        "--source-root",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "skills",
    )
    args = parser.parse_args()

    if args.source_root.is_symlink():
        raise SystemExit("Skill source root must not be a symlink")
    source_root = args.source_root.resolve()
    available = discover(source_root)
    requested = args.skill or sorted(available)
    unknown = sorted(set(requested) - set(available))
    if unknown:
        raise SystemExit(f"Unknown skill name(s): {', '.join(unknown)}")
    if len(requested) != len(set(requested)):
        raise SystemExit("A skill was selected more than once")

    if args.target:
        if args.target.is_symlink():
            raise SystemExit("Explicit installation target must not be a symlink")
        target_root = args.target.resolve()
    else:
        workspace = args.workspace.resolve()
        target_root = workspace / AGENT_PATHS[args.agent]
        if any(p.is_symlink() for p in (target_root, *target_root.parents) if p != workspace and p.is_relative_to(workspace)):
            raise SystemExit("Agent discovery path contains a symlink")
    if target_root.is_relative_to(source_root) or source_root.is_relative_to(target_root):
        raise SystemExit("Source and target roots must not overlap")
    actions: list[tuple[Path, Path]] = []
    for name in requested:
        source = available[name]
        validate_source(source, source_root)
        target = target_root / name
        if target.is_symlink() or (target.exists() and not target.is_dir()):
            raise SystemExit(f"Refusing non-directory/symlink target: {target}")
        if target.exists() and (not args.force or not replaceable(target, name)):
            raise SystemExit(f"Target exists or is not a replaceable skill package: {target}")
        actions.append((source, target))
    for source, target in actions:
        print(f"{source} -> {target}")
        if not args.dry_run:
            install_one(source, target, args.force)

    mode = "Would install" if args.dry_run else "Installed"
    print(f"{mode} {len(actions)} skill(s) for {args.agent} in {target_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
