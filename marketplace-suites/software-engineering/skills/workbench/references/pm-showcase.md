# PM Testing Showcase And Seeded Staging

1. Confirm [Agent-Owned Specification And Test Evidence](delivery-practice.md) was recorded for the actual selected worker before new PR designation and focused tests. Complete all required exact candidate proof and terminal success before source-changing PM. Pin the exact approved candidate branch, PR/head and issue scope. If hands-on testing is applicable, build and publish the real candidate to an authorized private temporary Staging separate from Production; follow [Private Sites Deployment](sites-deploy.md) for Workbench hosting, using its own D1 and ACL. Do not use Production data, secrets, grants or provider write credentials. For standalone applications choose the actual supported isolated test environment.
2. For Workbench Sites, configure private `.openai/workbench-site.json` with the exact public candidate `sourceCommit`, authorized owner and `canary: {"mode":"disposable","siteProjectId":"<exact QA Site ID>","initialProjectIds":[]}`. For an existing verified synthetic-only QA Site, use its exact registered project IDs; no real IDs or records. Host manifest must match the QA Site, and Production must omit the entire canary object. Build/package/publish by the private Sites procedure. The first authenticated API read initializes deterministic synthetic projects, status variants, issues, reviews, notes and verified private raster attachments. Check private provenance for exact source, ready seed generation and disabled agent/provider execution; read back sample records/attachments across reload. A new candidate resets only the separate disposable fixture; the same immutable candidate preserves owner testing/feedback. Do not reseed during PM; active grants or mismatched initial registry stop reset. For other apps use their verified synthetic procedure; report any unsupported path rather than pretend to have seeded.
3. Deliver **one required actionable Showcase** for the exact candidate: test URL or accessible evidence, PR/head and covered issue IDs; explain each change, what to test, expected outcome, checks/evidence and limitations. For eligible read-only GitHub work, follow [Evidence-Only PM Review](evidence-only.md): no PR, build or Staging is required, but actual evidence and exact owner PM approval are required. PM Testing starts only when the PM can use these materials; no invented tests or extra routine approval.
4. For source-changing work, apply owner feedback to the same PR; a new head needs renewed acceptance of the revised candidate. After explicit PM acceptance and applicable checks, merge exact approved head and follow [Exact Post-PM Release](post-pm-release.md) to complete normal delivery automatically along the established project release policy. New code-bearing GitHub showcases require an exact established Production or verified source-only `releasePlan` before the final PM gate; do not infer a target. Verify deployed source and health, preserve last-known-good and data, and clean up only authorized disposable preview artifacts and verified merged branches.

Use the supported [Plain-English Owner Reviews](owner-facing-reviews.md) contract for the optional structured summary and exact Technical Details, with per-member understandable outcomes and full combined evidence.

PM reviews and tests the proposed changes before release. QA is always applicable: script/suite first, direct hands-on checks where real interaction or visual quality warrants; optional actual Staging and incremental Staging Guide if present. Source-only or evidence-only work uses actual appropriate QA evidence. See [Nine-Phase Delivery Workflow](nine-phase-workflow.md) for current capability constraints.

## Showcase

```markdown
## PM Testing
- Summary: <plain-language purpose and user-visible benefit>
- Candidate: <PR URL, exact full HEAD, intended base>
- Issues: <all approved IDs and titles>
- Test: <private Staging URL or exact accessible evidence>
- Seed: <verified fixture identities and reset/seed steps, or not applicable with reason>
- Changes / What To Test:
  - <Issue>: <change>; <test steps>; expected: <observable result>
- Checks: <required check name, actual outcome, exact evidence link>
- Evidence: <private sealed attachments, screenshots or verified source/package>
- Limitations: <actual unresolved, skipped or unavailable cases, or none verified>
- Release plan: <required for new code-bearing GitHub: exact tree, established branch/target and rollback or verified source-only path; private Site plan includes distinct previous private source and ACL revision>
- Decision: approve this exact candidate or request specific changes
```

For Workbench submit through its actual `pm.showcase` report or supported owner path using the discovered current schema. That report requires a usable app URL or bound verified evidence, exact candidate and actual checks. Attachments and live URLs alone are not independent proof. Verify the actual accepted review before requesting a decision.

Historical technical configuration and reset contract (retain existing identifiers and paths): [Disposable Workbench Canary](https://github.com/Broville/workbench/blob/main/docs/canary.md).
