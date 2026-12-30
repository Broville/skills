# Plain-English Owner Reviews

Use the exact [owner summary reducer](https://github.com/Broville/workbench/blob/f990dfecd9eda3339458282617ff9f3ec2d326e8/core/owner-summary.mjs), [pipeline](https://github.com/Broville/workbench/blob/f990dfecd9eda3339458282617ff9f3ec2d326e8/core/pipeline.mjs) and [PM review](https://github.com/Broville/workbench/blob/f990dfecd9eda3339458282617ff9f3ec2d326e8/core/pm-review.mjs). The owner sees Summary, What To Test, Important Limitations and links as available, with complete Technical Details separately accessible. Summary does not replace the exact implementation scope, evidence or approval.

## Create Readable Content Without Losing Technical Evidence

1. Write a short title in Title Case, plain-English reason, practical visible outcome, and what the actual decision approves. Avoid internal terms unless they help decide. Describe the expected action and success in ordinary language; if an error matters retain its exact string. State the real limitation or blocker; do not hide failed/unknown checks. In a draft, approval authorizes the exact proposal to enter normal provider/queue workflow, not PM release.
2. Use optional `ownerSummary:{summary,whatToTest,limitations}` with current supported issue scope/draft/revision reporting and PM showcase. Input summary is nonempty (max 1600 characters); optional test list up to 20 and limitations up to 10, each entry at most 700 characters. Server binds draftRevision or PM revision+candidate; optional per-batch-member summary also binds member draftRevision. Supply only these three input fields, not fabricated binding fields or authority. Check current actual UI and readback; never modify the recorded summary/body of an approved revision. Materially changed scope or candidate requires normal exact new revision/approval.
3. In a legacy Markdown issue, write explicit headings **Summary**, **What To Test**, **Limitations** with concise authored text; follow with full Goal, Required Behavior, Technical Details, dependencies and testable Acceptance Criteria. The current reducer extracts only explicitly authored headings outside fenced blocks; original body is byte-for-byte retained. An older record or unsupported client with no authored summary displays original overview/technical scope, not an AI-generated invented summary. For legacy PM use concise plain-language opening and complete existing description/changes/whatToTest/checks/limitations/source/release fields; do not invent a legacy parser. Use supported current structured fields when available.
4. Keep full exact provider/repository identity, technical requirements, reproduction steps, architecture/permissions, exact acceptance checks, source/CI/QA and release provenance, rollback, ACL/data constraints and sealed private attachments complete. Open Technical Details from the same actual review. Link exact App/Canary and applicable verified Development Field Guide; no fake links or public leaked artifacts. Two routine gates only, exact approval remains authenticated and attributable. For PM, describe what changed, why it matters, where to test, step and expected result and remaining limitations. A changed candidate invalidates approval as usual. For a combined batch keep one PM and per-member plain summary/steps plus complete individual acceptance/evidence/reversible commits.
5. For Response Required use the actual scoped question and concise prompt/choices describing what is needed and why. Full diagnosis and proof remain linked or attached within authorized project scope. Product question API does not define a separate ownerSummary input for this; use supported prompt and scoped reason, never invent an extra approval. A real required failure or external guard remains visible; don't replace it with "Looks good." Personal notification rules stay private, not shared skill.

## Examples

### Issue Draft

Summary: Opening a project's settings should not make the entire project list expand. Keep the list in place and show a small dialog instead. Approve to authorize this exact change for implementation.

What To Test:
- Open a project on phone and desktop; the settings dialog opens over the same list.
- Close it; your position in the list is preserved.

Technical Details: Preserve selection/focus and original list scroll, dialog keyboard handling, existing authorized controls, responsive widths, no new access, exact regression acceptance and QA proof. Full original scope/body retained, not replaced by summary.

### PM Testing

Summary: The project settings dialog is now separate from the list, so you can review it without losing your place. Open the linked exact Canary and try the two actions above; approve only if both work.

What To Test: Open, navigate, close at the verified desktop and phone viewports, check keyboard focus returns and list scroll is unchanged. Important Limitations: screen-reader behavior is not independently verified; if required, keep check pending. Technical Details: actual PR/head/tree, candidate-specific fixture, full acceptance tests, verified/failed/pending required checks, exact scope and release/rollback/ACL receipts; retain previous approvals and technical history.

### Batch Or Blocker

Two separate issue scopes have distinct steps and desired outcomes; each gets its own summary and exact technical evidence within the combined PM. If a required release check failed, say "The update cannot ship yet because a required test failed. The agent is fixing it; no action needed." If the owner truly must act, ask the exact decision through actual scoped review, not another general approval.
