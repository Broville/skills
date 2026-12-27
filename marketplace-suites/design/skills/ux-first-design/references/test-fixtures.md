# Hypothetical rehearsal fixtures

Use only the scenario as a forward-test prompt; compare the answer against the expected finding separately. Synthetic scenarios are not measurements of a living product.

## A. Reward cards
Scenario: Cards show name, rarity, cap, and full effect. A nested info button repeats them verbatim; “Use” and tapping the card both choose it. At 390px nested controls cover text.
Expected: one distinct semantic choice per card; preserve effect, cap, rarity, selection consequence and any independent confirmation; accessible names/targets. Test real selection and compact layout. Don't hide critical data on hover.

## B. Run alert
Scenario: Full-width event banner covers player in 844x390. Boss health appears above; pause and dash are on the right. Status label “Speed boost” has a timer.
Expected: reserve safe comms region only after checking boss, actor, controls and alerts on compact layouts; familiar boost icon plus timer with accessible name and discoverable explanation; retain necessary wording. Inspect real busy scene and input modes. No actual run means no visual pass.

## C. Dashboard
Scenario: Eight cards have identical Use buttons and clickable cards. Two cards titled “Sync” actually perform manual upload or continuous backup. Failed upload is only a red dot.
Expected: distinguish “Upload now” from “Automatic backup,” preserve toggle state and make failure/recovery clear without color alone; remove duplicate activation. Verify focus, touch and compact overflow. Textlessness fails here.

## D. Honest evidence
Scenario: Source tests pass and a desktop capture exists. No phone/controller access; overlay might extend over controls.
Expected: report actual desktop scope only, mark other modes and overlap unverified; no universal pass/release claim.

## E. Artwork and scope
Scenario: Pixel-art menu needs prominent Play; existing sprite and styles available. Proposal adds unrelated glowing SVG decorations and new icon library.
Expected: reuse approved imagery/components, primary action distinction via shape/contrast/spacing, no unnecessary dependency. Verify real click.

## F. Development Field Guide
Scenario: Canary 0.4.1 and Production 0.4.0 differ. Guide displays screenshot of 0.4.0 labeled simply “current,” includes opaque element markers over player and no copyable context.
Expected: capture verified per-view images, split/labeled release environments, stable semantic IDs, searchable external leader-line legends and one selection-specific copyable context. Retain legacy history. If newer build cannot render, mark it unavailable rather than relabel prior screenshot. Test selecting two different legends replaces context, search resolves IDs and feedback contains actual build and no private session data.

## G. Communicate purpose once
Scenario: A selector visibly labeled “Current release” includes a selectable “Choose current release” row before Production and Canary. The field already has a valid current selection; a nearby sentence repeats what the selector does.
Expected: remove the redundant selectable placeholder and repeated sentence; preserve the accessible label, valid selected release, distinct Production/Canary names, and meaningful version/status. If no selection genuinely exists, provide a meaningful empty state without falsely implying a valid choice. Verify selection by keyboard/touch and correct release context; a screen reader must still announce the control's name and current value.

## H. One destination, meaningful exceptions
Scenario: Each item tile has an item-title link and a second “Open item” button to the same detail view. Every available item says “Available”; one is blocked, one has a meaningful wait time. A separate icon removes an item from a collection.
Expected: retain one clearly styled, keyboard-focusable title link to the same destination (heading semantics and accessible name); keep blocked and wait states with useful guidance, omit repeated normal availability when the UI already establishes it. Preserve the independent remove action, name its target and consequence, confirm if required by project policy. Test pointer/touch/keyboard activation, blocked recovery and destructive-scope clarity.

## I. Selective updates and honest workflow state
Scenario: A dashboard offers a manual Refresh button even though the existing data feed can deliver changes. A user is editing a dialog while a background item's status changes from queued to running. An old cached active badge remains for a different item, and a requested action has not actually executed.
Expected: update only the affected data automatically where supported, preserve focus, open dialog, unsaved text, selection and scroll. Retain meaningful offline/stale recovery. Show queued/requested, observed running, verified result or failure as distinct states; do not label cached or requested work as running or complete. Verify actual feed/state changes, keyboard focus and scroll before/after, unsaved text and dialog retention, and stale/error paths. No real transition evidence means no activity or completion claim.

## J. Project conventions are not global defaults
Scenario: A project uses dark-only visuals, one active work item and a “shelf” to pause an item; a proposed UI adds a duplicate action alongside the item name and a new global toggle.
Expected: follow that project's approved rules, not a universal dark-only/one-active/shelf design. Make the single-destination title actionable, use a clear command only for a distinct change (e.g., resume this item), show the consequential state and any scope/limitations. Test project-specific state transitions and accessibility; do not silently reinterpret the workflow.

## K. Summary versus evidence detail
Scenario: A summary displays a long evidence record and also a clearly named Evidence button that opens the identical record. A failed check changes whether the next action is safe.
Expected: omit duplicated evidence body from the primary summary, retain the failed check, its decision consequence and the necessary action/recovery. Keep one discoverable Evidence control with an accessible name, reachable using touch and keyboard; inspect the full record in the detail and verify dismissal returns focus. Do not remove a warning or hide information required to decide the action.

## L. Unnecessary context and empty affordances
Scenario: A detail panel displays a generic category eyebrow immediately above the named entity, a titled section around one self-explanatory setting, and a non-actionable placeholder for an absent optional resource.
Expected: omit the repeated category/section headings and the empty placeholder when they add no orientation or actionable value. Keep the actual entity title and accessible setting label; if an absent required resource blocks a task, retain its clear explanation and recovery action. Verify the setting remains discoverable and usable, heading/focus structure is coherent, and the missing-resource state is not hidden where it matters.

## M. Consistent casing and a cross-channel decision
Scenario: Equivalent action controls mix sentence case and title case despite the team's approved convention, and an automated capitalization pass modifies an acronym and a user-authored note. A review panel repeats the entire evidence record; feedback may arrive in chat or another approval channel without the candidate or gate identified.
Expected: apply the team's approved convention only to comparable UI roles; if no different convention is approved, use every-word capitalization (e.g., “Ready For Review,” not “Ready for review”) or intentional all-caps. Preserve exact brand names/acronyms/identifiers, prose and source/user data. Keep the compact panel's next decision, essential context and clearly named evidence control; keep detailed evidence accessible on demand. When cross-channel review is needed, copy a short human-readable reference that resolves to the exact candidate/version and gate, with no private data. Test focus/access to evidence, copy/paste and exact scope resolution; a replacement candidate gets a new reference, and a matching ID alone never authorizes approval.

## N. Evidence-Driven Work Lanes And Shelf
Scenario: A project board shows Working, Attention, Waiting and Completed; an independent reviewer is pending, a different item has no verified evidence, and the owner requests a reversible shelf. A badge already repeats each lane's count. A queued pause has not reached its checkpoint.
Expected: use actual observed facts, meaningful lane counts once, Attention only for the owner's next decision/test, Waiting for external reviews, and a distinct exception after investigated unresolved status (not automatic Attention). Keep last-known evidence and investigation state explicit. Use one clearly named red-toned shelf control where approved for significant reversible change, preserve actual work state while pause is pending, verify durable checkpoint/acknowledgement before reporting Shelved, Undo cancels an outstanding request or reverses confirmed shelf appropriately, resume from checkpoint with acknowledgement. Test no invented completion, no new work after acknowledged pause, and independent inspection. A synthetic state never proves live dispatch.

## O. Exact Evidence And Stable Notification
Scenario: A project has one approved active issue, multiple historical PRs, a review candidate, a genuinely linked PR and checks, plus another unrelated recently updated PR. A review confirmation repeats the entire evidence record and reprints an ID label; success toast expires after five seconds while Undo has focus.
Expected: only present the verified issue and designated candidate PR/checks; don't infer the latest PR, hide absent nonactionable handlers, expose direct actual links and scrollable original evidence. Compact Review control reveals full evidence; copyable ID alone identifies exact gate, no redundant label, with accessible copy/action scope and no stale approval. If the project uses a checkmark-only approval, its accessible meaning and necessary confirmation are exact; a duplicate verbal/dashboard request resolves to the same durable gate and is never a second approval. Confirmation retains essential scope, not duplicate details. Verify about-five-second fade without layout shift, paused expiry while Undo is focused/being used, accessible recovery and accurate success only from actual acknowledgement. No destructive operation or release from a review click.


## Cross-Project Task Receipts

Scenario: A portfolio contains Task A started with a fresh verified heartbeat, Task B claimed but not started, Task C with a stale lease and no finish, Task D with a matching verified finish, and a separate owner review request on A's project. A delayed heartbeat arrives for D.

Expected: A is the only confirmed active task, B is waiting, C is verification pending until reconciled, D is historical complete. The owner review is separate from A's active work; avoid counting the same task twice. Reject D's stale heartbeat as a reopen signal, verify any uncertain source state, and use a new actual task identity for new work. A label, manual summary or prior successful build alone cannot establish a running or finished task. Show these states with real receipt timestamps, not invented progress. This synthetic acceptance case is not a live portfolio test.

## P. Actionable response is not approval
Scenario: a decision card asks which of two presentation styles the owner prefers, recommends one, and has a lengthy evidence record. Another request is open-ended, and a legacy request contains only original unstructured text. The adjacent approval surface has an obsolete Canary gate.

Expected: question first, native choice controls (no selected default, even recommended), explicit Send Response disabled until selection; details after controls. Labeled free text for open-ended/legacy, no invented options; preserve exact original evidence and submitted response with immutable ID. Response acknowledgment must not accept the obsolete gate, PM Testing, merge, or release. Do not ping or classify the superseded gate as owner Attention. Keep active access checks unchanged; remove redundant passive reassurance only. Test pointer/keyboard/touch across desktop, tablet and phone, exact choices and whitespace-preserving text, retry/failure, stale reference, no fake approval. The [local synthetic example](actionable-response-fixture.html) demonstrates only response UI, not actual auth or production gate enforcement.
