# AGENTS.md — skills

This file provides instructions for autonomous agents working on this repository.

## Project Context

- **Org**: Broville
- **Repo**: skills
- **Project**: Hermes

## What This Repo Is

This is a **skill definition repository** — a library of modular, documented skill definitions that agents can discover, pull, and install. It is primarily a specification and documentation layer; bundled scripts and templates can execute when intentionally invoked and must be reviewed before use.

## Pipeline

All work in this repository follows the authoritative process documented in [SOP.md](./SOP.md). The canonical flow is:

1. **Open** an issue using the YAML form templates.
2. **Branch** from `main` (`feat/<skill-name>`, `fix/<skill-name>-<short-desc>`, `docs/<skill-name>-<short-desc>`, or `chore/remove-<skill-name>`).
3. **Write or edit** the relevant `SKILL.md` and supporting files.
4. **Validate** the change against the SOP.md § Validation Checklist before opening a PR.
5. **Open a PR** against `main` with the exact candidate and validation evidence for the responsible human project manager (PM).
6. **Merge** only after the PM explicitly approves that exact candidate, applicable CI passes, and mandatory repository protections are satisfied. Broville’s exact PM approval gate authorizes the normal guarded merge described in the SOP; no second identical approval is required unless a mandatory confirmation or changed candidate requires it. Production/deployment/release is separate. Follow [the PM approval gate](./SOP.md#pm-approval-gate) for audit and changed candidates.

> **GitHub-issues flow:** This repo does not use the `agent:canary` / `agent:awaiting-feedback` labels. Those are part of an external deployment-pipeline workflow and are not tracked here.

## Skill Authoring Rules

Every skill MUST have:

1. **SKILL.md** with open-standard YAML frontmatter and complete string-valued repository metadata (version, triggers, inputs, outputs, tags, related skills)
2. **Trigger conditions** — explicit list of when an agent should load this skill
3. **Pitfalls section** — common mistakes and how to avoid them
4. **Verification steps** — how to confirm the skill produced correct results
5. **Related skills** — cross-references to other skills in this repo

### Naming Conventions

- **Directory names**: kebab-case (e.g., `systematic-debugging/`)
- **Categories**: one of `creative`, `data`, `data-science`, `devops`, `finance`, `health`, `mlops`, `monitoring`, `productivity`, `research`, `software-dev`
- **SKILL.md**: always exactly `SKILL.md` (uppercase)

### File Structure

```
skills/category/skill-name/
├── SKILL.md           # Required — the skill definition
├── references/        # Optional — supporting reference docs
├── templates/         # Optional — template files the skill produces
├── scripts/           # Optional — executable scripts the skill runs
└── assets/            # Optional — static assets (images, diagrams)
```

## Standard Operating Procedures

**All agents must read and follow [SOP.md](./SOP.md) before interacting with this repo.** It defines the authoritative process for:

- **Adding** a new skill (issue → branch → SKILL.md → validate → PR → merge)
- **Editing** an existing skill (issue → version bump → validate → PR → merge)
- **Removing** a skill (issue → check dependents → delete → PR → merge)
- **Pulling** a skill for use (locate → read SKILL.md in full → execute → verify)
- **Deprecating** a skill (add string-valued `metadata.deprecated` + `metadata.replaced-by` → PR → merge)
- **Skill discovery** (by category, by trigger match, by search, by related skills)

**Key rules:**

1. **No direct commits to `main`** — always use a branch and PR
2. **Every skill must have a `SKILL.md`** conforming to [SKILL-SPEC.md](./SKILL-SPEC.md), with triggers, steps, pitfalls, and verification
3. **No secrets or local paths** in any skill file
4. **Validate before merging** — run `python scripts/validate_skills.py` and `python scripts/test_install_skills.py`, then use the checklist in SOP.md § Validation Checklist
5. **Patch after use** — if you discover a gap while pulling a skill, open an issue and PR the fix after the session
6. **One canonical package** — never fork skill content by agent provider; use the installer for discovery-path adapters

## Conventions

- **Branch naming**: `feat/<skill-name>`, `fix/<skill-name>-<short-desc>`, `docs/<skill-name>-<short-desc>`, `chore/remove-<skill-name>`
- **Commit style**: Conventional commits (`feat:`, `fix:`, `docs:`, `chore:`)
- **PRs**: The responsible human PM may approve their own agent's submitted work, even if their GitHub account is the author. No additional human reviewer is required by default, and no GitHub self-review may be fabricated. Record the PM decision for the exact head; obtain fresh approval if the candidate changes.
- **Issues**: Use the YAML form templates; do not create blank issues

## Reports

Keep reports in the authorized project or private delivery channel. Publish externally only when explicitly requested, after audience and data-scope checks.
