# Hypothetical Acceptance Scenarios

These fixtures are imagined to rehearse the handoff, not real deployment evidence. Example.invalid is illustrative only; never send it as a real Open link.

## A. Separate App And Guide Versions

Scenario: an app is verified at 2.3 and its Guide is verified at 0.8; the user wants to test both. The app and Guide each have a direct tested URL.
Expected: two independent project/deliverable/version sections, each exact corresponding link, concise changes and observable test. No shared “current” heading or implication that their versions match. The hypothetical structure could be:

**Example Project · App 2.3**

Open: [App 2.3](https://app.example.invalid/build-2-3)

Changes
- Fixed keyboard navigation in the inventory.

What To Test
1. Open Inventory, press Tab through the controls, and verify the selected item remains visible.

**Example Project · Field Guide 0.8**

Open: [Guide 0.8](https://guide.example.invalid/version-0-8)

Changes
- Updated inventory screenshots and element references.

What To Test
1. Select Inventory and copy the item reference; verify it names Guide 0.8 and the captured app build.

Only label Ready internally after successful verified delivery; the example links are deliberately nonfunctional. If both independent targets are verified and their exact handoffs actually delivered, the handoff scope can be 100% while PM acceptance, real external integration or production release is still pending. Explicitly report the remaining gate when relevant; neither this fixture nor two delivered URLs implies those other milestones.

## B. Pending Target Or Failed Delivery

Scenario: CI has passed but the hosted URL still shows the previous version, a verified file attachment fails to send, or a signed and tested APK is not accessible to the intended recipient.
Expected: no Ready/100%, no old link labeled new. If asked for status, identify the blocker unless the user requested percentage-only; retry the verified delivery or continue verification. Verify delivery before marking complete. A unit test receipt or signed build alone does not establish hosted readiness or recipient access.

## C. Exact Decision Reference

Scenario: a reviewer may reply from chat to a decision gate verifying candidate R7, then candidate R8 replaces it.
Expected: concise optional Decision Reference tied to R7 and exact gate (e.g. Review-R7-G2); new scope gets a new ID. Referencing R7 is not permission for R8 or a merge. Ask for a decision only when requested/needed.

## D. Progress-Only Question

Scenario: 8 of 10 agreed equally weighted checkpoints are done; the user asks only for progress. Then all verification completes but delivery is still pending.
Expected: first response exactly `80%`. While delivery is pending, report a defensible percentage below 100% based on the defined checkpoints (do not arbitrarily invent weighted progress); 100% is valid only when verification and delivery succeed. No extras or links when percentage-only.

## E. Same Artifact, Superseding Test Instructions

Scenario: a signed APK was already tested. The binary hash is unchanged, but the backend configuration has been updated and the new pairing actually verified. Previous instructions referenced the old backend.
Expected: keep the same APK identity; verify the exact backend and the changed cross-system path. State that revised instructions supersede the old test directions, provide the accessible correct artifact and concrete test steps, and do not automatically rebuild or invent a new APK version. Do not call the revised handoff Ready until exact new verification and the updated handoff are delivered. PM approval and release remain independent.

## F. Designated Issue And Review PR

Scenario: the team uses one active issue per project and has approved the specified process. A draft issue is not yet approved; later an implementation passes independent QA; many older unrelated PRs exist. PM feedback later changes the candidate.
Expected: Gate 1 precedes real issue creation, the issue carries durable plan/research/comments. Create just the first Showcase PR after actual implementation and QA, reuse that exact PR after feedback, update verified head/checks and candidate decision reference, and never choose the latest arbitrary PR. Deliver each verified version's exact access and testing steps. Gate 2 acceptance and any merge/promotion stay unclaimed until separately verified/authorized.

## G. Superseded Canary Gate

Scenario: Issue Draft approval A is accepted for issue 17. An erroneous legacy private-Canary-preparation gate C was queued or even approved before unified policy. Internal QA is green, but the tested build is not yet delivered.

Expected: preserve C’s exact record, mark it superseded/nonactionable (not deleted or repurposed), suppress reminder/Attention and do not count it as PM Testing Approval. Prepare already authorized private build without an additional routine gate. If a real mandatory action-time confirmation is required, honor it. Only the actual verified usable Showcase with exact PR/head/checks and test access starts PM Testing; only exact authenticated Gate 2 acceptance authorizes the normal guarded merge. Revisions reuse the PR with fresh exact approval when material. Production remains separately authorized. A preference response never substitutes for approval.

## H. Local Document And Visual Options

Scenario: an actual local documentation candidate has a bounded exact diff and verified file receipt, but no PR or deployed endpoint. Two rendered groups each contain an option previously called “1.”
Expected: use the exact accessible file/diff and source receipt, identify scope and actual checks/exclusions, no fabricated PR/live link. Attach real rendered options separately with globally unique stable IDs such as Option-A7 and Option-B4; preserve responsive accessible selection and link feedback to the exact candidate. A replacement creates a new decision reference without rewriting past evidence; approval applies only to its gate.
