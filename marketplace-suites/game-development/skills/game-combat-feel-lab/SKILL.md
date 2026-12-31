---
name: game-combat-feel-lab
description: "Compare combat or equivalent core-interaction feel in an isolated repeatable arena with consistent input, timing, collision, feedback and performance evidence for human selection."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Tune game combat feel, responsiveness or hit feedback\",\"Compare interaction timing and movement variants\",\"Investigate blocking, collision or telegraph defects in gameplay\"]"
  inputs: "[{\"name\":\"interaction\",\"description\":\"Approved interaction rules and baseline mechanic\",\"required\":true},{\"name\":\"arena\",\"description\":\"Repeatable scene, input sequence, target equipment/opponents or equivalent interactive objects\",\"required\":true}]"
  outputs: "[{\"name\":\"comparison\",\"description\":\"Comparable A/B interaction recording and measurements\"},{\"name\":\"recommendation\",\"description\":\"Human-reviewable tradeoffs and qualified exact candidate\"}]"
  tags: "[\"game-development\",\"combat\",\"interaction\",\"feel\",\"collision\",\"latency\"]"
  related-skills: "[\"game-vertical-slice-prototyping\",\"game-playtesting\",\"game-art-audio-direction\",\"performance-optimization\"]"
  display-name: "Game Combat Feel Lab"
---
# Game Combat Feel Lab

## Description

Use an isolated repeatable play area to test timing and perceived responsiveness. For non-combat projects, use the same A/B technique for the core interaction without adding combat. Human evaluation decides feel; numeric evidence guards functionality, accessibility and budgets.

## Steps

1. Record exact baseline, relevant movement/collision and interaction rules, intended timing/telegraph/feedback, shared equipment or equivalent objects, opponent/obstacle state, user input and target device. Fix the arena seed, camera, render quality, initial state, resource limits and comparison duration. Preserve baseline rules and an explicit feature-off path.
2. Fill the [Interaction A/B Matrix](templates/interaction-ab.md). Vary one meaningful parameter or coherent feedback bundle per candidate. Keep actual hit/response outcome, cooldown or equivalent rule stable unless an approved requirement changes it. Use authorized background/isolated testing; no occupied foreground or unapproved purchased media.
3. Exercise a repeatable input trace and native gameplay. Measure input-to-visible-response, cue-to-event timing, active duration/recovery, useful visual/audio timing, frame-time tail and movement/interaction results with a consistent sampling method. Record observed evidence and missing hardware metrics; avoid inventing acceptable milliseconds or guessing device performance.
4. Include edge cases appropriate to the mechanics: blocked interaction, simultaneous actors, overlap/collision, boundary geometry, cancel/recovery, missed action, repeated input and busy scene. Test opposing facing/directions where appropriate. Treat a player-visible rule regression as a failure even if the new effect is appealing.
5. Present side-by-side actual gameplay to the human, with measurements and player-observable differences (e.g. readable telegraph, satisfying feedback, control interruption). For non-combat compare the same input and equivalent interaction response. Get feedback before expanding; stop after the authorized iteration cap when inconclusive.
6. Integrate only the selected change with exact asset revisions and unchanged-rule regressions; verify in the real game loop, then hand to independent playtesting.

## Pitfalls

- Bigger effects can obscure cues or reduce frame budget; do not equate stronger sound or particles with better feel.
- Comparing unlike seed, input, camera or release builds invalidates an A/B claim.
- A successful collision script cannot establish actual input feel; native evidence and human judgment are separate.
- Do not introduce combat into a non-combat project or change progression/equipment rules without scope.

## Verification

- Baseline and variants share exact initial arena/input and timing method; all measured metrics include units, limits, repeats and build/device.
- Collision, overlap, blocked action and recovery results meet stated mechanic invariants; human choice and limitations recorded.
- Run `python -B scripts/test_example.py` for synthetic A/B comparability and regression checks; the fixture is not a gameplay simulation or audio benchmark.

## Cross-References

[Interaction A/B Matrix](templates/interaction-ab.md); game-art-audio-direction for asset/audio choices; game-playtesting for independent real gameplay.
