---
name: branching-narrative-state
description: "Model and verify conditional world-state consequences, remembered choices and relationships across scenes, replay and persistence, with stable graph IDs and meaningful outcomes."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Design branching narrative choices or reactive world consequences\",\"Test timed, interrupted or ignored decisions\",\"Validate cross-scene game state, reachability and replay/save invariants\"]"
  inputs: "[{\"name\":\"state_intent\",\"description\":\"Approved choices, persistent variables, consequences and scenario boundaries\",\"required\":true},{\"name\":\"state_graph\",\"description\":\"Current scene/state model or intended stable node and transition IDs\",\"required\":true}]"
  outputs: "[{\"name\":\"state_contract\",\"description\":\"Condition/action graph, persistence and consequence invariants\"},{\"name\":\"coverage\",\"description\":\"Transition, reachability, replay and contradiction results\"}]"
  tags: "[\"game-development\",\"narrative\",\"game-state\",\"graph\",\"persistence\"]"
  related-skills: "[\"game-production-direction\",\"game-playtesting\",\"spec-driven-development\",\"test-driven-development\"]"
  display-name: "Branching Narrative State"
---
# Branching Narrative State

## Description

Use only when remembered choices or conditional state matter. A game may use this for narrative, social relationships, simulation, quest state or other reactive systems. Human owns tone and meaningful consequences; the graph specifies what the code must remember.

## Steps

1. Define the human-approved choice/world-state intent and consequences. Separate stable IDs for scenes, entities, variables and choices from displayed text. Specify variable type/domain/default, persistent versus local state, irreversible flags and explicit save schema/version.
2. Fill [State Graph And Invariants](templates/state-graph.md): each transition has source, stable choice/trigger, condition, deterministic state effects, destination, timing/interrupt behavior, visible consequence and persistence. Model timeout/no response and interrupted input as distinct only when relevant; order simultaneous events or explicitly reject invalid combinations. Include never-allowed combinations and no-choice scenes.
3. Use a small original fixture to enumerate reachable states, legal transitions, terminal outcomes, return paths and dead ends. Detect unreachable content or contradictory conditions, repeated irreversible effects and nominally different choices that lead to indistinguishable outcomes contrary to human intent. Prefer bounded pairwise/property coverage when the full state space is large; record exclusions instead of inventing proof.
4. Implement isolated state transitions with atomic guard/effect application, stable IDs and idempotent replay/save-load. Avoid applying rewards or relationship effects twice. Verify reentry/reload/resume, transition between scenes, timeout/cancel, prior state and conflicting flags. Handle versioned migrations without touching real saves.
5. Play representative branches in the actual game. Confirm visible world reaction matches persistent state and human-approved tone, including the remembered action after a later scene. Human chooses whether outcomes are meaningfully distinct and correct, not the coverage script.
6. Review exact graph/version and regressions with the integration owner. Preserve approved unchanged state and content, regenerate only changed/uncertain dialogue or assets, and report untested combinations or native limits.

## Pitfalls

- Text choices that converge to the same state/visible consequence are not meaningful branching unless intentionally authored.
- Mutable display text is a poor stable ID; save/load must not replay one-time rewards.
- Generating large dialogue trees before the state contract amplifies contradictions and unreachable content.
- Do not promise exhaustive combinations when coverage was sampled, or assume every game needs narrative branching.

## Verification

- Stable unique IDs, legal destinations, bounded typed state, explicit irreversible and persistence rules; reachable endings or intentionally non-terminal loops traced.
- Test timeout, interruption, repeated decisions, loading, scene reentry and contradiction cases; report graph-test scope separately from real gameplay.
- Run `python -B scripts/test_example.py` for an original small graph fixture with reachability, contradictory-state and replay cases.

## Cross-References

[State Graph And Invariants](templates/state-graph.md); game-playtesting for actual branch experience; test-driven-development for general failing-first implementation.
