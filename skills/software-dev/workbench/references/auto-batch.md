# Safe Auto-Batch Decisions

Auto-Batch controls whether the agent may form a compatible group automatically. It is independent from Auto-Implementation (whether eligible work starts automatically) and Auto-Order (whether the agent may reprioritize eligible queue items). The candidate contract uses `queueControl.autoBatch` (default on when the new contract is actually deployed; explicit false means off; a legacy client omitting the new setting preserves its existing effective value). Read the actual project setting and supported native contract before acting; on older instances without the contract, unavailable access, or explicit off, do not infer Auto-Batch authority. An explicitly owner-planned or selected manual group may still run under the ordinary supported batch contract. Auto-Batch is not a new gate.

## Choose A Group Only When Proven Compatible

1. Read the exact registered repository, actual eligible materialized owner-approved issues, queue revision, provider issue IDs/current bodies, manual plans, priority and existing active root. Apply [Duplicate Issue Preflight](duplicate-issue-preflight.md); same outcomes should not be batched as different issues. Never group across repositories, add drafts or unapproved/unmaterialized items, include another contributor's work, or preempt an active root.
2. Identify an integration anchor in the current next eligible issue and only meaningfully related eligible items: shared product objective, API/UX or migration/release dependency, common qualification or a demonstrable reduction in shared delivery cost. Confirm distinct acceptance criteria, dependency direction, file/module ownership, merge compatibility, permissions, resource availability, failure isolation and reversibility. Same repository, nearby queue position or common keyword is not enough. Permission-sensitive or uncertain unrelated scope remains standalone. Do not delay an independently eligible issue merely to fill a batch.
3. Respect explicit PM (Project Manager) priority and manual plans. Auto-Order governs reordering, not scope permission. Auto-Implementation governs actual dispatch, not group formation. Do not change any toggles on the owner's behalf merely to pause your own work. If a current root is executing or awaiting actual PM/release, do not alter it or automatically activate another group. The new contract can record a future queue-only plan with the active root untouched, but conservative agent workflow may defer when active; an explicit owner/manual future plan remains available through the supported planning path. Neither is a second active group.
4. Record why the exact proposed members are compatible or why the first issue remains standalone. Group only through the verified scoped native contract for the deployed release with actual setting, current revision and identical eligible approved member identities. If stale source, revision or membership has changed, refresh and reconsider; do not silently replace, append, drop or repeat the request. Preserve owner edit/split (the PM's existing authority) for future plans before start and immutable history.

### Exact Auto-Batch Report (When Supported)

Use an authorized reporter with scope for the new `issue.auto_batch` type. Read the supported deployed source/version first; a skill install does not grant it. The candidate reducer accepts 2–5 contiguous eligible queued issues in current order; Auto-Order does not itself grant grouping or permit violating a current queue order. Refresh every actual provider member receipt within the contract's 60-second observation window; never fabricate freshness. The current verified product candidate requires `external.receipt.source === "scoped-provider-adapter"`, a real nonempty receipt `evidenceUrl`, valid exact approval timestamp, and receipt observed after approval (or at that actual time). A stale or preapproval receipt, other provenance, missing URL, or missing exact approval does not qualify. Send its exact approved revision and provider issue ID, exact repository commit/tree and matching URLs, known relative file/module paths and exclusive resource names, earlier member dependencies, separate acceptance evidence, why grouped and why every omitted queued candidate is excluded, compatible release path and integrated tests:

```text
{type:"issue.auto_batch",projectId,reportId,observedAt,queueRevision,
 source:{repositoryId,commit,tree,evidenceUrl},
 members:[{issueId,draftRevision,providerIssueId,paths,resources,dependsOn,
           acceptance,evidenceUrl}, ...],
 excluded:[{issueId,reason}, ...], reason, releasePath, integratedTests}
```

This is a field outline, not an executable example or permission. Use actual 40-character commit/tree, the registered commit URL, real issue URLs, UTC observed time, 1–80 known safe repository-relative paths per member, up to 20 unique exclusive resource labels, and 1–12 named integrated tests; every overlapping path (including parent-child paths) or exclusive resource requires an earlier dependency path in an acyclic serialized plan. Unknown/shared conflict without explicit dependency means standalone. Revalidate all identities and revision against actual state. A receipt contains the planned group and `executionPermit:false`; verify exact membership, evidence and unaltered active state. It is not execution or owner authority. New automatic grouping is not the legacy `issue.plan`/`issue.batch` reporter path; when the new contract is enabled those legacy reports are rejected for new automatic plans, while exact historical replay and manual owner grouping stay separate. Do not invoke an older report as a fallback around explicit off or rejected evidence.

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
