# Duplicate Issue Preflight

Apply before drafting **every** GitHub-backed Workbench request (chat, voice, Request Issue, Issue Library, CI remediation or any other actual native route; Capture/Workshop only on independently verified older compatible instances) and immediately before authorizing a single provider create. This is an agent-required safety check, not an extra owner gate. Use the authenticated read path for the exact registered repository identity and preserve current issue, approval and queue authority. A pending owner intake may be retained before this check; it is not permission to draft or create a duplicate.

1. Verify the registered numeric repository ID and canonical URL. Search the actual open issues, including all relevant pages and likely synonyms; read candidate title, body and acceptance scope. Check existing native issue records and relevant linked PR evidence. Examine related closed issues when a regression or prior delivery is involved. A keyword hit or missing title alone is not evidence of a match or absence.
2. Compare requested outcome, scope and acceptance with each candidate. If an existing open issue covers the same outcome, report its actual number/title/link; use the existing native record. If necessary, only use authorized existing-issue adoption of the exact open issue and stopped-worker handoff. Do not edit another contributor's issue, create a replacement, take over their work, or reapprove an already valid draft. Related but distinct acceptance may justify a separate draft; document the distinction. A verified recurrence of a closed issue may require a fresh regression draft citing the earlier evidence, not automatic reopening.
3. If the search is incomplete, unavailable, stale or ambiguous, retain the intake and report the concrete gap. Resolve scope or obtain a reliable source reading before progressing; do not present an absence claim or provider-create permit. A new draft otherwise follows the ordinary exact Issue Draft Approval.
4. Immediately before the one-shot `issue.adapter reserve` and any provider write, repeat the actual repository match and source-read check with fresh current evidence. A newly appearing match stops creation even if the owner approved the earlier draft: report the existing issue, preserve the owner intake/history and reconcile via the supported authorized path. Use any verified deployed duplicate-preflight contract in addition to this agent check; older instances do not automatically enforce semantic matching. Never manufacture an absent search result or supported receipt.
5. Only the permitted exact approved draft may proceed through the existing one-attempt adapter with its opaque request marker. Independently verify the provider receipt. A timeout, lost acknowledgment or uncertain result is lookup-only: search the exact marker and matching scope, reconcile the one receipt, and never POST again. If the lookup remains uncertain, leave verification pending rather than create another issue.

## Exact Scoped Duplicate-Check Report (When Supported)

The matching product contract stores a provisional GitHub intake scope as `duplicate_pending`, not an approvable draft. Read the exact current private scope/target, draft revision, provider identity, exact title/body and only necessary source details. An authorized reporter with the actual `issue.duplicate_check` scope records the following shape; never fabricate completeness or provider evidence:

```text
{type:"issue.duplicate_check", projectId, issueId, reportId, observedAt,
 draftRevision, stage:"draft" | "create",
 record:{repositoryId,sourceUrl,title,body,outcome,reason,
   coverage:{openIssuesComplete,relatedClosedExamined,openPRLinksChecked,
             workbenchQueueChecked,query,issuesExamined},
   candidates:[{externalId,number,title,url,state,relation,bodyDigest,reason},...],
   evidenceUrl}}
```

Use actual UTC observation within 60 seconds, exact registered numeric repository identity and canonical source URL, matching exact current scope, canonical repository issues evidence URL, and actual unique provider issue IDs, positive issue numbers, issue URLs, state `open`/`closed`, title and SHA-256 of exact observed body. Candidate relation is `duplicate`, `related`, `regression`, `unrelated` or `uncertain`; use no more than 20 representative relevant observed candidates and reasoned complete search coverage, not unexamined truncation. Record actual search query, count and the four independent coverage booleans. Actual candidate contract rejects `candidates.length > issuesExamined` and more than 20 candidates; never imply candidates that were not examined. Incomplete evidence cannot clear the check; use an honest `ambiguous` or `unavailable` outcome.

- `stage:"draft"`: genuinely distinct or evidenced closed regression, with complete coverage, clears the provisional scope to ordinary pending draft approval. Exactly one existing open match becomes `duplicate_match` and may link an already tracked issue. More than one plausible/uncertain match means clarification, not a fabricated match; no automatic adoption. If no exact tracking exists, use the authorized owner Import Issue (receipt-only adoption) workflow on instances that expose that label; never create a duplicate. Other outcomes remain pending verification. Revise a provisional scope only through the actual current revision path and repeat its evidence; earlier observation never authorizes changed scope. Preserve normal historical approval and existing receipt-only adoption behavior.
- `stage:"create"`: after actual exact draft approval, repeat the complete actual search with fresh UTC observation no earlier than the actual approval and identical revision/target; only distinct or real regression can clear the one-shot native reserve guard. A late open match, ambiguous/unavailable coverage, wrong scope, or stale receipt stops creation even though the draft was approved. Reconcile existing tracking through the supported path.
- The duplicate-check response carries `duplicatePreflight`, actual status and `createPermit:false`. The matching current implementation separately checks normalized title/body (trim, case and whitespace normalization) of exact approved local scopes under the atomic local reservation; an earlier approved scope, already open provider issue or existing attempt fences the duplicate. This local exact guard complements rather than replaces semantic provider review. Only the original independently authorized exact `issue.adapter reserve` may grant one create permit after the new check. Receipt-only adoption and legacy receipt reconciliation are not new creates. Older deployed product versions may lack this enforced report; the mandatory agent-side preflight still applies without invented native calls. A third-party simultaneous provider write cannot be absolutely prevented; reconcile uncertain actual results read-only, never retry creation.

## Worked Preflight Cases

| Actual Evidence | Correct Next Step |
| --- | --- |
| Open #42 "Persist panel position" covers the same acceptance as "Remember where I left the panel" | Reuse #42; cite and verify its exact record. |
| Open #43 saves panel position, but the request is keyboard focus after closing the panel | Distinct scope; draft the keyboard-focus acceptance and cite #43 only if useful. |
| Closed #41 fixed panel persistence; a verified current build reproduces it | Draft an evidenced regression against current source; cite #41, do not automatically reopen. |
| Lookup unavailable or result pages incomplete | No draft/provider create from evidence of absence; preserve intake and retry supported read. |
| Matching issue discovered after draft approval | Stop before provider create; reconcile the existing issue and preserve the original approval history. |
| The sole provider create timed out | Read exact marker and matching scope; never repeat the POST. |

Run `python -B scripts/test_duplicate_preflight_contract.py` from this skill for synthetic decision and guidance checks. These are examples, not live provider authority or proof of current product enforcement.
