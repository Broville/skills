#!/usr/bin/env python3
"""Generate marketplace metadata and contained domain snapshots from canonical skills."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from validate_skills import Validation, parse_frontmatter
from domain_suites import SUITES, SUITE_ROOT, suite_entry, suite_files, member_suites, canonical_for_generated, approved_canonical_paths


CATEGORY_LABELS = {
    "creative": "Creative",
    "data": "Data",
    "data-science": "Data Science",
    "devops": "DevOps",
    "finance": "Finance",
    "health": "Health",
    "mlops": "ML Ops",
    "monitoring": "Monitoring",
    "productivity": "Productivity",
    "research": "Research",
    "software-dev": "Software Development",
}


def generated_files(root: Path) -> dict[Path, str]:
    root = root.resolve()
    approved_canonical_paths(root)
    catalog_path = root / ".agents/plugins/marketplace.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    existing = {entry["name"]: entry for entry in catalog["plugins"]}
    entries = []
    domains = member_suites(root)
    files: dict[Path, str] = {}
    for category, label in CATEGORY_LABELS.items():
        bundle = existing[f"broville-{category}"]
        bundle["category"] = label
        entries.append(bundle)
        if any(suite.legacy_category == category for suite in SUITES):
            legacy_path = root / "skills" / category / ".codex-plugin/plugin.json"
            legacy_manifest = json.loads(legacy_path.read_text(encoding="utf-8"))
            legacy_manifest["keywords"] = list(dict.fromkeys([*legacy_manifest["keywords"], "domain-suite"]))
            files[legacy_path] = json.dumps(legacy_manifest, indent=2, ensure_ascii=False) + "\n"
        for skill in sorted((root / "skills" / category).glob("*/SKILL.md")):
            result = Validation()
            parsed = parse_frontmatter(skill, result)
            if parsed is None:
                raise ValueError(f"invalid frontmatter: {skill}: {result.errors}")
            data, _ = parsed
            name = data["name"]
            plugin_name = f"broville-skill-{name}"
            domain = domains[skill.parent]
            display_name = data["metadata"].get("display-name", name.replace("-", " ").title())
            if name == "stable-diffusion-image-generation":
                display_name = "Stable Diffusion Images"
            subtitle_category = "Software Dev" if category == "software-dev" else label
            manifest = {
                "name": plugin_name,
                "version": data["metadata"]["version"],
                "description": data["description"],
                "author": {"name": "Broville", "url": "https://github.com/Broville"},
                "repository": "https://github.com/Broville/skills",
                "license": data["license"],
                "keywords": list(dict.fromkeys([category, label, domain.slug, domain.label, name, "individual-skill"])),
                "skills": "./",
                "interface": {
                    "displayName": display_name,
                    "shortDescription": f"{subtitle_category} · single skill",
                    "longDescription": (
                        f"{domain.label}: install only {name}. {data['description']} "
                        "Read the skill's prerequisites before use. "
                        "Choose this individual plugin or its domain/category suite to avoid overlapping copies."
                    ),
                    "developerName": "Broville",
                    "category": domain.label,
                    "capabilities": [],
                },
            }
            # Local MCP belongs only to the individual package. Bundles remain skills-only.
            if (skill.parent / "mcp.json").is_file():
                manifest["mcpServers"] = "./mcp.json"
                manifest["interface"]["capabilities"] = ["Read"]
                manifest["interface"]["shortDescription"] = f"{subtitle_category} · local MCP"
            path = skill.parent / ".codex-plugin/plugin.json"
            files[path] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
            if (skill.parent / "mcp.json").is_file():
                portable = {
                    "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                    **{key: manifest[key] for key in (
                        "name", "version", "description", "author", "repository", "license", "keywords"
                    )},
                    "extensions": {"com.openai": {"interface": manifest["interface"]}},
                }
                files[skill.parent / "plugin.json"] = json.dumps(portable, indent=2, ensure_ascii=False) + "\n"
            entries.append({
                "name": plugin_name,
                "source": {"source": "local", "path": f"./skills/{category}/{name}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": domain.label,
            })
    primary = [suite_entry(suite) for suite in SUITES]
    primary_names = {entry["name"] for entry in primary}
    catalog["plugins"] = primary + [entry for entry in entries if entry["name"] not in primary_names]
    files[catalog_path] = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="fail on stale metadata without writing")
    parser.add_argument("--prune-suites", action="store_true", help="remove stale generated suite files only")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    stale = []
    try:
        metadata = generated_files(root)
        packages = suite_files(root, metadata)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Marketplace generation refused: {exc}\n")
    generated = {**{path: value.encode("utf-8") for path, value in metadata.items()}, **packages}
    suite_root = root / SUITE_ROOT
    if suite_root.is_symlink() or any(path.is_symlink() or not (path.is_file() or path.is_dir()) for path in suite_root.rglob("*")):
        parser.exit(1, "Generated suite directory contains symlinks or nonregular files; refusing to touch it.\n")
    extras = {path for path in suite_root.rglob("*") if path.is_file()} - set(packages)
    if extras and (args.check or not args.prune_suites):
        parser.exit(1, "Stale suite assets: review and run build_marketplace.py --prune-suites.\n" + "\n".join(str(path.relative_to(root)) for path in sorted(extras)) + "\n")
    for path in sorted(extras):
        path.unlink()
    member_paths = {member.name: member for member in member_suites(root)}
    for path, expected in generated.items():
        source = canonical_for_generated(root, path, member_paths) if path.is_relative_to(suite_root) else None
        executable = bool(source and source.exists() and source.stat().st_mode & 0o111)
        mode_matches = os.name == "nt" or not source or (path.exists() and bool(path.stat().st_mode & 0o111) == executable)
        if not path.resolve().is_relative_to(root) or any(parent.is_symlink() for parent in (path, *path.parents) if parent != root and parent.is_relative_to(root)):
            parser.exit(1, f"Refusing symlink output: {path.relative_to(root)}\n")
        if path.is_file() and path.read_bytes() == expected and mode_matches:
            continue
        if args.check:
            stale.append(str(path.relative_to(root)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected)
            if source and os.name != "nt":
                path.chmod(0o755 if executable else 0o644)
    if stale:
        parser.exit(1, "Stale marketplace metadata; run python scripts/build_marketplace.py:\n" + "\n".join(stale) + "\n")
    print("Marketplace, individual manifests and generated domain suites are up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
