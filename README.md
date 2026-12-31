# Broville Skills

A modular, documented repository of portable [Agent Skills](https://agentskills.io/) with supporting files, plus optional Codex marketplace packaging and scripts for validation and installation. Skills can be installed into project discovery paths for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts; the marketplace path is specifically for Codex-compatible clients.

## Purpose

This repo stores **skill packages** that autonomous agents can discover, install, and execute. Each package has one provider-neutral `SKILL.md` plus any relative scripts, references, templates, or assets it needs. Agent-specific discovery paths are handled at installation time; the skill itself is not forked per provider.

## Repository Structure

```
Broville/skills/
├── README.md              → This file
├── AGENTS.md              → Agent instructions for working in this repo
├── SKILL-SPEC.md          → Skill specification format and conventions
├── scripts/                → Cross-agent validation and installation
├── .agents/plugins/
│   └── marketplace.json    → ChatGPT desktop / Codex marketplace catalog
├── marketplace-suites/      → Generated, self-contained domain plugin snapshots
├── skills/
│   └── category/
│       ├── .codex-plugin/plugin.json → Installable category plugin
│       └── skill-name/
│           ├── SKILL.md    → Skill entrypoint (required)
│           ├── .codex-plugin/plugin.json → Installable individual plugin
│           ├── references/ → Supporting reference docs
│           ├── templates/  → Template files the skill produces
│           ├── scripts/    → Executable scripts the skill runs
│           └── assets/     → Static assets (images, diagrams)
└── .github/
    ├── ISSUE_TEMPLATE/     → Issue templates for this repo
    └── workflows/          → Linux-only package validation
```

## Skill Categories

| Category       | Description                                          |
|---------------|------------------------------------------------------|
| `devops`      | Infrastructure, deployment, operations               |
| `software-dev`| Software development, testing, review                |
| `mlops`       | ML ops, model training, serving                      |
| `data`        | Data engineering, ETL, pipelines                    |
| `data-science`| Notebooks, experiments, and analytical workflows     |
| `finance`     | Financial analysis and modeling                      |
| `health`      | Health and fitness workflows                         |
| `research`   | Research, discovery, literature review               |
| `creative`    | Content generation, design, writing                 |
| `productivity`| Productivity, docs, automation                       |
| `monitoring`  | Observability, alerting, health checks               |

## Agent-Assisted Game Production

Choose these independent Game Development skills for repeatable production in
any genre, platform and supported game runtime. Each includes a reusable
template and original fictional pass/fail examples. The examples are offline
decision and receipt checks, not actual gameplay or hardware qualification.

| Task | Skill |
|---|---|
| Human creative direction, ownership, integration and evidence | [Game Production Direction](skills/software-dev/game-production-direction/SKILL.md) |
| Bounded playable alternatives and first complete milestone | [Game Vertical Slice Prototyping](skills/software-dev/game-vertical-slice-prototyping/SKILL.md) |
| Repeatable interaction timing, feedback and collision A/B | [Game Combat Feel Lab](skills/software-dev/game-combat-feel-lab/SKILL.md) |
| Independent report-only cold-launch and progression testing | [Independent Game Playtesting](skills/software-dev/game-playtesting/SKILL.md) |
| Reactive choices, persistent graph state and replay invariants | [Branching Narrative State](skills/software-dev/branching-narrative-state/SKILL.md) |
| Representative art/audio choices, asset grounding and gameplay feedback | [Game Art And Audio Direction](skills/software-dev/game-art-audio-direction/SKILL.md) |

## 3D game-development toolchain

Choose the smallest relevant skill in the `software-dev` category. These are independent original guidance packages, not a bundled engine, SDK installation, or a requirement to combine the tools. Use a project's native capabilities first when they meet the need.

| Task | Skill |
|---|---|
| Rigid-body physics and collision | [Jolt Physics](skills/software-dev/jolt-physics/SKILL.md) |
| Outdoor heightfield terrain | [Terrain3D](skills/software-dev/terrain3d/SKILL.md) |
| Volumetric terrain, caves and edits | [Godot Voxel Tools](skills/software-dev/godot-voxel/SKILL.md) |
| Voxel games, Lua mods, world generation and private servers | [Luanti](skills/software-dev/luanti/SKILL.md) |
| Custom survival gameplay built on a playable foundation | [VoxeLibre](skills/software-dev/voxelibre/SKILL.md) |
| Java voxel worlds and modular gameplay | [Terasology](skills/software-dev/terasology/SKILL.md) |
| Navigation meshes and NPC crowds | [Recast Navigation](skills/software-dev/recast-navigation/SKILL.md) |
| Headless solid modeling, game props and printable CAD geometry | [Sculta](skills/software-dev/sculta-3d-modeling/SKILL.md) |
| Procedural PBR textures | [Material Maker](skills/software-dev/material-maker/SKILL.md) |
| Original raster sprite sheets, animation frames and atlas validation | [Sprite Asset Production](skills/creative/sprite-asset-production/SKILL.md) |
| Existing-game visual polish, instancing, lighting and finishing effects | [Game Visual Polish](skills/software-dev/game-visual-polish/SKILL.md) |
| Skeletal animation runtime | [ozz-animation](skills/software-dev/ozz-animation/SKILL.md) |
| Mesh/GLTF optimization and LODs | [meshoptimizer](skills/software-dev/meshoptimizer/SKILL.md) |
| Noise graphs and procedural generation | [FastNoise2](skills/software-dev/fastnoise2/SKILL.md) |
| Custom native renderer framework | [The Forge](skills/software-dev/the-forge/SKILL.md) |
| Typed asynchronous application workflows | [Effect-TS](skills/software-dev/effect-ts/SKILL.md) |

Effect-TS is TypeScript application infrastructure, not a particle or visual-effects library. For VFX, use the selected engine's appropriate rendering tools. Each linked skill names its upstream source, supported version, prerequisites, and acceptance tests; no upstream engines, native libraries, SDKs, assets or binaries are included.

## User-Visible Design And Review

- [UX-first Design](skills/software-dev/ux-first-design/SKILL.md) — task hierarchy, accessible interaction and evidence-driven workflow checks.
- [Development Field Guide](skills/software-dev/development-field-guide/SKILL.md) — versioned actual captures, semantic references, viewport profiles and review feedback.
- [Showcase Handoff](skills/software-dev/showcase-handoff/SKILL.md) — exact deliverable links, concise changes and testing steps, verified delivery and independent review/release gates.

## Quality And Discovery

Start with one outcome-oriented domain suite or a precise individual skill; avoid installing overlapping copies. Canonical categories retain historical paths; domain groups and search metadata improve discovery without breaking saved plugin IDs. Review [the catalog-wide skill audit](audit/2026-12-27-skill-quality.md) for per-skill scope, concrete fixes and runtime coverage limits. Skills do not make external tools, credentials, runtimes, network access or permissions available automatically.

## Skill Lifecycle

Follow [SOP.md](./SOP.md) for the current issue, branch, review, and release process. In brief: propose a change, update the package and any catalog metadata, validate it, then open a PR against `main`. The responsible human PM must explicitly approve the exact candidate before merge, with applicable CI and repository protections satisfied. See the [PM approval gate](./SOP.md#pm-approval-gate). Merging publishes the change to this Git repository; users still need to refresh or reinstall their host copy.

## SKILL.md Format

Every skill uses only standard root fields. Broville's version, trigger, input, output, and relationship data live in the standard's string-to-string `metadata` map; structured values are JSON strings.

```yaml
---
name: skill-name
description: What this skill does and when an agent should load it.
license: MIT
compatibility: Open Agent Skills format. Runtime requirements are listed in Prerequisites.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User asks about X","Task involves Y"]'
  inputs: '[{"name":"input_name","description":"What this input provides","required":true}]'
  outputs: '[{"name":"output_name","description":"What this skill produces"}]'
  tags: '["tag1","tag2"]'
  related-skills: '["other-skill"]'
---

# Skill Title

## Description
Detailed explanation of what the skill does and when to use it.

## Prerequisites
- Tool X installed
- Access to Y

## Steps
1. Step one with exact commands
2. Step two with expected output
3. Verification step

## Pitfalls
- Common mistake and how to avoid it

## Verification
How to confirm the skill worked correctly.
```

See [SKILL-SPEC.md](./SKILL-SPEC.md) for the full specification.

## Add as a ChatGPT / Codex Marketplace

**Broville Skills** is one marketplace with domain suites first, followed by
the existing category bundles and individually installable skill plugins.
Choose a domain to install related workflows together, or search for a single
skill and install just that one.

| Domain suite | What's included |
|---|---|
| Security | OWASP, API security, threat modeling, scans, vulnerabilities and incident review |
| Game Development | Production direction, prototyping, playtesting, narrative state, art/audio direction, voxel engines, physics and rendering |
| Software Development | Architecture, APIs, code, debugging, review and testing |
| DevOps | Deployment, CI, infrastructure, Git workflows and monitoring |
| Design & Creative | UX, animation, interface quality, design systems, accessibility |
| Desktop & Mobile | Native app engineering, responsiveness, packaging, releases and testing |
| Writing & Documents | PDF, technical documents, architecture records and diagrams |
| Audio & Media | Speech transcription, video transcripts, media conversion (no DAW runtime) |
| Education & Homeschool | Curriculum, planning, teaching, assessment and records |
| Bible Study | Scripture study, facilitation and data/app workflows |
| Data & Analytics | Databases and computational notebooks |
| AI & Machine Learning | Embeddings, image generation and agent skill quality |
| Research | Public-source research, investigations and evidence |
| Productivity | Idea refinement, discovery and personal workflows |
| Hardware & Monitoring | Printer preparation and monitoring |
| Finance | Financial models and stock research |
| Health | Fitness and nutrition |

New domain plugins use `broville-suite-<domain>`; Finance and Health reuse
their exact-match category bundles. Existing legacy category and individual
IDs remain unchanged (`broville-<category>` and
`broville-skill-<skill-name>`), so refreshing the existing `broville-skills`
marketplace preserves the prior install selectors and source paths.

The Desktop marketplace schema provides a flat list with category labels,
search and ordering, not nested categories. Domain suites appear first by
catalog order; use a category chip when the client exposes it, or search
`domain-suite`, `individual-skill`, or the exact name. Individual listings use
their primary domain as the category label; original category names and
keywords remain searchable. Legacy broader bundles retain original labels.
All entry types stay visible and installable for compatibility.

The original skill and supporting files are canonical under
`skills/<category>/<skill-name>/`. The generated `marketplace-suites/`
packages contain checked copies of complete member directories for contained
plugin roots, with native and portable manifests, license notices and inventories;
do not edit these snapshots. No external dependencies, device integrations or
MCP services are activated by a suite. All primary domains together account
for every canonical skill exactly once, independently of older category bundles
and optional individual installs.

After these files are published to the selected Git ref, open **Plugins → Add
Marketplace** in a supported desktop client and enter
`https://github.com/Broville/skills`. Select **Broville Skills**, then install the
bundles or individual plugins you want. UI labels and availability can vary by client and
workspace. The supported CLI registration flow is:

```bash
codex plugin marketplace add Broville/skills --ref main
codex plugin list --marketplace broville-skills --available --json
```

For a local catalog review without changing the registered Git source, use
per-command overrides (supported by Codex CLI 0.159.2):

```bash
codex -c 'marketplaces.broville-local-review.source_type="local"' \
  -c 'marketplaces.broville-local-review.source="/absolute/path/to/skills-checkout"' \
  plugin list --marketplace broville-skills --available --json
```

Registration adds a source; installing a plugin is a separate action. Restart
the desktop app if the source does not appear, then use the plugin directory to
install a plugin and start a new chat. For example, the CLI can install the
Security suite with
`codex plugin add broville-suite-security@broville-skills`, Game Development with
`codex plugin add broville-suite-game-development@broville-skills`, or one skill with
`codex plugin add broville-skill-owasp-security@broville-skills`. Existing legacy
selectors such as `broville-software-dev@broville-skills` still work.
Use these install commands only when ready to change the host's installed plugins.

### Bundle and individual overlap

Choose a domain suite, legacy category bundle, or individual plugins for the same skills. Installing both
creates separate plugin identities and can create separate installed copies of
the same skill. Do not depend on automatic deduplication: current Codex skill
merging removes duplicate physical paths, which does not guarantee deduplication
across separate plugin caches. You can combine independent domain suites or an individual skill outside those suites. Related skill references remain skill
names; they do not install another plugin automatically.

The nested individual manifests are packaging metadata inside a bundle; they
are not extra catalog installs when the bundle is selected. Actual discovery
and behavior with overlapping enabled installs should be checked in a separate
host smoke test before recommending that configuration.

Workspace administrators use **Admin → Plugins → Add → Import marketplace**
with the repository URL, an empty Path, and the desired branch/tag/commit.
Workspace import has its own access and installation policies.

### Maintenance and limits

- Keep the marketplace and every referenced skill directory in a
  Git checkout; a sparse checkout containing only `.agents/plugins` is incomplete.
- Bump the affected legacy category manifest and domain suite version in
  `scripts/domain_suites.py` when releasing skills or supporting-file changes.
  Continue individual skill versioning per SOP (the individual manifest version
  follows `metadata.version`). Domain membership defaults by canonical category;
  use explicit overrides for a cross-category fit. Future UX-first and Field
  Guide skills belong to Design & Creative; game production, game tools, voxel
  engines and sprite production belong to Game Development. Only existing canonical packages are
  listed. Work in the Git checkout, review and explicitly stage new
  canonical skill files and templates first. The builder rejects untracked
  (including ignored) inputs and sensitive filenames before reading them,
  copies only indexed canonical files plus deterministic generated metadata,
  and never treats staging alone as a secret-safety guarantee. Keep credential,
  environment and private state files outside the skills tree. Run
  `python scripts/build_marketplace.py` to regenerate metadata and suite
  snapshots, then review/stage any new generated individual manifests and run
  `--check` to reject drift. For removed/moved content,
  review and use `--prune-suites` only to remove stale generated copies, not the
  canonical skills. Commit generated artifacts so remote clients need no builder.
- Run `codex plugin marketplace upgrade broville-skills` to refresh a registered
  Git source after publication, then use the client's update/reinstall flow.
  Plugins are loaded from installed copies; changes to the checkout do not prove
  an installed copy was refreshed.
- Suites and legacy bundles expose skills only. Installing them does not provide Python/Node
  dependencies, CLIs, credentials, external services, MCP connections, or OS
  capabilities required by a skill. The Bambu P2S local MCP remains available only through
  its individually installed plugin and explicit setup. Read each skill's Prerequisites.
- Related skills can live in another category. Install those skills or bundles when a
  workflow needs them; `metadata.related-skills` does not install dependencies.
- Avoid installing the same skills through both marketplace plugins and the raw
  skill installer in one host; this can produce duplicate discovery.
- This uses the supported Codex compatibility format to retain existing paths.
  It is intended for repo/local marketplaces, not a ready-made submission to the
  universal public directory. For broader plugin portability or directory
  submission, export the selected skills to a self-contained Agent Plugins package
  with root `plugin.json` and `skills/<name>/SKILL.md`, preserving supporting
  files and applicable license notices, then complete listing/review requirements.

See OpenAI's [plugin packaging and marketplace documentation](https://developers.openai.com/plugins/build/plugins),
[Codex manifest fields](https://developers.openai.com/plugins/deploy/submission#package-identity-and-components),
and [workspace import documentation](https://developers.openai.com/codex/enterprise/plugin-management).

## Install for an Agent

Install one or more complete packages into a project using the host's supported discovery path:

```bash
python scripts/install_skills.py --agent codex --workspace /path/to/project --skill frontend-ui-engineering
python scripts/install_skills.py --agent claude --workspace /path/to/project --skill frontend-ui-engineering
python scripts/install_skills.py --agent gemini --workspace /path/to/project --skill frontend-ui-engineering
python scripts/install_skills.py --agent cursor --workspace /path/to/project --skill frontend-ui-engineering
python scripts/install_skills.py --agent opencode --workspace /path/to/project --skill frontend-ui-engineering
python scripts/install_skills.py --agent copilot --workspace /path/to/project --skill frontend-ui-engineering
```

Omit `--skill` to install the full catalog. Use `--target /path/to/skills` for another compatible host. Existing targets are preserved unless `--force` is explicit. The installer rejects overlapping source/target roots, unsafe symlinks, sensitive artifacts and unrelated directories; force replacement applies only to the same named skill package. Use `--dry-run` to review resolved paths before installation. Review skill behavior and prerequisite permissions before activating a tool; installation is not authority to perform external actions.
The installer copies the complete skill content but omits each skill root's
`.codex-plugin` wrapper. This preserves raw Agent Skills discovery across hosts
without introducing plugin namespaces into those copies.

## Validate

Use Python 3.12 in a fresh virtual environment (activate it for your OS).
The validation dependencies and every transitive dependency are pinned to
reviewed wheel hashes in [`requirements-validation.txt`](requirements-validation.txt).

```bash
python -m pip install --require-hashes --only-binary=:all: -r requirements-validation.txt
python -m pip check
python scripts/validate_skills.py
python scripts/test_install_skills.py
python scripts/validate_marketplace.py
python scripts/build_marketplace.py --check
python scripts/test_marketplace.py
```

The CI workflow creates an isolated environment, installs the same hash-locked
requirements and logs `pip check` and the resolved version list before running
the complete validation suite on one standard public GitHub-hosted Linux runner. They combine the official Agent Skills validator with repository policy. Marketplace validation checks JSON,
identities, versions, contained paths, listing metadata, and complete skill
coverage without installing or executing a plugin. Package checks archive and
extract every catalog choice, verify skill/supporting file bytes, exercise invalid
catalogs and metadata regeneration, and check distinct paths for overlapping
bundle/individual copies. They simulate packaging; they do not certify desktop
runtime loading. Desktop installation and
runtime behavior require a separate relevant host smoke test, not an automatic OS compatibility matrix.

### CI Qualification And Runner Failures

Broville Skills is a library/marketplace of portable skill packages, not a
platform-specific application. **Routine hosted CI is Linux-only**, with
the existing `ubuntu-latest` check name, all installer adapters, generated
package parity, validation and every applicable fixture retained. The tests
exercise discovery paths and packaging; they do not assert native execution
on any untested host. Keep reviewed wheel hashes for supported local
validation environments, including macOS and Windows. An actual project or
native runtime requirement may justify an independently authorized targeted
host smoke test; do not start a Mac/Windows compatibility matrix for normal
skill content or package changes.

The standard Linux job runs every reviewed offline Workbench contract fixture in the canonical source, generated suite, and isolated clean Codex-installed package. The explicit fixture inventory fails on missing or unreviewed additions, package byte drift, or any failed fixture; update the inventory alongside a new reviewed fixture. It retains the Sites bundle test and performs no actual Site, provider, or network execution. Run the exact suite locally with `python -B scripts/test_workbench_contract_runner.py` and `python -B scripts/run_workbench_contract_fixtures.py`.

| Situation | Required behavior |
|---|---|
| PR (including docs-only or a collaborator's change) | Run the complete single Linux job on that actual candidate; no path filters that suppress required checks. |
| Merge or direct push to main | Run the complete single Linux job on actual current main. A qualified PR tree is useful reference evidence, not a replacement for the provider's separate current-main check. Changed source or workflow inputs always need fresh checks. |
| Same exact source, workflow/test inputs and event context already succeeded | Reuse the existing result; do not manually rerun it. Different candidate, PR, event context, or stale/missing evidence cannot be reported green. |
| Failed validation or uncertain interruption | Record actual result, inspect evidence and fix/reconcile. No silent success or blind retry. |
| Runner cancelled before assignment or test execution | Unqualified infrastructure/no-execution result, not a source test failure or pass. Do not repeatedly retry blindly. Select an authorized eligible alternative only if the exact scope calls for one; preserve the hosted outcome and disclose native location/results. |
| Provider-required context not satisfied | Stop at the actual requirement. Never skip, substitute or fabricate the provider check or change protections as a shortcut. |

The Linux job runs at PR and main because the provider reports separate
check contexts; the ordinary token and runner savings come from removing
the unnecessary OS matrix. No status is fabricated from an equal tree,
and no additional Actions permissions or provider API bookkeeping are
introduced to suppress main checks. No paid runners, credentials,
notification settings or historical runs are changed. Earlier runs retain
their actual outcomes. A previously triggered old-workflow run can finish
under its old matrix; this change does not retroactively rewrite it.
Run `python -B scripts/test_ci_policy.py` for the offline workflow contract
and evidence-decision fixtures. The fixtures do not query providers or
create check statuses.

### Refresh Validation Dependencies

Intentionally refresh via a reviewed PR, not during ordinary validation:

1. Review the validator release notes and Python 3.12 compatibility, and inspect
   the PyPI version metadata (`https://pypi.org/pypi/<name>/<version>/json`)
   for all direct and transitive dependencies, including platform markers.
2. Update each changed requirement to its exact version and official SHA-256
   wheel hashes for Python 3.12 for routine Linux CI and retained reviewed local validation platforms. Include universal
   wheels where applicable; retain any necessary platform markers. Do not add
   unreviewed or source-distribution hashes. An absent compatible wheel should
   fail closed rather than fall back to an unpinned build.
3. Install the updated lock in a fresh environment using the command above,
   run the complete validation checklist, and verify that the same locked
   versions (plus any explicit platform-specific requirements) resolve in
   the actual Linux hosted CI job before PM approval. Keep catalog/package output
   unchanged unless a separate approved scope changes it.

For action pin updates, verify the official release, its immutable commit's
`action.yml` runtime and minimum supported runner version, then retain full
commit SHAs in the workflow.

## Adding a New Skill

1. Read [SOP.md](./SOP.md) and [SKILL-SPEC.md](./SKILL-SPEC.md).
2. Create a kebab-case directory under the appropriate `skills/` category.
3. Add `SKILL.md` and any supporting references, templates, scripts, or assets.
4. Review and stage new canonical inputs before regenerating marketplace metadata with `python scripts/build_marketplace.py`; update affected suite/category versions, review and stage generated outputs, then run the check.
5. Run the validation commands above and open a PR against `main`.

## Removing a Skill

1. Open a `[Skill Removal]` issue listing the skill and reason
2. Delete the skill directory
3. Update any `metadata.related-skills` references in other skills
4. Stage intended canonical additions/deletions, regenerate the marketplace, bump affected suite/category versions, review and stage generated outputs, and validate
5. Open a PR and follow the [PM approval gate](./SOP.md#pm-approval-gate) before merge

## Documentation Priority

Documentation is a first-class concern in this repo:

- Every skill must have a complete `SKILL.md`
- Every skill must encode **triggers** in `metadata.triggers` (when an agent should load it)
- Every skill must list **pitfalls** (common mistakes)
- Every skill must include a **verification** section
- Cross-references between related skills must be maintained

## Contributing

See [AGENTS.md](./AGENTS.md) for agent-specific instructions and [SOP.md](./SOP.md) for the full Standard Operating Procedures covering add, edit, remove, pull, deprecate, and discover skills.

For human contributors:

1. Fork the repo
2. Create a feature branch (`feat/skill-name`, `fix/skill-name-desc`, `docs/description`, or `chore/remove-skill-name`)
3. Make your changes
4. Validate using the checklist in [SOP.md § Validation Checklist](./SOP.md#validation-checklist)
5. Open a PR against `main`
6. Ensure applicable CI passes and follow the [PM approval gate](./SOP.md#pm-approval-gate), including mandatory repository protections

## License

Original repository material is MIT — see [LICENSE](./LICENSE). Imported packages retain their own licenses, including Apache-2.0 and CC-BY-SA-4.0. See [THIRD-PARTY-NOTICES.md](./THIRD-PARTY-NOTICES.md); a bundle does not relicense its included skills.

## Security incident audits

Use [security-incident-audit](skills/devops/security-incident-audit/SKILL.md) for a bounded, read-only investigation of suspected account, organization, repository, or automation compromise. It produces accessible green/yellow/red reports with clear next-help prompts and explicit coverage limits. It is provider-neutral, needs no private agent tools, and does not authorize remediation or install itself.

Example request: “Use security-incident-audit to review unexpected activity in my authorized repositories during the period I specify. Ask for missing scope and access decisions first, then complete the read-only audit and explain the results without technical jargon.”


## Homeschool teaching and administration

The productivity category includes 32 document-only homeschool and education packages.
They need no new service, executable, hook or messaging account. Install individual
packages or the productivity bundle; follow each skill’s inputs and verification steps.

| Task | Starting skills |
|---|---|
| Plan a year or unit | [Scope and sequence](skills/productivity/scope-and-sequence-designer/SKILL.md), [backwards design](skills/productivity/backwards-design-unit-planner/SKILL.md), [coverage audit](skills/productivity/coverage-audit/SKILL.md), [curriculum crosswalk](skills/productivity/curriculum-crosswalk/SKILL.md) |
| Prepare and assess lessons | [K–12 preparation](skills/productivity/k12-lesson-prep/SKILL.md), [understanding checks](skills/productivity/k12-check-for-understanding/SKILL.md), [quiz generator](skills/productivity/quiz-generator/SKILL.md), [criterion rubrics](skills/productivity/criterion-referenced-rubric-generator/SKILL.md) |
| Support individual learners | [Differentiation](skills/productivity/differentiation-adapter/SKILL.md), [UDL options](skills/productivity/udl-options-designer/SKILL.md), [work analysis](skills/productivity/gap-analysis-from-student-work/SKILL.md), [feedback](skills/productivity/student-feedback-writer/SKILL.md), [error analysis](skills/productivity/error-analysis-protocol/SKILL.md) |
| Build retention and independence | [Retrieval practice](skills/productivity/retrieval-practice-generator/SKILL.md), [spaced practice](skills/productivity/spaced-practice-scheduler/SKILL.md), [worked examples](skills/productivity/worked-example-fading-designer/SKILL.md), [hints](skills/productivity/progressive-hint-ladder/SKILL.md), [goals](skills/productivity/goal-setting-protocol-designer/SKILL.md) |
| Read, write and evaluate sources | [Comprehension](skills/productivity/reading-comprehension-strategy-selector/SKILL.md), [disciplinary writing](skills/productivity/disciplinary-writing-scaffold/SKILL.md), [source credibility](skills/productivity/source-credibility-evaluation-protocol/SKILL.md) |
| Teach early years and mixed ages | [Three-part lessons](skills/productivity/three-part-lesson-designer/SKILL.md), [mixed-age tasks](skills/productivity/mixed-age-learning-task-designer/SKILL.md), [prepared environment](skills/productivity/prepared-environment-designer/SKILL.md), [work cycles](skills/productivity/uninterrupted-work-cycle-designer/SKILL.md), [outdoor learning](skills/productivity/outdoor-learning-sequence-designer/SKILL.md), [crafts](skills/productivity/arts-crafts/SKILL.md) |
| Keep household learning records | [Lesson logs](skills/productivity/homeschool-lesson-log/SKILL.md), [time ledger](skills/productivity/homeschool-time-log/SKILL.md), [reading log](skills/productivity/homeschool-reading-log/SKILL.md), [weekly review](skills/productivity/homeschool-weekly-review/SKILL.md), [record queries](skills/productivity/homeschool-records-query/SKILL.md) |

The records workflows use the household’s existing private files or document tools.
They preserve hand edits, distinguish plans from completed work, and never infer missing
hours or grades. They do not certify legal compliance or provide jurisdiction-specific
filing, transcript-credit rules, diagnosis, automatic scheduling or financial accounting.
Those tasks require current primary sources and the family’s context. Existing
[pdf](skills/productivity/pdf/SKILL.md), [memento-flashcards](skills/productivity/memento-flashcards/SKILL.md)
and [youtube-transcript](skills/productivity/youtube-transcript/SKILL.md) can support suitable learning workflows.

The [research and security report](research/homeschool-skills-research.html),
[machine-readable intake](research/homeschool-skills-intake.json), and
[scan policy](research/homeschool-skill-scan-policy.yaml) record the searched sources,
selection decisions, pinned revisions, package hashes and exact security limits.
