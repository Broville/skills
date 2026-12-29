---
name: "performance-optimization"
description: "Measure and improve application performance across frontend, backend and data layers. Use when slow, resource-heavy or unreliable behavior has a representative baseline; keep changes only when correctness and measured impact support them."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.1.0"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"User reports slow behavior or Core Web Vitals issues\",\"User asks to optimize performance or reduce bundle size\",\"Profiling or monitoring reveals a bottleneck\"]"
  inputs: "[{\"name\":\"performance_scope\",\"description\":\"Representative workload, baseline symptoms and correctness budget\",\"required\":true}]"
  outputs: "[{\"name\":\"benchmark_receipt\",\"description\":\"Repeatable baseline/candidate comparison and selected change\"}]"
  tags: "[\"performance\",\"profiling\",\"web-vitals\",\"optimization\"]"
  related-skills: "[\"verification-before-completion\"]"
  source: "Adapted from addyosmani/agent-skills; focused reference routing reviewed at 702dac3bb2282d8c88c003acb15070e21331cd08 (MIT)"
  source-url: "https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08/skills/performance-optimization"
---


# Performance Optimization

## Description

Measure and improve representative frontend, backend or data-layer performance while preserving correctness and authorized scope.

## Overview

Measure before optimizing. Establish a representative baseline, identify the actual bottleneck, fix one thing, re-measure and guard against regression. Do not add complexity without measured benefit.

## When To Use

- Slow user-visible behavior, load-time or response-time SLA, Core Web Vitals issues.
- Monitoring/profiling reveals a bottleneck; suspect N+1, oversized bundles, slow data or memory growth.
- A suspected regression or resource-heavy feature needs a representative baseline.

## Steps

### 1. Measure And Identify

Record the workload, conditions, primary metric, budget, original source revision and existing correctness checks. Use repeatable synthetic traces for reproduction and real-user data where available for representative user impact. Profile before changing code.

| Metric | Good | Needs Improvement | Poor |
|---|---|---|---|
| LCP | ≤ 2.5s | ≤ 4.0s | > 4.0s |
| INP | ≤ 200ms | ≤ 500ms | > 500ms |
| CLS | ≤ 0.1 | ≤ 0.25 | > 0.25 |

| Symptom | First Measurement |
|---|---|
| First load / slow LCP | Network waterfall, TTFB, bundle/image sizes, blocking CSS/JS |
| Interaction / INP / animation jank | Main-thread trace, long tasks, forced layout, render profile |
| Layout shift / CLS | Layout shift attribution, missing image dimensions, late content/fonts |
| Navigation / slow API | Request waterfalls, per-endpoint timing, query plans and query counts |
| All endpoints slow / memory or CPU | Pool wait, locks, CPU/heap profiles, GC and external dependencies |

For measurement commands, diagnostic decision tree, backend/frontend symptom tables and example budgets, open only [Measurement And Guardrails](references/measurement-and-guardrails.md).

### 2. Fix The Measured Bottleneck

Pick the matching pattern and load only the linked reference section, not every example.

| Bottleneck | Targeted Pattern |
|---|---|
| N+1 queries or unbounded list endpoints | [N+1](references/backend-patterns.md#n1-queries-backend) / [Pagination](references/backend-patterns.md#unbounded-data-fetching) |
| Index or query plan issue | [Query Plans And Index Costs](references/backend-patterns.md#query-plans-and-index-costs) |
| Connection pool exhaustion | [Connection Pool Saturation](references/backend-patterns.md#connection-pool-saturation) |
| Missing or incorrect cache | [Cache Example](references/backend-patterns.md#missing-caching-backend) / [Cache Correctness](references/backend-patterns.md#cache-correctness) |
| Images or layout shift | [Image Optimization](references/frontend-patterns.md#missing-image-optimization-frontend) |
| Unnecessary re-render | [React Re-renders](references/frontend-patterns.md#unnecessary-re-renders-react) |
| Oversized initial bundle | [Code Splitting](references/frontend-patterns.md#large-bundle-size) |

Keep pagination bounded with stable order, validate query plans and write costs before adding indexes, and preserve tenant/viewer/permission boundaries and freshness in caches. Use authorized local tools and safe representative workloads; do not run executable queries or schema changes on a live system without authority. Never skip validation, access checks, required awaits or product behavior for speed.

### 3. Verify, Keep Or Revert

Re-measure with the same command, workload, conditions and fixed budget. Compare repeated samples against run-to-run variation, not just one mean. Change one thing at a time; if changes must ship together, isolate each measurement first.

| Result Against Baseline | Decision |
|---|---|
| Meaningful improvement beyond measured noise; correctness checks pass | Keep; retain before/after evidence |
| Neutral, inside noise, worse, or any correctness check fails | Revert the candidate change; preserve legitimate unrelated work |

Record every attempted experiment, including reverted ones, in a short ledger. Keep the baseline, candidate, commands, conditions, verification and verdict. See [Measurement And Guardrails](references/measurement-and-guardrails.md#log-every-attempt-including-the-reverted-ones). Neutral is not a win; do not retain complexity on sunk cost.

### 4. Guard Regression

Use synthetic budgets/CI checks and field monitoring when the surface supports it. Choose the metric affected by the fix; account for variance rather than introducing flaky checks. If a guard fails, re-baseline before another optimization. See [Performance Budget](references/measurement-and-guardrails.md#performance-budget) for illustrative values and approved local command examples.

## Pitfalls

- Optimizing without representative evidence; relying on your machine or assuming a framework handles everything.
- Caching a cheap or correctness-critical request, or a response with incomplete tenant/viewer/permission keys.
- Raising pool limits without measuring wait or database capacity; adding an index without actual plan/write-cost evidence.
- Removing tests, validation or behavior; keeping neutral work, or measuring several changes as one.
- Repeating failed experiments because no ledger exists; adding monitoring without a useful measurable target.

## Verification

- [ ] Exact baseline/candidate measurements, conditions, repeat sample variation and verification commands recorded.
- [ ] Bottleneck identified; improvement exceeds measured noise and meets applicable Web Vitals/SLA/budget.
- [ ] All existing correctness tests pass; verify no new N+1, unbounded endpoint, bundle growth or loss of behavior.
- [ ] New index justified by before/after plan and write costs; any new cache has complete key and explicit staleness/invalidation policy.
- [ ] Neutral/worse/incorrect attempts reverted and logged; user-facing metric guarded in CI or monitoring where applicable.
- [ ] Reference routes and deterministic decision examples verified offline: run `python scripts/test_reference_integrity.py` from this skill directory. This checks example routing and measurement decision boundaries, not real app performance.

## Cross-References

See [Measurement And Guardrails](references/measurement-and-guardrails.md), [Backend Patterns](references/backend-patterns.md), [Frontend Patterns](references/frontend-patterns.md), the related skills listed in the frontmatter, and [Source Attribution](references/PROVENANCE.md).
