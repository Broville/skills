# Verified Existing Field Guide Adoption

One canonical Development Field Guide per project, encompassing actual current environments and retained historical/preview releases. Use the product's [Guide-link reducer](https://github.com/Broville/workbench/blob/f990dfecd9eda3339458282617ff9f3ec2d326e8/core/guide-link.mjs), [guide-link fixtures](https://github.com/Broville/workbench/blob/f990dfecd9eda3339458282617ff9f3ec2d326e8/tests/guide-link.test.mjs) and existing [Guide inventory and coverage](guide-inventory.md). Do not recreate the project Guide simply to expose it.

## Discover And Link

1. Read the exact enabled registered project/provider identity, source URL, existing native Guide inventory and `guideLink.revision` (zero if absent; separate from inventory revision), known canonical reference and `guideAccess` projection. Independently discover the actual project Guide through authorized current source/deployment/guide records. Verify exact same project's canonical HTTPS Guide URL, actual appropriate owner-private or public access (no broadened ACL), actual release topology and per-release source, including current, historical, candidate and unverified coverage. Unknown, inaccessible, or ambiguously identified is not absent. If a retained native inventory exists, preserve it.
2. Use an authorized exact project scoped `guide.link` report with `type,projectId,reportId,observedAt,expectedRevision,record`. The report is within 60 seconds and optimistic revision must match. Fictional record shape:

   ```json
   {
     "identity":{"provider":"github","externalId":"101"},
     "sourceUrl":"https://github.com/example/atlas",
     "status":"exists",
     "url":"https://guide.example.test",
     "access":"owner_verified",
     "coverage":[
       {"environment":"Production","release":"1.2.0","source":"exact deployed revision","status":"current","evidenceUrl":"https://example.test/production"},
       {"environment":"Canary","release":"1.3.0-rc","source":"exact tested candidate","status":"candidate","evidenceUrl":"https://example.test/canary"}
     ],
     "reason":"Independently verified canonical Guide and observed release correspondence.",
     "evidenceUrl":"https://guide.example.test"
   }
   ```

   Use real observed values, not this fictional example. Access is `owner_verified` or `public_verified` only after actual verification. Coverage requires 1–20 unique environment/release/source tuples, explicit status current/historical/candidate/unverified and exact HTTPS evidence for each; no guessed release/source. Matching pending creation requires exact `requestId`. Current canonical URL cannot silently change; reconcile identity through the supported path, preserve original links. For `absent` or `unavailable`, omit URL/access/coverage/requestId; include exact identity/source, real reason/evidence. An existing known native or external Guide cannot become absent just because stale or inaccessible. Report only what was actually verified.
3. Read back accepted `guideLinkRevision` and `guideLink`, then actual Project Details. Fresh external or retained native Guide shows a single Development Field Guide link. Open it under its real existing audience and verify exact project/release selector and readable current versus historical/candidate/unverified coverage. A linked Guide is not proof of complete inventory or current captures; independently verify coverage under the existing inventory/release rules. Fresh external observation expires after 24 hours; stale known link is disabled until reconciling identity/access, native retained inventory remains a native link with separate coverage. No duplicate canonical Guide or changed release pointer.

## Missing Guide

Verified absence is required: only after independently verifying no existing canonical or native Guide, submit `guide.link` with status absent, exact source/revision, reason and evidence. Project Details enables Create Field Guide. The authenticated owner uses `guide.request:{projectId}`; supported duplicate pending request is idempotent, no direct provider creation or extra routine approval. Verify actual request ID and pending state (Field Guide Requested). Actual agent-managed authorized development follows the existing Guide skill and applicable issue/PM pipeline; request does not authorize external publication or extend credentials. After independently verified completion, send status exists with exact pending requestId and real canonical URL/access/coverage, then verify actual link transition. Unknown/stale/unavailable state leaves control disabled with truthful reason; do not manual configure or duplicate. If external link not supported or existing identity conflict, preserve prior records and report precise reconciliation gap.

## Examples

- Existing owner-private project Guide: match actual URL and project source, separately verify current Production and historical release references; link, open it, preserve ACL. A candidate preview never becomes Current.
- Missing Guide verified absent: owner clicks Create Field Guide once, pending remains visible; repeated request returns same pending record. Agent later binds real Guide with exact request ID; button changes to Development Field Guide.
- Known Guide temporarily unavailable or stale after expiry: preserve known identity and historical coverage; no Create Field Guide action or new Guide. Conflicting canonical URL, scope or changed revision is rejected, read current evidence and reconcile.
