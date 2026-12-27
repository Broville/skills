---
name: "adversarial-ux-test"
description: "Stress-test a real user workflow under realistic adverse conditions (limited time, distraction, novice use, accessibility and errors) and turn reproducible friction into prioritized review findings. Use for behavioral UX evaluation, not assumptions about demographics."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"Asked to run a UX review or adversarial test on an app\",\"Want to dogfood a product by simulating a hostile user persona\",\"Need to identify UX friction points before a launch or demo\",\"Request to find usability problems in a deployed or staging application\"]"
  inputs: "[{\"name\":\"review_target\",\"description\":\"Authorized interface, user flows and scope\",\"required\":true}]"
  outputs: "[{\"name\":\"review_findings\",\"description\":\"Reproducible UX evidence and scoped actionable issue candidates\"}]"
  tags: "[\"ux\",\"testing\",\"review\",\"usability\",\"friction\",\"dogfooding\"]"
  related-skills: "[\"systematic-debugging\",\"concise-planning\",\"verification-before-completion\"]"
---

# Adversarial UX Test

## Description

Find real friction through challenging but plausible user tasks and error recovery, not stereotypes or invented quotes. Complements UX-first design, accessibility and Field Guide reference evidence. A simulated tester is not a real customer interview.

## Prerequisites

- Exact authorized running build, user task and audience; isolated guest/test accounts where needed.
- Representative input/viewport/accessibility conditions and safe test data. No unauthorized account creation, purchases, messages or production mutations.

## Steps

1. Define one important task, expected outcome and realistic constraints based on known users (time pressure, interruptions, unfamiliar terminology, limited input device, low visibility). Do not infer capability from age, identity or demographics.
2. Run the task on the exact interface without developer-only shortcuts. Record path, steps, success/failure, errors, recovery and actual screen references; exercise relevant keyboard, touch and accessibility states. Use focused screenshots with private data excluded.
3. Repeat plausible failure/retry or alternate paths as appropriate, noting observed state, not simulated performance. Compare steps to the task goal and user expectation rather than arbitrary click thresholds.
4. Classify findings: blocker (cannot complete task or unsafe), high (recurring serious friction), lower (real inconvenience), suggestion (subjective improvement). Include expected vs actual, reproduction, impact, stable ID and proposed smallest fix. Distinguish likely hypothesis from observed issue.
5. Return a concise report and actionable issue drafts. Create or update actual repository tickets only if explicitly authorized and within project workflow; use the Development Field Guide for precise screenshot IDs and capture version.
6. If authorized to remediate, fix objective findings, verify original task and regression evidence, and preserve the release/PM review gate.

## Pitfalls

- Persona caricatures and fabricated customer quotes are not UX evidence.
- More clicks may be justified by safety, complexity or explicit confirmation.
- Do not test intrusive flows on real accounts or submit consequential actions merely to complete a test.
- A screenshot alone cannot establish keyboard or assistive-technology behavior.

## Verification

Every blocker has actual reproduction, exact build/route/reference, expected versus observed, affected user task, and tested failure/recovery. Explicitly report unknown or untested devices. Real issue creation and remediation are separately authorized, and review receipts never masquerade as approved releases.

## Cross-References

`ux-first-design`, `web-accessibility`, `development-field-guide`, `playwright`, `showcase-handoff`.
