---
name: showcase-handoff
description: "Deliver a concise, consistent, verifiably version-matched showcase for a completed build, site, file or guide, including exact access, changes and specific testing steps. Use when handing a deliverable to a reviewer or reporting build progress."
license: MIT
compatibility: "Open Agent Skills format. Requires access to the actual deliverable and its verification evidence, plus the authorized recipient's communication channel for a completed handoff."
metadata:
  author: Broville
  version: "0.2.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Prepare a build, artifact or release for user testing","Deliver a project showcase or review handoff","Respond to a requested percentage-complete update"]'
  inputs: '[{"name":"deliverable","description":"Project, deliverable type, exact version/revision and intended review target","required":true},{"name":"evidence","description":"Verification receipt for that exact accessible build or file","required":true},{"name":"review_scope","description":"Requested changes, specific test path and any decision reference or known limitation","required":true}]'
  outputs: '[{"name":"showcase","description":"Verified, version-specific handoff in the intended conversation; delivery receipt or explicit pending status"},{"name":"progress","description":"Single defensible percentage when requested; 100% only after verification and successful handoff"}]'
  tags: '["showcase","release-review","handoff","verification","project-delivery","communication"]'
  related-skills: '["verification-before-completion","shipping-and-launch","documentation-and-adrs","ux-first-design","development-field-guide"]'
  source: "Original Broville workflow draft informed by iterative product delivery and review."
---
# Showcase Handoff

## Description

Make reviewing a deliverable effortless: one exact thing to open, what changed, and how to test it. Present an artifact only in the state actually verified. Delivering a showcase does not itself grant PM acceptance, merge authority or release/deployment approval; an explicitly scoped subsequent PM decision may authorize the exact normal merge.

## Steps

1. **Identify the exact review target.** Confirm project name, deliverable type, version/build or revision, environment if meaningful, and review gate. Separate app, guide, file or other independent releases, even when they belong to one project. Identify the authorized receiving conversation; do not send to a different audience.
2. **Verify before presenting.** Open the actual hosted URL or access the exact file; confirm visible version/revision or independently match the served artifact to the tested build, then exercise the requested primary path. A cache-busting query, commit, successful build or HTTP 200 alone does not prove the intended live version. Verify access suits the recipient, including permissions on a tested signed package or file; if the same verified binary now uses a different verified backend/configuration, keep the binary identity and issue revised, explicitly superseding test instructions; test the changed environment rather than rebuilding unchanged bytes unnecessarily. Use a native authorized attachment or usable download link for files, not local/internal paths. If the target is a local candidate, identify it as such; do not imply it is live. If the exact URL/file or verification is unavailable, keep the deliverable pending rather than filling in a guessed link.
3. **Prepare the first usable Showcase only after agent QA.** In the normal two-gate GitHub issue workflow, Gate 1 is Issue Draft Approval before creating the actual issue (or verified existing owner-approved issue). Implementation, agent QA and already authorized private test-build/Canary preparation are internal steps, not additional routine gates. After the usable candidate is verified, create exactly one linked PR for the first Showcase; preserve that PR through feedback. Use the exact issue/PR/head, current base and check evidence, accessible actual test artifact and relevant native screenshot/attachment. PM Testing Approval starts at the successful delivery of this usable Showcase, not PR creation, build completion or a placeholder gate. Keep superseded legacy Canary-preparation requests as historical evidence only: no new ping, no pending owner action count, no PM approval equivalence. Required private-build authority, mandatory confirmations and separate consequential Production/release scope remain real boundaries. Other explicitly approved project workflows may differ.
4. **Compose using [the template](templates/showcase.md).** Use one heading containing Project, Deliverable And Version; then direct Open link/file, brief Changes bullets, and a short concrete What To Test path with expected result. Include a specific limitation only if material. Match the user's channel formatting (e.g. ordinary Markdown or plain text). Use the approved UI/message-label style; by default capitalize every word of visual titles/headings/labels, unless intentional all-caps/another approved style; preserve names/acronyms/identifiers and normal prose.
5. **Keep exact approvals traceable.** If review/approval crosses channels, include the short human-readable, copyable Decision Reference tied to the exact candidate/version and gate; changed scope/candidate requires a new reference. Never expose private session data or treat a matching reference as approval. Do not ask for approval if the user requested only review. Keep the actual issue as the durable root of research, plan, comments and work; never substitute an unrelated/latest PR. In the normal two-gate workflow, explicitly state that exact PM acceptance authorizes the designated PR’s normal guarded merge after applicable checks and protections pass. Merge only the approved exact head through the supported path; do not ask again solely for the same unchanged action. A genuinely different approved project workflow can define a different effect; do not infer merge authority from mere testing feedback. Read [the exact merge authority contract](references/merge-authority.md) for merge-capable gates. Production promotion and other releases remain separately authorized. The review gate carries the actual verified showcase payload, exact check receipts and exclusions, with immutable unique decision/visual option IDs. Link feedback to the same issue/PR and exact candidate; use a fresh reference for revisions. When showing a local document candidate, a bounded escaped exact diff and its source receipt may be the evidence without a fabricated PR or live URL. Attach each rendered option directly and use globally unique concise identifiers, not reused group-local numbers. If a project uses another approved workflow, use it instead.
6. **Deliver and verify delivery.** Send the handoff in the intended authorized conversation with the exact link/attachment; confirm successful send/readback if uncertain. A prepared draft, private progress note, CI completion or verified link is not a completed user handoff. An ordinary response request, selected option, recommendation or legacy reply is not PM acceptance; use the UX-first-design response contract when seeking input rather than authorization. Mark the deliverable **Ready** or progress **100%** only after both exact target verification (actual live verification for hosted builds) and successful delivery of its handoff to the user. This means the handoff is ready for PM testing, not that PM acceptance, merge, promotion, or unrelated integration is complete. If not delivered or blocked, record pending and fix delivery; do not present a ready claim.
7. **Progress-only requests.** If asked for completion percentage, reply with only one defensible percentage (e.g. `75%`), not a status narrative, list, ETA or unrequested link. Use a stable actual task/checkpoint denominator and weight only completed work; reserve 100% until Step 6. If no defensible percentage is possible, establish the scope/evidence first or state that it is not measured rather than inventing one. Answer explicit requests for details separately.

## Pitfalls

- Do not bundle different app/guide versions under one generic link or reuse an outdated decision reference.
- Avoid generic “test it” directions, redundant summary copy, fabricated progress, hidden limitations, and ready claims before handoff delivery.
- A screenshot or build result alone is not proof of a hosted interaction; a delivered URL alone is not proof of version or access.
- Do not expose private paths, credentials, session details, or environments to an unauthorized audience. Do not infer release/merge permission from a review handoff.

## Verification

For each ready deliverable, verify exact version/revision, usable access, real intended test path, stated changes, relevant limitations, successful delivery to the correct user conversation and decision scope if applicable. Test the handoff text for version/link consistency and specific user test steps. If independently versioned items differ, use separate sections. Use [acceptance scenarios](references/test-fixtures.md) and run the offline [synthetic model](references/two-gate-fixture.py): `python3 references/two-gate-fixture.py` from the skill directory (four cases, exit 0). These are hypothetical workflow acceptance, not actual provider/approval/release evidence.

## Cross-References

- [Reusable Showcase Template](templates/showcase.md)
- [Acceptance Scenarios](references/test-fixtures.md)
- verification-before-completion: evidence for exact completion claims.
- shipping-and-launch: release lifecycle; documentation-and-adrs: project records.
- ux-first-design and development-field-guide, when available: user-visible design evidence and stable references. These are optional companion skills; this handoff works without them.
