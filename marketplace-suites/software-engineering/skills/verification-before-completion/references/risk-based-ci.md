# Risk-Based CI

Select the smallest **demonstrably sufficient** qualification plan. Risk class never grants permission to bypass a required check or approval. Keep the project's actual protections and two human gates where applicable: issue-draft approval and PM testing approval. Technical checks remain internal work, not another PM gate.

## 1. Classify Impact

Pin the intended base, candidate head and tree; inspect the complete diff (including renames/deletions), transitive imports/build inputs, lockfiles, generated artifacts, runtime contracts and actual required provider checks. Identify consumers of changed code, not just changed filenames. Establish supported platforms and compare effective provider configuration, protected contexts and project policy. Record the reason and dependencies for every omitted optional check. If any input cannot be reliably resolved, select full qualification.

| Class | Evidence Needed | Verification |
|---|---|---|
| Proven isolated | Explicitly supported safe scope, proven dependency closure, no protected or platform-specific behavior changed; no CI/risk-policy changes | Required checks plus complete affected tests, lint/build/package checks and relevant regression coverage. No unrelated optional platform matrix. |
| Proven bounded product change | All affected runtime contracts and consumers known; platform applicability demonstrable | Required checks plus affected unit/integration/end-to-end workflows, supported native/platform tests for impacted behavior and relevant release checks. |
| Full / unknown | Unknown paths/dependencies, shared/core behavior, auth/authorization, secrets/security, migrations/data integrity, infrastructure/release/CI policy, dependencies/toolchain, cross-platform behavior or unclassified changes | Full applicable qualification across supported environments, security and compatibility checks, migration/restore/rollback proof where relevant. Unknown means full, not a guessed narrow class. |

A filename allowlist must be positively verified, with tests for mixed changes and unknown paths; do not exempt arbitrary docs, test-only, UI, or configuration paths (they may affect application contracts or build inputs). Keep provider-required jobs and contexts exactly satisfied even when optional work can be narrowed. A local green result cannot substitute for a required hosted check.

## 2. Choose and Reuse Proof

Build a check inventory: requirement/source, exact commands and inputs, eligibility and expected evidence for each lane. Reuse only authentic completed success for the exact repository, head/tree, applicable provider/ref/event/context, check/job/attempt, command, runner OS/toolchain, dependency/configuration inputs and artifact digest where applicable. Independently verify provider identity/status and scope; record what outcome that proof actually establishes. A change to relevant input or required context invalidates affected proof. Same tree alone does not establish a new PR or push's required provider result. A pending exact check is not success; wait for it rather than duplicate it.

Run only missing applicable checks through qualified, authorized routes. Prefer an existing eligible runner; avoid native/OS matrices when no requirement or dependency justifies them. Qualify fixture, port, resource and artifact isolation before parallelizing checks. Never broaden runner eligibility, suppress a required context, alter protections, or spend money merely to obtain green. Distinguish executed failure, interrupted/uncertain execution, confirmed no-execution runner outage and pending results; retain failures, diagnose and requalify rather than retrying blindly or swapping runners to hide a failure. Use an alternate only when independently permitted and compatible; report local versus hosted accurately.

## 3. Verify and Measure

Record baseline and candidate check sets, exact source/context, commands, durations, runner minutes (and cost when known), executed/retained outcomes, dependency reasoning, invalidated checks and evidence links. Separate measured improvement from estimates; compare equivalent scope and execution conditions, including cold/cache differences. Do not present skipped, cancelled or merely queued work as measured success. Preserve identity, security, provenance, migration, rollback and owner acceptance evidence. Report gaps and unresolved mandatory checks rather than claiming verified completion; requalify after changes to the approved candidate as required.

## Workbench Integration

Workbench already links the verification-before-completion skill. For Workbench-managed projects, additionally follow its `references/ci-routing.md` and `references/ci-monitoring.md` for actual current owner policy, eligible lanes, exact provider observations, receipt and closure guards. A product's verified classifier and actual provider requirements determine the allowed narrower routes. In Workbench, the approved application CI policy may select portable-only qualification for positively allowlisted import-leaf web changes; shared/security/migration/CI-policy/dependency/unknown changes retain full qualification. Verify the deployed version and actual classifier; never assume this guidance establishes that a product capability is live. It does not change either owner gate or authorize an agent to configure policy.
