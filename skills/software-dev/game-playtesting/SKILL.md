---
name: game-playtesting
description: "Independently play an exact game candidate, report reproducible player-visible defects with cold-launch, progression, persistence, interaction and completion evidence, and retest without writing implementation changes."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Test a game milestone independently of implementation\",\"Investigate gameplay regressions across scene transitions or saves\",\"Prepare a report-only playtest before owner testing\"]"
  inputs: "[{\"name\":\"candidate\",\"description\":\"Exact build/source and authorized runtime/device\",\"required\":true},{\"name\":\"scenario_matrix\",\"description\":\"Supported input, expected loop, target states and known boundaries\",\"required\":true}]"
  outputs: "[{\"name\":\"playtest_report\",\"description\":\"Reproducible defect records, player impact, evidence and explicit coverage gaps\"},{\"name\":\"retest_result\",\"description\":\"Independent observations against the fixed candidate\"}]"
  tags: "[\"game-development\",\"independent-testing\",\"playtesting\",\"regression\",\"gameplay\"]"
  related-skills: "[\"adversarial-ux-test\",\"verification-before-completion\",\"game-production-direction\",\"game-vertical-slice-prototyping\"]"
  display-name: "Independent Game Playtesting"
---
# Independent Game Playtesting

## Description

Act as an independent report-only tester. Validate actual player-observable behavior from a cold launch through meaningful gameplay, not just build logs. The implementation owner repairs defects; the tester retains independent evidence.

## Steps

1. Pin exact candidate build, source, environment/device, renderer/settings, input profile, initial save/state and seed. Use isolated disposable test accounts/worlds only when authorized; preserve player data and do not take over an occupied foreground. If runtime cannot be reached, report the exact limitation rather than simulate a pass.
2. Create the [Playtest Report](templates/playtest-report.md) matrix: cold launch/free input, first interaction, scene transition, progression/goal, save/reload if applicable, collision/interaction in crowded or boundary cases, completion/replay/exit. Add supported keyboard/controller/touch variants where relevant, actual device and accessibility constraints.
3. Play the real build using the stated supported input, not only scripted state injection. Capture exact actions, expected and actual result, timestamps, screenshot/silent motion or logs where permitted. Explicitly distinguish native, browser, editor/headless and synthetic observations. Repeat non-deterministic failures with exact seed/state and report frequency.
4. For each defect use a stable ID, severity rationale (player-blocking, functional degradation, presentation), player impact, reproduction, build, evidence and expected behavior. Record actual unknowns; do not copy private player data into a report or inflate severity to force priority.
5. Give findings to the assigned implementation owner; never patch the build, alter saves/config to conceal the problem, or accept a fix on behalf of the human. Keep original report evidence and baseline.
6. Retest the repaired exact candidate independently with the same scenario and related regression cases. Report fixed, reproduced, blocked or not run with evidence; do not mark an unrun scenario passed. Handoff real coverage and remaining limitations through existing project review.

## Pitfalls

- A script or demo video can assist reproduction, but is not proof of real cold launch or player interaction.
- Startup failure, missing input and progression blocked by a later scene are high-impact even when the main mechanic passes unit tests.
- A tester fixing their own target invalidates independent retest; use a distinct implementation owner.
- A single successful save-load is not proof of all persistence cases; include state transitions and exact fixtures.

## Verification

- Exact build, environment, initial state, input and evidence accompany every actual result.
- Required scenarios have observed pass/fail or an explicit not-run/blocked reason; tester remains report-only.
- Failure reports include expected/actual, reproduction, severity rationale and player impact; repeat on repaired exact build.
- Run `python -B scripts/test_example.py` for fictional test-report cases and role boundaries; it is not actual gameplay evidence.

## Cross-References

[Playtest Report](templates/playtest-report.md); adversarial-ux-test for focused product UX, verification-before-completion for general evidence standards.
