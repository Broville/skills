# Canonical Guide Release Lifecycle

A single stable Development Field Guide per project is the reference for the actual user-facing interface. The Guide is read-only evidence, not the app, a deployment or an approval. Follow actual project and audience policy; never expose private screenshots or identifiers to unauthorized viewers.

## A To B Recipe

| Stage | Required evidence and action |
| --- | --- |
| Discover | Resolve exact project identity, repository/release policy, existing canonical Guide and actual current environment inventory. Adopt an existing verified link, do not duplicate it. Use actual Production and Canary (QA) destinations only where present; use exact configured names in receipts. If a required Guide is absent, follow the approved creation path; if unavailable, keep the explicit gap. |
| Open PR | For every applicable PR, associate its exact head and intended environment in the existing Guide/delivery record immediately, even while candidate coverage is pending. For an approved batch, one candidate covers the entire ordered scope. Do not claim it is current or verified yet. |
| Qualify Candidate | Independently inventory actual routes, panels, meaningful states, profiles, menus and controls, game assets/effects only where applicable, before captures. Capture actual seeded synthetic or approved safe views, measured targets, stable IDs and full provenance. Compare complete inventory to last verified baseline, retain reviewed additions/removals, and verify exact source/build, accessibility and all required views. Limited preview cannot replace full Current. Before presenting PM, supply the exact accessible candidate Guide, actual Canary identity, qualification and PR/head. If head or relevant render path changes, revalidate and recapture or prove eligible reuse before re-presenting. |
| PM | Present the matching Guide and native evidence with actual candidate checks, scope and known limitations. The Guide is supporting proof, not a third gate; never infer owner decision from review or Guide access. |
| Production | Once exact PM approval and normal verified delivery are established, independently verify actual live source/build and access. Update the same Guide's Production selector to the verified deployment; retain prior current as Legacy with original provenance. Refresh/revalidate matching captures for the exact live source; leave Canary as its own real environment. Verify current links, full applicable coverage and archived versions before issue closure. |

Use existing Workbench project/Workshop Field Guide links only if their exact project identity and access are verified. Where native scoped inventory/reporting is available, follow the Workbench skill's inventory and adoption procedures: inventory, catalog, capture, complete release, truthful unavailability as supported; do not confuse a verified link with complete environment coverage. Use stable screen and element reference IDs, exact environment/release and selected view in issue drafts and PM feedback. Guide evidence cannot grant merge, publication or deployment authority.

## Naming And Presentation

Separate product environment (actual Production, Canary (QA) or other designated name), product release/build version, immutable source commit/artifact, Guide version, and hosting version/deployment sequence. A Guide may have its own revision; label it separately and apply the existing guideVersion policy. Current selector lists real designated environment release(s), Production default when designated. Historical selector lists retained earlier immutable releases newest-first, clearly marked Legacy. Never relabel old imagery as fresh. The working current/legacy selection pattern is reusable for both app and game projects, not a mandate to copy another project's art, information architecture, account data or URLs.

Complete coverage means more than a capture delta or hidden screenshot. Apply the [navigation hierarchy gate](navigation-hierarchy.md): include actual screens, nested panels, menu/control states, modal states, relevant empty/loading/error/disabled/success states and native responsive profiles, input/role variations and meaningful observed assets/behaviors. Use exact stable reference IDs and qualified current links. Keep historical source labels; represent unavailable versions and unobserved states honestly.

## Evidence-Based Exceptions

- A source-only library or a project with independently established no Guide requirement has no invented runtime or phantom Guide gate. Record the actual project policy and source-only/no-guide reason; validate exact package, docs, source and applicable tests.
- A no-visible-change PR in a Guide-required project still associates the exact candidate and independently proves unchanged user-visible render path, exact prior and new immutable identity, complete baseline/inventory and accessibility. Reuse only under the existing releaseCoverage provenance contract. Where deployment uses the same verified source, record its actual environment identity; a branch name is not live evidence.
- Missing access, coverage or proof is an explicit blocker for the affected required Guide; never fabricate screenshots, runtime, PR provenance or legacy records. Preserve prior complete data and label limited evidence.
- The standard Linux library tests are deterministic offline contract fixtures, not actual product qualification. Verify the real project and its Guide with authorized native browser/capture tests.

Use `scripts/check_release_lifecycle.py` on an independently collected lifecycle receipt to detect mismatched PR/head, missing actual Guide proof, premature PM/closure or invalid source-only exceptions. A pass checks receipt structure and identity consistency, not the truth of external observations.
