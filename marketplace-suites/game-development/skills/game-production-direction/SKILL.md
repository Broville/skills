---
name: game-production-direction
description: "Coordinate a game milestone with human creative direction, one accountable integration lead, dependency-aware role assignments and evidence-backed status. Use for multi-role agent-assisted game development without conflicting writes."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Plan a game milestone across agents or specialties\",\"Coordinate overlapping game assets, scenes, mechanics or independent playtests\",\"Resolve a blocked game-production integration or creative decision\"]"
  inputs: "[{\"name\":\"milestone\",\"description\":\"Human-defined scope, priorities, creative constraints and acceptance\",\"required\":true},{\"name\":\"baseline\",\"description\":\"Exact repository/build, current scene or asset inventory and authorized environments\",\"required\":true}]"
  outputs: "[{\"name\":\"production_plan\",\"description\":\"Role ownership, dependency waves, baseline and evidence map\"},{\"name\":\"decision_log\",\"description\":\"Human decisions, blocked dependencies and exact milestone status\"}]"
  tags: "[\"game-development\",\"production\",\"integration\",\"ownership\",\"planning\"]"
  related-skills: "[\"spec-driven-development\",\"planning-and-task-breakdown\",\"workbench\",\"game-vertical-slice-prototyping\",\"game-playtesting\"]"
  display-name: "Game Production Direction"
---
# Game Production Direction

## Description

Use when a milestone needs several disciplines and agents. The human director owns the intended experience, scope, taste and priority; the integration lead owns one coherent candidate and traceable evidence. Roles are scaled to actual work, not a prescribed team size.

## Steps

1. Pin the approved milestone, exact baseline revision, core loop, target platform/input and measurable acceptance. Record scope exclusions, owner-only creative decisions and rollback/baseline backup. Review existing project rules; do not create new credentials, tools or branches outside authority.
2. Define work by output (concept/environment, construction, design, interactions/combat, characters, narrative, audio, verification where needed). Assign one accountable implementation owner per output, exclusive file/scene/module writes, an integration lead and a separate report-only tester. A small project may combine non-conflicting implementation roles; independent testing remains distinct.
3. Fill the [Production Board](templates/production-board.md): dependency edges, owner, allowed paths, inputs and artifacts, format/scale/state/version handoff contracts, checks, resource limits and exit conditions. Partition genuinely isolated work into waves; serialize overlap, uncertain shared contracts, limited devices or builds. Keep one active repository root or exact approved batch, never unrelated simultaneous integration roots.
4. At each checkpoint read actual artifact/build/check receipts. Integrate only reviewed outputs from the assigned owner; record source revision, artifact hash where useful, dependency satisfaction, compatibility and rollback. Stop overlapping edits, hidden changes or incompatible assumptions before integration. Use a reversible merge with whole-milestone qualification.
5. Bring material taste/priority/scope choices to the human with distinct alternatives, tradeoffs and actual evidence. Record decisions in the same board; do not equate a discussion preference with release approval. Maintain concise Ready/Working/Blocked/Needs Owner observations from actual evidence rather than percentages guessed from time.
6. Hand a pinned candidate to independent playtesting; assign findings to the implementation owner, verify repairs and deliver a coherent playable milestone through the existing approval/release process. If real runtime evidence is missing, label it as such rather than call the game playable.

## Pitfalls

- A role label is not write ownership. Two agents editing the same level or shared state schema are a conflict even on different branches.
- Passing isolated component tests is not a working game; validate the integrated artifact and its dependency versions.
- Do not launch a foreground test while someone is using the device, silently buy media/services, or let a tester fix the candidate being independently judged.
- Do not generate arbitrary tasks/team sizes or infer owner approval from an agent's decision log.

## Verification

- Every writable file/scene/module in the wave has one implementation owner; shared contracts have an integration owner and ordered prerequisites.
- Baseline and artifact revisions, dependencies, evidence and acceptance map resolve to the exact candidate.
- Tester is report-only; blocked decisions state impact, needed action and owner. Verify the real playable loop separately.
- Run `python -B scripts/test_example.py` for the fictional ownership and dependency cases; this is a planning fixture, not an actual game milestone.

## Cross-References

[Production Board](templates/production-board.md); spec-driven-development for acceptance and planning-and-task-breakdown for general task decomposition; game-playtesting for independent gameplay evidence.
