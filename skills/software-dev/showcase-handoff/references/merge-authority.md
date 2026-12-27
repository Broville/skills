# Exact Merge Authority

Use when the project explicitly ties its PM testing/acceptance gate to normal PR merge. Other project policies may separate them; do not infer this authority from a general approval to implement, test, review or deliver.

1. Before presenting the gate bind the decision to the repository, designated PR, exact candidate head, intended base branch and verified target baseline or equivalent validated comparison, and expected check/approval scope. Include the precise effect: accepting permits a normal merge of this candidate after required checks/protections; it does not authorize Production promotion, deployment, release, unrelated changes, or bypass. Preserve a digest of the original evidence/decision as recorded. Do not broaden a previous decision retroactively.
2. Accept only the responsible PM's explicit authenticated decision for the actual gate. Verify the exact PR is still open, intended head/base and comparison are current, applicable current checks have succeeded, merge is permitted, and all native review/protection/action-time requirements are satisfied. An earlier check, stale decision ID or unrelated PR is not evidence. A changed head, material baseline/comparison change or scope change requires revalidation and new scoped authority when not covered by the original decision.
3. If unchanged and authorized, submit a normal merge against the exact expected head through the project's supported merge path. For GitHub's REST merge operation, the optional `sha` argument provides the expected-head guard; if the provider or project requires a merge queue, use its prescribed guarded workflow. Do not bypass or loosen protections, fabricate reviews, force-push or bypass required checks. Respect mandatory confirmation even though no redundant conversational approval is needed for the same exact action. If a check, ref or authorization differs, stop the merge and report what changed.
4. Read back the actual merge result, merged commit/target branch and issue or PR state. Record approval and merge as distinct evidence. An accepted gate is not itself proof the merge happened; any post-merge verification, promotion/release or deployment remains under its own scope. If the merge fails or response is uncertain, read current state before retrying and avoid a duplicate action.

## Two-Gate Boundary

Issue Draft Approval precedes actual issue creation; PM Testing Approval starts with the usable verified Showcase. Already authorized private preparation is internal. Treat superseded legacy Canary gates as historical with no ping, no pending PM decision, and no merge authority. Keep their recorded evidence unchanged. A response to a choice or free-text question is not approval; only the exact authenticated Gate 2 acceptance grants the documented merge scope. Consequential Production remains separate, and any mandatory action-time requirement remains in force.

## Acceptance Cases

- Project policy explicitly says PM Testing acceptance authorizes PR A at head H1 into main after CI. PM accepts H1, checks and baseline match, no mandatory native review remains: normally merge H1 without another identical chat question; verify actual merge result. Production remains unchanged.
- Same gate, head H2 replaces H1 or target baseline changes materially: do not reuse H1 authorization; revalidate and secure authority for the new exact review target.
- PM reviewed H1 but the gate only authorizes testing feedback, not merge: no merge. An older gate cannot be reinterpreted as merge approval.
- Native rule requires a second review or merge queue, or action-time confirmation: respect the real required path; PM approval does not waive it.
- Merge succeeds but delivery/release evidence is pending: record it distinctly, without marking Production ready.

Primary provider references: [GitHub REST pull request merge](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request) and [required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks). Recheck provider behavior and repository rules when acting.
