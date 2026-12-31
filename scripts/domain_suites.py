"""Domain marketplace packaging; the canonical skill source remains skills/<category>/<name>."""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
import re
import subprocess
from pathlib import Path


@dataclass(frozen=True)
class Suite:
    slug: str
    label: str
    description: str
    version: str = "1.0.0"
    legacy_category: str | None = None

    @property
    def plugin_name(self) -> str:
        return f"broville-{self.legacy_category}" if self.legacy_category else f"broville-suite-{self.slug}"


# Primary listing order is deliberate. Finance and Health reuse exact-match legacy bundles.
SUITES = (
    Suite("security", "Security", "OWASP, API and application security, threat modeling, security scanning, dependency and incident review.", version="1.0.1"),
    Suite("game-development", "Game Development", "Game production direction, prototyping, gameplay testing, narrative state, art/audio direction, voxel engines, physics, world generation, animation and visual polish.", version="1.1.0"),
    Suite("software-engineering", "Software Development", "Architecture, APIs, implementation, testing, debugging, review and delivery.", version="1.1.31"),
    Suite("devops", "DevOps", "Deployment, CI, infrastructure, Git workflows, observability and service operations.", version="1.0.1"),
    Suite("design", "Design & Creative", "UI and design systems, visual design, animation, accessibility and interface quality.", version="1.1.8"),
    Suite("desktop-mobile", "Desktop & Mobile", "Native app engineering, responsiveness, packaging, release and desktop testing.", version="1.0.1"),
    Suite("writing", "Writing & Documents", "Document production, technical communication, diagrams and architecture records.", version="1.0.1"),
    Suite("audio-media", "Audio & Media", "Audio transcription, video transcripts and media conversion. No DAW or music-production runtime included.", version="1.0.1"),
    Suite("education", "Education & Homeschool", "Curriculum, lesson planning, teaching, assessment and homeschool records.", version="1.0.1"),
    Suite("bible-study", "Bible Study", "Scripture study, facilitation, Bible data and Bible-study applications."),
    Suite("data-analytics", "Data & Analytics", "Databases and computational notebooks.", version="1.0.1"),
    Suite("ai-ml", "AI & Machine Learning", "Embedding search, image generation and agent skill quality.", version="1.0.2"),
    Suite("research", "Research", "Evidence-based investigations, public-source research, domain intelligence and retrieval.", version="1.0.1"),
    Suite("productivity", "Productivity", "Idea refinement, discovery conversations and personal workflow integration.", version="1.0.1"),
    Suite("hardware-monitoring", "Hardware & Monitoring", "Printer preparation and monitoring workflows. Local device tools require separate individual plugin setup."),
    Suite("finance", "Finance", "Financial models and stock research.", legacy_category="finance"),
    Suite("health", "Health", "Fitness and nutrition guidance.", legacy_category="health"),
)

DEFAULT_DOMAIN = {
    "creative": "design",
    "data": "data-analytics",
    "data-science": "data-analytics",
    "devops": "devops",
    "finance": "finance",
    "health": "health",
    "mlops": "ai-ml",
    "monitoring": "hardware-monitoring",
    "productivity": "education",
    "research": "research",
    "software-dev": "software-engineering",
}

# Specific cross-category routing; several explicit names anticipate independent
# approved/pending skill contributions without creating phantom catalog entries.
OVERRIDES_BY_DOMAIN = {
    "security": (
        "ci-security-pipeline", "dast-scan", "iac-security-scan", "sast-scan", "sca-scan",
        "secret-scan", "security-incident-audit", "security-risk-assessment",
        "vulnerability-triage", "api-security-best-practices", "desktop-filesystem-safety",
        "owasp-security", "security-best-practices", "security-ownership-map",
        "security-threat-model",
    ),
    "game-development": (
        "fastnoise2", "godot-voxel", "jolt-physics", "material-maker", "meshoptimizer",
        "ozz-animation", "recast-navigation", "sculta-3d-modeling", "terrain3d", "the-forge",
        "game-visual-polish", "luanti", "voxelibre", "terasology", "sprite-asset-production",
        "game-production-direction", "game-vertical-slice-prototyping", "game-combat-feel-lab",
        "game-playtesting", "branching-narrative-state", "game-art-audio-direction",
    ),
    "devops": ("sentry", "gh-fix-ci", "git-advanced-workflows", "yeet"),
    "design": (
        "adversarial-ux-test", "design-system-engineering", "frontend-ui-engineering",
        "image-to-code", "web-accessibility", "web-design-guidelines", "screenshot",
        "ux-first-design", "development-field-guide",
    ),
    "desktop-mobile": (
        "mobile-native", "macos-desktop-distribution", "native-desktop-accessibility",
        "pyinstaller-desktop-release", "pyside6-desktop-engineering", "mobile-responsiveness",
        "windows-desktop-ui-testing", "write-swift",
    ),
    "writing": ("pdf", "documentation-and-adrs", "mermaid-diagrams"),
    "audio-media": ("whisper", "desktop-media-pipeline", "youtube-transcript"),
    "bible-study": (
        "bible-study-app-development", "bible-study-facilitation", "helloao-bible-api",
        "scripture-study-method",
    ),
    "ai-ml": ("agent-skill-quality-audit", "context-engineering"),
    "productivity": ("idea-refine", "interview-me", "strata-api"),
}

SUITE_ROOT = Path("marketplace-suites")
SUITE_BY_SLUG = {suite.slug: suite for suite in SUITES}

ROOT_INPUTS = ("LICENSE", "THIRD-PARTY-NOTICES.md", ".agents/plugins/marketplace.json")


def unsafe_canonical_path(path: Path) -> bool:
    """Reject common local environment, secret-store and generated artifact names."""
    blocked_parts = {
        ".git", ".env", ".envrc", ".netrc", ".npmrc", ".ssh", ".aws", ".gnupg",
        ".secrets", "private-state", "__pycache__", ".DS_Store".casefold(),
        "node_modules", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    }
    blocked_suffixes = {
        ".pyc", ".pyo", ".pem", ".key", ".p12", ".pfx", ".ppk", ".jks", ".keystore", ".kdbx",
    }
    for part in path.parts:
        value = part.casefold()
        if value in blocked_parts or value.startswith(".env."):
            return True
        if Path(value).suffix in blocked_suffixes:
            return True
        # Match likely credential stores, not explanatory skills such as
        # secret-scan or ordinary terms such as tokenizer.json.
        if re.fullmatch(
            r"(?:credentials?|secrets?|tokens?|access[-_]tokens?|refresh[-_]tokens?|"
            r"client[-_]secrets?|service[-_]?account(?:[-_]?key)?|private[-_]?key|api[-_]?keys?|auth[-_]?tokens?)"
            r"(?:[-_.][^/]+)?\.(?:json|ya?ml|toml|ini|cfg|conf|env|txt|csv|sqlite|db|xml)",
            value,
        ) or value in {"credential", "credentials", "secret", "secrets", "token", "tokens", "auth.json"}:
            return True
    return False


def approved_canonical_paths(root: Path) -> set[Path]:
    """Authorize packaging inputs through Git's index, before reading file content.

    Existing tracked paths (including edited worktree bytes) and explicitly staged
    new files are eligible. The index is only a membership gate, not proof that
    staged content is safe. Secret-like filenames are refused even if staged.
    """
    root = root.resolve()
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            check=True, capture_output=True,
        ).stdout
        if Path(os.fsdecode(top.rstrip(b"\r\n"))).resolve() != root:
            raise ValueError("marketplace generation requires the exact Git worktree root")
        records = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--stage", "-z", "--", "skills", *ROOT_INPUTS],
            check=True, capture_output=True,
        ).stdout.split(b"\0")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("marketplace generation requires a readable Git worktree/index; use a Git checkout") from exc

    indexed = set()
    for record in records:
        if not record:
            continue
        info, raw_path = record.split(b"\t", 1)
        mode, _object_id, stage = info.split()
        relative = Path(os.fsdecode(raw_path))
        if mode not in {b"100644", b"100755"} or stage != b"0":
            raise ValueError(f"unsafe or unresolved indexed marketplace input: {relative.as_posix()}")
        if unsafe_canonical_path(relative):
            raise ValueError(f"sensitive or generated canonical filename: {relative.as_posix()}; keep private data outside skills")
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("invalid indexed marketplace input path")
        indexed.add(root / relative)

    skills_root = root / "skills"
    if skills_root.is_symlink() or not skills_root.is_dir():
        raise ValueError("canonical skills root must be a regular directory")
    # Inspect only names and file types, not untracked file contents. Also check
    # ignored files, since directory-copy based legacy installs can include them.
    present = set()
    root_inputs = {root / path for path in ROOT_INPUTS}
    candidates = [*root_inputs, *skills_root.rglob("*")]
    for path in sorted(candidates):
        relative = path.relative_to(root)
        if unsafe_canonical_path(relative):
            raise ValueError(f"sensitive or generated canonical filename: {relative.as_posix()}; keep private data outside skills")
        if path.is_symlink() or not path.resolve().is_relative_to(root) or any(
            parent.is_symlink() for parent in path.parents if parent != root and parent.is_relative_to(root)
        ):
            raise ValueError(f"unsafe or escaping canonical path: {relative.as_posix()}")
        if path.is_dir() and path not in root_inputs:
            continue
        if not path.is_file():
            raise ValueError(f"missing or nonregular canonical input: {relative.as_posix()}")
        if path not in indexed:
            raise ValueError(
                f"untracked canonical input: {relative.as_posix()}; review and explicitly git add it "
                "if it belongs in published packages, or move it outside the canonical source"
            )
        present.add(path)
    missing = indexed - present
    if missing:
        names = ", ".join(path.relative_to(root).as_posix() for path in sorted(missing))
        raise ValueError(f"indexed canonical inputs missing from worktree: {names}; restore or stage deletion")
    if not root_inputs <= present:
        raise ValueError("required tracked repository notices/catalog are missing")
    return {path for path in present if path.is_relative_to(skills_root)}


def skill_domains(root: Path) -> dict[str, list[Path]]:
    root = root.resolve()
    if (root / "skills").is_symlink():
        raise ValueError("canonical skills root must not be a symlink")
    groups: dict[str, list[Path]] = {suite.slug: [] for suite in SUITES}
    overrides = {}
    for domain, names in OVERRIDES_BY_DOMAIN.items():
        for name in names:
            if name in overrides:
                raise ValueError(f"skill mapped to more than one domain: {name}")
            overrides[name] = domain
    seen = set()
    for skill in sorted(root.glob("skills/*/*/SKILL.md")):
        name = skill.parent.name
        if skill.is_symlink() or skill.parent.is_symlink() or skill.parent.parent.is_symlink():
            raise ValueError(f"symlink canonical skill or directory: {skill}")
        if name in seen:
            raise ValueError(f"duplicate canonical skill: {name}")
        seen.add(name)
        category = skill.parent.parent.name
        groups[overrides.get(name, DEFAULT_DOMAIN[category])].append(skill.parent)
    if any(not group for group in groups.values()):
        raise ValueError("every displayed domain suite must contain canonical skills")
    return groups


def member_suites(root: Path) -> dict[Path, Suite]:
    return {member: SUITE_BY_SLUG[slug] for slug, members in skill_domains(root).items() for member in members}


def canonical_for_generated(root: Path, path: Path, members: dict[str, Path]) -> Path | None:
    relative = path.relative_to(root / SUITE_ROOT).parts
    if len(relative) >= 4 and relative[1] == "skills":
        return members[relative[2]].joinpath(*relative[3:])
    return None


def suite_entry(suite: Suite) -> dict:
    path = f"./skills/{suite.legacy_category}" if suite.legacy_category else f"./{SUITE_ROOT}/{suite.slug}"
    return {
        "name": suite.plugin_name,
        "source": {"source": "local", "path": path},
        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "category": suite.label,
    }


def manifest(suite: Suite, count: int, licenses: set[str]) -> dict:
    return {
        "name": suite.plugin_name,
        "version": suite.version,
        "description": suite.description,
        "author": {"name": "Broville", "url": "https://github.com/Broville"},
        "repository": "https://github.com/Broville/skills",
        "license": " AND ".join(sorted({"MIT", *licenses})),
        "keywords": [suite.slug, suite.label, "domain-suite", "category-bundle"],
        "skills": "./skills/",
        "interface": {
            "displayName": suite.label,
            "shortDescription": f"{count} skills · domain suite",
            "longDescription": (
                f"{suite.description} Installs {count} workflows; read their prerequisites. "
                "Independent skill and legacy category plugins remain available; avoid overlapping installs. "
                "No bundled services or automatic dependency installation."
            ),
            "developerName": "Broville",
            "category": suite.label,
            "capabilities": [],
        },
    }


def suite_files(root: Path, metadata: dict[Path, str]) -> dict[Path, bytes]:
    root = root.resolve()
    result: dict[Path, bytes] = {}
    approved = approved_canonical_paths(root)
    groups = skill_domains(root)
    for suite in SUITES:
        members = groups[suite.slug]
        if suite.legacy_category:
            expected = set((root / "skills" / suite.legacy_category).glob("*/SKILL.md"))
            if {member / "SKILL.md" for member in members} != expected:
                raise ValueError(f"legacy bundle no longer exactly matches domain {suite.slug}")
            continue
        destination = root / SUITE_ROOT / suite.slug
        licenses = {json.loads(metadata[member / ".codex-plugin/plugin.json"])["license"] for member in members}
        native = manifest(suite, len(members), licenses)
        for notice in ("LICENSE", "THIRD-PARTY-NOTICES.md"):
            source = root / notice
            if source.is_symlink() or not source.is_file():
                raise ValueError(f"missing or nonregular repository notice: {notice}")
            result[destination / notice] = source.read_bytes()
        inventory = [
            f"# {suite.label} suite",
            "",
            suite.description,
            "",
            "Generated distribution snapshot. Edit only the canonical Broville skill packages and regenerate.",
            "The root MIT license covers original packaging; each included skill retains its own license.",
            "THIRD-PARTY-NOTICES.md is the verbatim repo-wide notice; its relative links refer to the original repository.",
            "No nested service is activated by installing the suite. Install individual service plugins explicitly.",
            "",
            "| Included skill | Canonical source in Broville/skills | License |",
            "|---|---|---|",
        ]
        for member in members:
            license_id = json.loads(metadata[member / ".codex-plugin/plugin.json"])["license"]
            inventory.append(f"| [{member.name}](skills/{member.name}/SKILL.md) | `{member.relative_to(root).as_posix()}` | {license_id} |")
        result[destination / "README.md"] = ("\n".join(inventory) + "\n").encode("utf-8")
        portable = {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            **{key: native[key] for key in ("name", "version", "description", "author", "repository", "license", "keywords")},
            "extensions": {"com.openai": {"interface": native["interface"]}},
        }
        for name, data in ((".codex-plugin/plugin.json", native), ("plugin.json", portable)):
            result[destination / name] = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        for member in members:
            # Preserve all canonical supporting files, including referenced nested
            # manifests, but no skill's MCP is exposed from the suite manifest.
            # Copy only indexed source inputs and deterministic generated
            # manifests, never a filesystem glob of arbitrary file contents.
            generated_member_paths = {p for p in metadata if p.is_relative_to(member)}
            expected_manifest_paths = {member / ".codex-plugin/plugin.json"}
            if member / "mcp.json" in approved:
                expected_manifest_paths.add(member / "plugin.json")
            if generated_member_paths != expected_manifest_paths:
                raise ValueError(f"unexpected generated member metadata: {member.relative_to(root)}")
            for path in sorted(
                {p for p in approved if p.is_relative_to(member)} | generated_member_paths
            ):
                relative = path.relative_to(member)
                if unsafe_canonical_path(relative) or path.is_symlink():
                    raise ValueError(f"unsafe canonical asset: {path.relative_to(root)}")
                if path in metadata:
                    data = metadata[path].encode("utf-8")
                elif path.is_file():
                    data = path.read_bytes()
                else:
                    raise ValueError(f"nonregular canonical asset: {path.relative_to(root)}")
                result[destination / "skills" / member.name / relative] = data
    return result
