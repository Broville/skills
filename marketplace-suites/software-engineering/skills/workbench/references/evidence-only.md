# Evidence-Only PM Review

Use this path only for an owner-approved read-only GitHub audit with no repository changes. Read the live [Evidence-Only GitHub PM Review contract](https://github.com/Broville/workbench/blob/main/docs/reporting.md#evidence-only-github-pm-review) and discover the actual scoped tools. The feature was implemented in [Workbench PR 41](https://github.com/Broville/workbench/pull/41).

1. Confirm the exact selected project, approved draft revision, provider identity, issue marker/body and source. The title must begin Audit, Analyze, Assess, Investigate, Inspect or Review, and the approved body must contain the exact standalone line `Work Mode: Evidence Only (No Repository Changes)`. The supported legacy generated “Analyze the current state.” draft also qualifies without changing its approved provider issue. Do not use this path for implementation, deployment, a designated PR, or a mixed code/no-code batch. Start real work through its selected worker lifecycle.
2. Record the actual starting commit; perform the read-only scope and collect findings and direct evidence links. Independently read the same repository's ending commit and verify no source changes. In a fresh ordinary `issue.adapter` lookup receipt, include `noCode: {startRevision, sourceRevision, sourceUrl, noSourceChanges: true}`. Both revisions must be the same full 40-character commit SHA. The source URL must be the actual repository's exact commit URL. Omit PR/check fields entirely. If the source changed, requalify rather than attest unchanged work.
3. Record actual worker terminal `success` for the selected workstream with the direct evidence URL, then read back the generation and terminal sequence. Seal authorized private findings/attachments, if needed, under `{projectId, kind:"pm_showcase", sourceId: issueId + ":" + reviewRevision}`.
4. Publish `pm.showcase` using `candidateType:"evidence_only"` and `candidate:"evidence:<sourceRevision>:<generation>:<terminalSequence>:<reviewRevision>"`, `mergeAfterPM:false`, the same terminal evidence URL and review revision, no batch membership, and actual sealed artifact IDs. Include exact source, concise findings, direct links, clear steps to review the findings, actual applicable check evidence (empty list when none), and limitations. No interactive Canary, PR or build is necessary. Read back the accepted review; ask the authenticated responsible owner to approve the exact candidate through Workbench, voice or chat. A changed source, worker terminal or requested changes needs fresh evidence and approval.
5. After exact owner PM acceptance, read the approved closure scope via `pm.evidence_scope` if granted: normal report type/ID/timestamp plus `projectId, issueId, id, revision, candidate`. This is not an execution permit. Independently verify the actual issue, unchanged source, matching review/terminal, and authorization to close. Close the real provider issue only under that authorization; read its actual closed state and submit a fresh normal lookup receipt with the same no-code attestation. Read back the verified closed issue and queue progression. No merge, release or Production authority is implied.

## Example

For a read-only audit of a repository at full commit `0123456789abcdef0123456789abcdef01234567`, the actual terminal generation 2, sequence 7 and review revision 1 produce:

```text
candidateType: evidence_only
candidate: evidence:0123456789abcdef0123456789abcdef01234567:2:7:1
mergeAfterPM: false
```

Include the actual repository commit URL in the attestation, not this synthetic value. A useful PM test is to open the exact finding and evidence links and reproduce the read-only observation against that revision. The owner can accept the findings or request corrections; acceptance is not permission to invent a PR or execute remediation.

## Troubleshooting

- Missing scope, source/terminal drift, or unavailable evidence: keep the issue unclosed, state the specific blocker and obtain renewed exact evidence/approval as needed. Do not create a fake PR, test, worker, review, or receipt.
- A newly required source change is ordinary code-bearing work and follows the normal independent draft and PM review/merge gates.
