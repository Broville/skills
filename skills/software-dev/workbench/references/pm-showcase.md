# PM Testing Showcase And Seeded Canary

1. Pin the exact approved candidate branch, PR/head and issue scope. If hands-on testing is applicable, build and publish the real candidate to an authorized private temporary Canary separate from Production; follow [Private Sites Deployment](sites-deploy.md) for Workbench hosting, using its own D1 and ACL. Do not use Production data, secrets, grants or provider write credentials. For standalone applications choose the actual supported isolated test environment.
2. Reset only the disposable preview state. Use the current application's verified seed/reset procedure to create deterministic synthetic users/projects/issues/reviews and test fixtures that exercise the requested scope. Where that capability is not supported, create the synthetic records through authorized UI/fixture tooling and record any unavailable case; never claim a seeded environment was built unless it was. Verify the seed and actual interactive candidate, including reload and private attachment readback where applicable.
3. Deliver **one required actionable Showcase** for the exact candidate: test URL or accessible evidence, PR/head and covered issue IDs; explain each change, what to test, expected outcome, checks/evidence and limitations. For evidence-only work, state why an interactive Canary is not applicable and link to the exact accessible package/diff/screenshots or other evidence. PM Testing starts only when the owner can use these materials; no invented tests or extra routine approval.
4. Apply owner feedback to the same PR; a new head needs renewed acceptance of the revised candidate. After explicit PM acceptance and applicable checks, merge exact approved head and build/release current main according to that project's release policy. Verify deployed source and health, preserve last-known-good and data, and clean up only authorized disposable preview artifacts and verified merged branches.

## Showcase

```markdown
## PM Testing
- Candidate: <PR URL, exact full HEAD, intended base>
- Issues: <all approved IDs and titles>
- Test: <private Canary URL or exact accessible evidence>
- Seed: <verified fixture identities and reset/seed steps, or not applicable with reason>
- Changes / What To Test:
  - <Issue>: <change>; <test steps>; expected: <observable result>
- Checks: <required check name, actual outcome, exact evidence link>
- Evidence: <private sealed attachments, screenshots or verified source/package>
- Limitations: <actual unresolved, skipped or unavailable cases, or none verified>
- Decision: approve this exact candidate or request specific changes
```

For Workbench submit through its actual `pm.showcase` report or supported owner path using the discovered current schema. That report requires a usable app URL or bound verified evidence, exact candidate and actual checks. Attachments and live URLs alone are not independent proof. Verify the actual accepted review before requesting a decision.
