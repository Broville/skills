---
name: game-vertical-slice-prototyping
description: "Turn an approved game concept into a complete playable opening or first meaningful loop using bounded disposable prototypes and actual renderer/input qualification, before polishing."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Compare alternative game interaction or visual approaches\",\"Build a first playable milestone\",\"Validate a risky game rendering, control or core-loop assumption\"]"
  inputs: "[{\"name\":\"concept\",\"description\":\"Theme, look, interaction, core loop, optional narrative and target devices\",\"required\":true},{\"name\":\"baseline\",\"description\":\"Current scene/build or isolated prototype constraints\",\"required\":true}]"
  outputs: "[{\"name\":\"slice\",\"description\":\"Exact playable milestone candidate and scope\"},{\"name\":\"prototype_receipts\",\"description\":\"Comparable prototype evidence, selection, limitations and retirement plan\"}]"
  tags: "[\"game-development\",\"prototyping\",\"vertical-slice\",\"input\",\"gameplay\"]"
  related-skills: "[\"game-production-direction\",\"game-visual-polish\",\"performance-optimization\",\"game-playtesting\",\"spec-driven-development\"]"
  display-name: "Game Vertical Slice"
---
# Game Vertical Slice Prototyping

## Description

Use to reduce game design and implementation uncertainty without prematurely building a full game. A vertical slice connects a real start, supported input, a complete core interaction, meaningful outcome and replay/exit; a mockup or partial mechanic is not a slice.

## Steps

1. Define the human-approved concept in one page: player goal, look/theme, main interaction, feedback, failure/success loop, narrative where relevant, minimum milestone and explicit exclusions. Pin targets for device/input/display, baseline state and representative resource budget.
2. Pick the highest-impact uncertainty and create distinct playable prototypes in disposable isolated copies. Fill the [Slice Experiment Record](templates/slice-experiment.md); cap elapsed effort/attempts and cost, hold exact comparable input/state/camera/output conditions, preserve original assets and no foreground takeover. Do not assume permission for paid or external tools.
3. Measure what matters in the actual renderer/input runtime: resolution/scaling when relevant, layering/depth/occlusion, scene loading, lighting/readability, input responsiveness and representative frame/memory budget. Mark headless, editor, simulated and physical device evidence separately. A synthetic fixture cannot establish native frame timing or art appearance.
4. Compare options with the human using evidence and tradeoffs; choose and record a baseline. Retire disposable prototype code outside the chosen path without deleting user work; carry only reviewed components that satisfy the target contract.
5. Build only the complete opening or first meaningful loop in the selected implementation: clean start, tutorial/first control if needed, ability to act, useful feedback, recoverable fail or completion, progression/transition, persistence when required, replay/exit. Use representative content; postpone optimization and art polish not required for usability.
6. Run the exact build on authorized supported inputs and relevant runtime/device; cold launch, traverse the loop, complete and repeat. Hand to independent playtesting and report unresolved native/device gaps before presenting a playable milestone.

## Pitfalls

- Screenshot or mock animation is not playable, and editor metrics are not device metrics.
- A demo that cannot leave the opening, accept target input or reach a meaningful result is incomplete.
- Endless prototype comparison wastes effort: when the cap is reached, record uncertain findings and stop or seek an owner decision.
- Do not overwrite the baseline or switch engines, tools or target platforms solely because a prototype is attractive.

## Verification

- Prototype variants share goal/state/input and measured conditions; different approaches are genuinely comparable.
- Candidate has observed cold launch, input, actual core loop, meaningful outcome and transition/exit; representative risks and exact device limitations recorded.
- Run `python -B scripts/test_example.py` for bounded experiment and loop-receipt examples; these do not play a real game.

## Cross-References

[Slice Experiment Record](templates/slice-experiment.md); game-production-direction for ownership, game-visual-polish for renderer-specific interventions, game-playtesting for independent loop checks.
