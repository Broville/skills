# Safe Auto-Batch Decisions

Auto-Batch controls whether the agent may form a compatible group automatically. It is independent from Auto-Implementation (whether eligible work starts automatically) and Auto-Order (whether the agent may reprioritize eligible queue items). Read the actual project setting and supported native contract before acting; when absent, unavailable or off, do not infer Auto-Batch authority. An explicitly owner-planned or selected manual group may still run under the ordinary supported batch contract. Auto-Batch is not a new gate.

## Choose A Group Only When Proven Compatible

1. Read the exact registered repository, actual eligible materialized owner-approved issues, queue revision, provider issue IDs/current bodies, manual plans, priority and existing active root. Apply [Duplicate Issue Preflight](duplicate-issue-preflight.md); same outcomes should not be batched as different issues. Never group across repositories, add drafts or unapproved/unmaterialized items, include another contributor's work, or preempt an active root.
2. Identify an integration anchor in the current next eligible issue and only meaningfully related eligible items: shared product objective, API/UX or migration/release dependency, common qualification or a demonstrable reduction in shared delivery cost. Confirm distinct acceptance criteria, dependency direction, file/module ownership, merge compatibility, permissions, resource availability, failure isolation and reversibility. Same repository, nearby queue position or common keyword is not enough. Permission-sensitive or uncertain unrelated scope remains standalone. Do not delay an independently eligible issue merely to fill a batch.
3. Respect explicit owner priority and manual plans. Auto-Order governs reordering, not scope permission. Auto-Implementation governs actual dispatch, not group formation. Do not change any toggles on the owner's behalf merely to pause your own work. If a current root is executing or awaiting its actual PM/release, do not alter it; future manual plans use the normal supported planning path, not automatic active substitution.
4. Record why the exact proposed members are compatible or why the first issue remains standalone. Group only through the verified scoped native contract for the deployed release with actual setting, current revision and identical eligible approved member identities. If stale source, revision or membership has changed, refresh and reconsider; do not silently replace, append, drop or repeat the request. Preserve owner edit/split for future plans before start and immutable history.
5. Use [Strategic Delivery Batches](batches.md) for the exact selected group and [Prospective Constitution, Specification And Parallel Waves](delivery-practice.md#prospective-constitution-specification-and-parallel-waves) for one integrated plan, independent tasks only where ownership and dependencies prove it safe, shared contract integration, one PR and exact combined PM. Keep separate traceable per-member tests and commits. After actual PM approval use the established guarded release; independent projects remain independent.

## Worked Decision Examples

| Actual Situation | Safe Decision |
| --- | --- |
| UI sort and matching saved sort preference share the same settings contract and target release; two approved items, no active root | If Auto-Batch enabled and eligibility/CAS verified, group both; integrate data contract before UI and run per-issue plus combined checks. |
| Same repo, unrelated privileged credential migration and label correction | Keep standalone; shared repo is not a shared implementation or release. |
| Next two issues have uncertain overlapping edits to a common module | Keep standalone until actual conflict/dependency/resource evidence establishes a safe plan. |
| Auto-Batch disabled, Auto-Order and Auto-Implementation enabled | Start the eligible next standalone issue or existing owner-selected manual group using actual settings; no inferred grouping. |
| Auto-Batch enabled, Auto-Implementation disabled | Group only under actual supported policy; no automatic worker start. |
| Existing selected worker or PM testing checkpoint | Preserve root and its evidence; no automatic new active root or group enlargement. |
| Exact member approval/body/revision changed after proposal | Reject stale proposal; refresh eligible state, reconsider or fall back to standalone. |
| Explicit manual group or priority conflicts with proposed members | Honor actual owner plan and order; do not override or force wait. |

Run `python -B scripts/test_auto_batch_contract.py` for offline agent decision cases. The cases teach conservative policy; they are not evidence that a particular instance exposes an Auto-Batch action.
