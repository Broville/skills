# Unified Workbench Status Catalog

Use the server-projected `presentationStatus:{key,label,tone,reason?}` from the actual registered project, issue/batch, linked workstream, review and activity records. The shared [status reducer](https://github.com/Broville/workbench/blob/f098548a3bb82f734feb1a59a4b1a6cc451ee7a7/core/status-catalog.mjs) and [fixtures](https://github.com/Broville/workbench/blob/f098548a3bb82f734feb1a59a4b1a6cc451ee7a7/tests/status-catalog.test.mjs) define the product contract. Use exactly these eleven owner-facing labels; raw technical facts are retained separately, not overwritten or used as new user labels.

| Shared Project And Issue/Batch Status | Meaning |
|---|---|
| Queued | Approved work awaits provider reconciliation/selection or actual worker start; changed candidate may need revision. Planned group is not running. |
| Working | Actual retained, current authenticated worker lease. Independent projects can work concurrently; one active issue/batch each. |
| Verifying | Actual automated checks, worker terminal evidence awaiting PM, expired/uncertain worker proof, provider receipt reconciliation, retirement verification, post-merge/source-only qualification or verified delivery awaiting closure. |
| Needs Review | Actual pending owner decision: issue draft approval, exact PM testing approval, or scoped response when truly required. Review type/outcome is separate. |
| Deploying | Normal verified release progression where an actual deployable destination exists; not source-only distribution or proof of delivery. |
| Blocked | Actual CI failure or retained prior failure, failed/canceled worker requiring reconciliation, unavailable required runner, release blocker or missing target; owner-dependent hold without actual decision card. Explain the real cause. |
| On Hold | Intentional stopped/checkpointed work or explicitly restricted promotion; shelved project issues may be held. Do not imply work is actively running. |

Issues/batches additionally use **Closed** only after required verified closure; **Canceled** when ended without successful delivery (retired/superseded). Projects alone use **Idle** when no active or queued work/owner decision remains; **Shelved** intentionally deferred, no dispatch. Never label a project Closed or an issue Idle. Do not infer delivery from a project aggregate or a worker stopped/canceled event. A closed batch member may retain individual closure while the selected group remains active until every member actually closes.

## Operate From Actual Evidence

1. Verify exact project, queue/plan membership, selected issue, actual worker/release, current CI and pending owner records. Use server projection rather than locally inventing status. One active issue/batch per project; unrelated projects can proceed independently. Status counts exclude planned/active companion duplication where the server aggregates groups.
2. Draft review → Queued after approval → Working only on real start → Verifying during qualification → Needs Review at exact PM → normal automated merge, checks and Deploying where applicable → Verifying for source-only or final closure verification → Closed only after verified delivery and provider closure. Project advances to its next eligible issue, or Idle. Ordinary CI/resource waits are not new owner gates; failed required checks show Blocked and route to remediation. Preserve approval, source, exact evidence and rollback.
3. Technical details may show raw `running`, `paused`, `verification_pending`, `awaiting_merge`, `qualified`, provider outcomes, CI/job/worker identifiers, receipts and original history; these are not alternate owner-facing status labels. A stale/raw reported running workstream without actual lease is Verifying, not Working. A stopped worker alone is not Canceled issue. Review history remains review outcome, not lifecycle status. Never manually write presentationStatus or change privileges; use supported scoped source reports and verify readback.
4. A pending exact question/card can make the selected issue Needs Review; a genuine decision not yet recorded is Blocked, not an invented pending review. Intentional owner hold differs from resource unavailability; if current evidence disagrees, preserve raw facts and reconcile, not status massage. Give owner a concise reason and real next action.
