#!/usr/bin/env python3
"""Exercise package composition and invalid catalogs using temporary files only."""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

from validate_marketplace import validate
from validate_skills import Validation, parse_frontmatter
from domain_suites import SUITES, SUITE_ROOT, skill_domains, suite_files
from build_marketplace import generated_files


ROOT = Path(__file__).resolve().parents[1]


def skill_inventory(root: Path) -> dict[str, Path]:
    inventory = {}
    for path in root.rglob("SKILL.md"):
        parsed = parse_frontmatter(path, Validation())
        assert parsed is not None
        name = parsed[0]["name"]
        assert name not in inventory
        inventory[name] = path
    return inventory


def fixture_git(root: Path, *args: str) -> None:
    # An isolated index is enough; no commits, network, or user Git settings.
    env = dict(os.environ)
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)


def main() -> int:
    # Do not read or archive any unapproved local files even in package testing.
    with contextlib.redirect_stdout(io.StringIO()):
        validate(ROOT)
    catalog = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
    primary_names = [suite.plugin_name for suite in SUITES]
    assert [entry["name"] for entry in catalog["plugins"][:len(primary_names)]] == primary_names
    first_individual = next(i for i, item in enumerate(catalog["plugins"]) if item["name"].startswith("broville-skill-"))
    originals = {path.relative_to(ROOT): path.read_bytes() for path in ROOT.glob("skills/*/*/SKILL.md")}
    inventories = {}
    with tempfile.TemporaryDirectory(prefix="broville-package-check-") as temporary:
        staging = Path(temporary)
        for entry in catalog["plugins"]:
            source = ROOT / entry["source"]["path"]
            archive = staging / f"{entry['name']}.zip"
            members = {path.relative_to(source).as_posix(): path.read_bytes() for path in source.rglob("*") if path.is_file()}
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as package:
                for name, data in members.items():
                    package.writestr(f"{entry['name']}/{name}", data)
            with zipfile.ZipFile(archive) as package:
                assert package.testzip() is None
                assert all(package.read(f"{entry['name']}/{name}") == data for name, data in members.items())
                package.extractall(staging / "unpacked")
            unpacked = staging / "unpacked" / entry["name"]
            manifest = json.loads((unpacked / ".codex-plugin/plugin.json").read_text())
            assert manifest["name"] == entry["name"]
            if (source / "SKILL.md").is_file():
                parsed = parse_frontmatter(unpacked / "SKILL.md", Validation())
                assert parsed is not None
                assert manifest["license"] == parsed[0]["license"]
            # Static archive inventory includes root SKILL.md; this is not native runtime discovery.
            # Installation can rename a plugin root; skill identity comes from frontmatter.
            inventory = skill_inventory(unpacked)
            source_inventory = skill_inventory(source)
            assert set(inventory) == set(source_inventory)
            assert all(path.read_bytes() == source_inventory[name].read_bytes() for name, path in inventory.items())
            inventories[entry["name"]] = inventory

        # Every canonical source belongs to exactly one primary domain; legacy
        # and individual plugin identities may overlap by explicit user choice.
        grouping = skill_domains(ROOT)
        domain_names = set()
        for suite in SUITES:
            installed = inventories[suite.plugin_name]
            # Primary domain suites must have the explicit contained skill directory.
            # Legacy category/individual selectors stay listed for compatibility, not
            # as evidence that the host discovers their root-layout documents.
            assert not suite.legacy_category, suite.slug
            native = ROOT / SUITE_ROOT / suite.slug / ".codex-plugin/plugin.json"
            manifest = json.loads(native.read_text())
            assert manifest["skills"] == "./skills/" and "mcpServers" not in manifest
            expected = {member.name: member for member in grouping[suite.slug]}
            assert set(installed) == set(expected)
            assert domain_names.isdisjoint(installed)
            domain_names.update(installed)
            for name, member in expected.items():
                for original in member.rglob("*"):
                    if original.is_file():
                        assert (installed[name].parent / original.relative_to(member)).read_bytes() == original.read_bytes()
        assert domain_names == {p.parent.name for p in ROOT.glob("skills/*/*/SKILL.md")}
        assert "owasp-security" in inventories["broville-suite-security"]
        assert "jolt-physics" in inventories["broville-suite-game-development"]
        assert {
            "game-production-direction", "game-vertical-slice-prototyping", "game-combat-feel-lab",
            "game-playtesting", "branching-narrative-state", "game-art-audio-direction",
        } <= set(inventories["broville-suite-game-development"])
        assert "whisper" in inventories["broville-suite-audio-media"]
        assert set(inventories["broville-suite-finance"]) == {"3-statement-model", "dcf-model", "stocks"}
        assert set(inventories["broville-suite-health"]) == {"fitness-nutrition"}
        assert set(inventories["broville-finance"]) == set(inventories["broville-suite-finance"])
        assert set(inventories["broville-health"]) == set(inventories["broville-suite-health"])

        # Nested individual manifests are metadata inside bundles, with no new skill copies.
        for skill in ROOT.glob("skills/*/*/SKILL.md"):
            bundle = inventories[f"broville-{skill.parent.parent.name}"][skill.parent.name]
            individual = inventories[f"broville-skill-{skill.parent.name}"][skill.parent.name]
            assert bundle != individual
            assert bundle.read_bytes() == individual.read_bytes()
            assert (bundle.parent / ".codex-plugin/plugin.json").is_file()
            # Distinct physical package paths demonstrate overlap; this does not assert host deduplication.

        fixture = staging / "fixture"
        shutil.copytree(ROOT / "skills", fixture / "skills")
        shutil.copytree(ROOT / SUITE_ROOT, fixture / SUITE_ROOT)
        for notice in ("LICENSE", "THIRD-PARTY-NOTICES.md"):
            shutil.copy2(ROOT / notice, fixture / notice)
        path = fixture / ".agents/plugins/marketplace.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(catalog, indent=2) + "\n")
        fixture_git(fixture, "init", "-q")
        fixture_git(fixture, "add", "-f", "--", "skills", "LICENSE", "THIRD-PARTY-NOTICES.md", ".agents/plugins/marketplace.json")
        cases = {
            "escaping source": lambda data: data["plugins"][first_individual]["source"].update(path="./../outside"),
            "duplicate individual": lambda data: data["plugins"].append(data["plugins"][first_individual]),
            "missing individual": lambda data: data["plugins"].pop(first_individual),
            "missing bundle": lambda data: data["plugins"].pop(0),
            "wrong category": lambda data: data["plugins"][first_individual].update(category="Finance"),
        }
        for label, mutate in cases.items():
            data = json.loads(json.dumps(catalog))
            mutate(data)
            path.write_text(json.dumps(data))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    validate(fixture)
            except (OSError, ValueError, KeyError, TypeError):
                pass
            else:
                raise AssertionError(f"accepted {label}")

        # Reject stale or extra suite files, and prove exact supporting assets
        # survive export. This test uses no external commands or engines.
        path.write_text(json.dumps(catalog, indent=2) + "\n")
        sample = fixture / SUITE_ROOT / "game-development" / "skills" / "jolt-physics" / "SKILL.md"
        original = sample.read_bytes()
        sample.write_bytes(original + b"\nSTALE COPY\n")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                validate(fixture)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted stale generated skill copy")
        sample.write_bytes(original)
        extra = sample.parent / "stray.txt"
        extra.write_text("not canonical")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                validate(fixture)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted extra suite file")
        extra.unlink()
        # MCP exposure is individual-only, connected and limited to a contained stdio entrypoint.
        path.write_text(json.dumps(catalog, indent=2) + "\n")
        p2s = fixture / "skills/monitoring/bambu-p2s"
        mcp = p2s / "mcp.json"
        original_mcp = mcp.read_text()
        for field, value in (("command", "curl"), ("args", ["../outside.py"]), ("url", "https://example.invalid")):
            config = json.loads(original_mcp)
            next(iter(config["mcpServers"].values()))[field] = value
            mcp.write_text(json.dumps(config))
            packaged_mcp = fixture / SUITE_ROOT / "hardware-monitoring" / "skills" / "bambu-p2s" / "mcp.json"
            packaged_mcp.write_bytes(mcp.read_bytes())
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    validate(fixture)
            except ValueError:
                pass
            else:
                raise AssertionError(f"accepted unsafe MCP {field}")
        mcp.write_text(original_mcp)
        packaged_mcp.write_text(original_mcp)
        portable = p2s / "plugin.json"
        original_portable = portable.read_text()
        data = json.loads(original_portable)
        data["version"] = "9.9.9"
        portable.write_text(json.dumps(data))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                validate(fixture)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted divergent portable identity")
        portable.write_text(original_portable)

        path.write_text(json.dumps(catalog, indent=2) + "\n")
        skill = fixture / catalog["plugins"][first_individual]["source"]["path"] / "SKILL.md"
        parsed = parse_frontmatter(skill, Validation())
        assert parsed is not None
        data, body = parsed
        data["license"] = "Apache-2.0"
        data["metadata"]["display-name"] = "Short Test Title"
        skill.write_text(
            "---\n" + yaml.safe_dump(data, sort_keys=False) + "---\n\n" + body
            + "\nUnicode round-trip: 数学 — café.\n",
            encoding="utf-8",
        )
        stale = fixture / catalog["plugins"][first_individual]["source"]["path"] / ".codex-plugin/plugin.json"
        stale.write_text("{}\n")
        command = [sys.executable, str(ROOT / "scripts/build_marketplace.py"), "--repo-root", str(fixture)]
        assert subprocess.run([*command, "--check"], capture_output=True).returncode == 1
        subprocess.run(command, check=True, capture_output=True)
        subprocess.run([*command, "--check"], check=True, capture_output=True)
        regenerated = json.loads(stale.read_text())
        assert regenerated["license"] == "Apache-2.0"
        assert regenerated["interface"]["displayName"] == "Short Test Title"

        # The builder must reject unknown local files before content is read or
        # written to suite artifacts. Use only synthetic, nonsecret test bytes.
        canonical_member = fixture / "skills/software-dev/jolt-physics"
        packaged_member = fixture / SUITE_ROOT / "game-development/skills/jolt-physics"
        untracked = canonical_member / "private-local-notes.txt"
        untracked.write_text("TEST ONLY: untracked harmless placeholder", encoding="utf-8")
        refused = subprocess.run(command, capture_output=True, text=True)
        assert refused.returncode != 0 and "untracked canonical input" in refused.stderr
        assert not (packaged_member / untracked.name).exists()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                validate(fixture)
        except ValueError as exc:
            assert "untracked canonical input" in str(exc)
        else:
            raise AssertionError("validator accepted untracked source")
        untracked.unlink()
        (fixture / ".git/info/exclude").write_text("*.scratch\n", encoding="utf-8")
        ignored = canonical_member / "ignored-local-data.scratch"
        ignored.write_text("TEST ONLY: ignored harmless placeholder", encoding="utf-8")
        refused = subprocess.run(command, capture_output=True, text=True)
        assert refused.returncode != 0 and "untracked canonical input" in refused.stderr
        assert not (packaged_member / ignored.name).exists()
        ignored.unlink()

        for filename in (".env.production", "credentials.json", "id_ed25519", "device.p12"):
            sensitive = canonical_member / filename
            sensitive.write_text("TEST ONLY: dummy sensitive-shaped filename", encoding="utf-8")
            # Even explicitly staged secret-like filenames must fail closed.
            relative = sensitive.relative_to(fixture).as_posix()
            fixture_git(fixture, "add", "-f", "--", relative)
            refused = subprocess.run(command, capture_output=True, text=True)
            assert refused.returncode != 0 and "sensitive or generated canonical filename" in refused.stderr
            assert not (packaged_member / filename).exists()
            fixture_git(fixture, "rm", "-f", "--", relative)

        # Stage a reviewed new ordinary template and an entire new skill with
        # no preexisting individual wrapper. The generator should admit these,
        # create deterministic metadata and copy their exact bytes.
        template = canonical_member / "templates" / "reviewed-example.json"
        template.parent.mkdir(exist_ok=True)
        template.write_text('{"fixture": true}\n', encoding="utf-8")
        new_skill = fixture / "skills/software-dev/reviewed-fixture"
        (new_skill / "templates").mkdir(parents=True)
        parsed_new = parse_frontmatter(canonical_member / "SKILL.md", Validation())
        assert parsed_new is not None
        new_data, new_body = parsed_new
        new_data["name"] = "reviewed-fixture"
        (new_skill / "SKILL.md").write_text("---\n" + yaml.safe_dump(new_data, sort_keys=False) + "---\n\n" + new_body, encoding="utf-8")
        (new_skill / "templates/example.json").write_text('{"new": true}\n', encoding="utf-8")
        fixture_git(fixture, "add", "--", template.relative_to(fixture).as_posix(), new_skill.relative_to(fixture).as_posix())
        subprocess.run(command, check=True, capture_output=True)
        assert (packaged_member / "templates/reviewed-example.json").read_bytes() == template.read_bytes()
        generated_new = fixture / SUITE_ROOT / "software-engineering/skills/reviewed-fixture"
        assert (generated_new / "SKILL.md").read_bytes() == (new_skill / "SKILL.md").read_bytes()
        assert (generated_new / "templates/example.json").read_bytes() == (new_skill / "templates/example.json").read_bytes()
        new_wrapper = new_skill / ".codex-plugin/plugin.json"
        assert new_wrapper.is_file() and (generated_new / ".codex-plugin/plugin.json").read_bytes() == new_wrapper.read_bytes()
        # The generated wrapper is a new canonical output; review/stage it
        # before rerunning the check just as the documented authoring flow does.
        refused = subprocess.run([*command, "--check"], capture_output=True, text=True)
        assert refused.returncode != 0 and "untracked canonical input" in refused.stderr
        fixture_git(fixture, "add", "--", new_wrapper.relative_to(fixture).as_posix())
        subprocess.run([*command, "--check"], check=True, capture_output=True)
        # Temporary directories can be reached through platform path aliases
        # (e.g. macOS /var vs /private/var). Reproduce the same noncanonical
        # Path comparison on every runner without requiring symlink privileges.
        resolved_fixture = fixture.resolve()
        alias = resolved_fixture / ".." / resolved_fixture.name
        assert alias != resolved_fixture and alias.resolve() == resolved_fixture
        metadata = generated_files(alias)
        packages = suite_files(alias, metadata)
        portable_member = resolved_fixture / SUITE_ROOT / "hardware-monitoring/skills/bambu-p2s/plugin.json"
        assert packages[portable_member] == portable_member.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            validate(alias)

    assert all((ROOT / path).read_bytes() == data for path, data in originals.items())
    print(f"Package checks passed for {len(inventories)} plugins; overlap paths, regeneration, invalid catalogs, and indexed source boundaries checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
