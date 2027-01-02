---
name: "verification-before-completion"
description: "Require exact verification evidence before claiming completion; select CI checks by demonstrated change risk without weakening required gates"
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.1.0"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"About to claim work is complete, fixed, or passing\",\"Ready to commit, push, or create a PR\",\"Expressing satisfaction or confidence about a task\"]"
  inputs: "[{\"name\":\"completion_claim\",\"description\":\"Claimed outcome and exact candidate or current state\",\"required\":true}]"
  outputs: "[{\"name\":\"verification_receipt\",\"description\":\"Observed test or runtime evidence and explicit limits\"}]"
  tags: "[\"verification\",\"quality\",\"testing\",\"completion\"]"
  related-skills: "[\"systematic-debugging\",\"code-review-checklist\"]"
---

# Verification Before Completion

## Description

Claiming work is complete without verification wastes time and erodes trust. This skill enforces a strict gate: evidence before assertions, always.

**Core principle:** Evidence before claims, always.

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

A prior result is valid only after independently verifying its exact current identity, inputs, execution and required provider context. Otherwise run the missing verification now. No blanket completion claim from a partial check.

## The Gate Function

Before claiming ANY status or expressing satisfaction:

1. **IDENTIFY**: What command proves this claim?
2. **QUALIFY**: Verify exact reusable proof or execute the complete applicable command; never duplicate an already pending exact check
3. **READ**: Full output, check exit code, count failures
4. **VERIFY**: Does output confirm the claim?
5. **ONLY THEN**: Make the claim

## Common Claims and Required Evidence

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Unverified or stale prior run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Requirements met | Line-by-line checklist | Tests passing but gaps |

## Steps

For CI planning, risk classification, dependency impact, exact proof reuse, runner selection, and measurement, read [Risk-Based CI](references/risk-based-ci.md). Keep every mandatory provider/project check; any unknown impact retains full qualification. This is a verification procedure, not a new human approval gate.

### Before Claiming Tests Pass
```bash
npm test  # Example when the full suite is applicable; verify exit code AND output
```

### Before Claiming Linter Clean
```bash
npm run lint  # Exit code 0 AND zero errors
```

### Before Claiming Build Succeeds
```bash
npm run build  # Exit code 0 AND no errors
```

### Before Claiming Bug Fixed
1. Run the test that reproduces the original bug
2. Verify it passes now
3. Verify no other tests broke using the applicable regression suite; full qualification when impact is unknown or high-risk

### Before Claiming Requirements Met
- Re-read the requirements
- Create a checklist of each requirement
- Verify each one individually with evidence

## Rationalization Prevention

| Excuse | Reality |
|--------|---------|
| "Should work now" | Run the verification |
| "I'm confident" | Confidence ≠ evidence |
| "Just this once" | No exceptions |
| "Linter passed" | Linter ≠ compiler |

## Pitfalls

1. **Trusting stale results** — Requalify affected proof after source or relevant input changes
2. **Partial verification** — Focused tests alone never prove a complete release unless every applicable regression and required check is covered
3. **Confusing "looks correct" with "is correct"** — Running it is verification
4. **Skipping the red-green cycle** — A test that always passes proves nothing

## Verification

Before making a completion claim, record the exact command or observation that tests each claimed outcome, run it or independently verify exact successful proof against the current state, and confirm its output and exit status. If any check is stale, partial, or failing, report that limitation instead of claiming completion.
