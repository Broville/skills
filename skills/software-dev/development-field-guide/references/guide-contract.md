# Guide manifest and interaction contract

## Scope and evidence

A guide is a read-only visual reference of an actual interface. Review each asset before including it. For a verified set, obtain identity from a running release (application version/build API, artifact identity, signed release, immutable source, image digest or equivalent), then capture and record the actual environment and active feature gates. Do not access unauthorized services or real accounts. A screenshot may use a synthetic fixture that runs the exact source; it is never evidence of actual customer login, remote integration, or deployed behavior. Mark the capture type and what was verified. If a current environment is unavailable, retain an explicit unavailable state with explanation rather than claiming a historical screenshot is current.

Inventory roles and states, including title, first-run and sign-in, home, panels/navigation, common workflows, content/detail, choice dialogs, error/recovery and success, empty/disabled/loading, settings and help, final results and exit. For each state specify viewport, actual input mode, role/fixture, environment, build, and screenshot source. Label all meaningfully distinct elements. Snapshot dynamic, rare or privileged examples in a synthetic isolated test; never change live data for a capture. Record uncaptured states in `coverage_gaps`. Avoid screenshots of private credentials or IDs even if later redaction is planned. Prefer recapture with synthetic data. For an authorized public guide, use only captures that passed data and rights review.

## Version-neutral identity and manifest

The active template uses `reference-catalog.json` (schemaVersion 1) and `guide.json` (schemaVersion 2), not the prior release-scoped manifest. Their illustrative examples in `templates/guide/` are the complete runnable shape.

- Catalog: `categories` keys are unique alphabetic prefixes with name and next monotonically allocated integer. IDs have at least three digits; 1000+ expands naturally. `chapters` contain semantic navigation name/subtitle and stable screens. `screens` contain ID, category, chapter, name, variant, indexLabel, and ordered persistent reference IDs; whole-screen ID is the screen ID, blue ordinal 0. `references` are immutable semantics with id, screen, kind (screen/element), title, desc, and old aliases. Keep old aliases scoped by selected release/screen. Reuse verified same semantic screen/state across releases only; never merge distinct role/device/state or coincidental labels.
- Index: project, audience (local/private/public; public explicitly authorized), defaultSet, currentSets, sets, captures; optional configured IANA timezone. Every release stores its unique id, environment, actual version and label, detail, note, sections, captures map (screen ID→capture ID), plus verified sourceCommit and commitTime if available. Store actual commit timezone-qualified timestamp, not deployment/capture time, use configured/browser timezone and preserve full UTC/hash in disclosure. Missing legacy identity is not invented. Capture and release verification notes, gates, observed identity and coverage gaps should remain available in provenance and note.
- A capture record stores screen, asset (file, alt, caption, sha256, privacyReview, viewport width/height/input, kind, provenance and optional actual fixture/capture-time/crop metadata), placements by stable reference ID, order, geometryAudit. Real assets must be local relative PNG/JPEG/WebP with reviewed privacy and rights. SVG is allowed for explicitly illustrative local examples only. For each rectangle store normalized bounds [left, top, width, height], verified boolean and actual geometryEvidence; if unknown, verified=false (legend-only; no outline/leader). Only verified rectangles participate in reverse selection. Order top-level regions in reading order and each parent before recursively ordered children. Record parent IDs and independent exact visible boundary evidence. Blue ordinals may change; persistent IDs remain.
- Release records may use baseSet plus explicit changed capture map, removeScreens, revalidatedScreens and substantive revalidationNote. Validate all inherited unchanged screens were revalidated; don't borrow capture or commit metadata dishonestly. Retain every prior capture/release without alteration; allocate new captures by unique ID. A one-view change shouldn't rewrite unchanged IDs or assets. Validated append-only catalog keeps prior entries and aliases.
- Use scripts/validate_catalog.py and prior catalog/index diff (required for updates) to enforce scope and asset integrity. The former v1 validator files are retained solely for migration/reference; active assembler and browser renderer use the schema above.

## Interaction pattern

Place an unaltered capture with adjacent scrollable legend and an inline Feedback template. Semantic rows label entire Panels, headings, names, status and controls. Suppress a visible description only when it exactly duplicates its title after case/whitespace normalization; preserve the manifest. Whole screen is blue ordinal 0 with its persistent screen ID and [0,0,100,100] bounds. It can coexist with ordinary selected elements. Reference IDs stay stable; blue ordinals reflect verified hierarchy. Use thin persistent unfilled gold outlines around verified selected bounds and matching gold lines from each visible selected row, an additional transient cyan outline/leader for an unselected hovered/focused row, pointer transparency and no numbers or labels on artwork. Historical point-only or approximate targets remain searchable but have no outline/leader until independently measured. On mobile stack capture and legend, preserve zoom and accessible touch targets, and keep the capture visible as the legend itself scrolls.

Every device uses the same toggle action; avoid pointer-type heuristics. Click/tap/Enter/Space toggles any number of references in that screenshot only, without scrolling or focusing text input; search routes in place to the matching screen and selects the term; screen index views the screen. Selection and typed draft state is scoped by release environment/set and capture ID, with no cross-screen aggregation. Actual keyboard focus of an unselected legend row and desktop hover show an additional transient cyan leader/outline. A selected hovered row stays gold, and gold selected leaders remain for visible rows. Omit any leader whose source row is scrolled out of view rather than draw a misleading floating line; preserve selected outlines and restore the leader when the row returns. The adjacent per-screen Feedback template shows project/version/environment once, screen name and variant once, persistent screen ID and selected references; detailed capture/source provenance stays in the disclosure. Add (left) explicitly replaces that screen's generated references and enables What happened and Expected behavior, preserving existing text. Copy (right) emits exact context and both fields. Do not auto-focus text input on Add, Copy, selection, search or screen navigation. No global bottom feedback form, per-row Use, telemetry or auto-send. Use separately labeled current/legacy selectors without redundant selectable heading placeholders.

Feedback example (hypothetical, not real app evidence):

```
Example Workspace · 1.2.0 · Canary
Command Deck · Desktop
Screen ID: HM000
References: HM002 — Play Panel; HM004 — Play action
What happened:
Expected behavior:
```

Use human-readable names with stable IDs and actual non-sensitive build identity. Do not copy raw browser URLs, private paths, token/account/session IDs, invite codes or personal records. Keep the visible description grounded in the screenshot. The user can edit the description before manually copying.

## QA receipt

- Exact project/version, environment/gates/build/digest, screenshots/capture variants, counts and unverified gaps.
- Native app journey verified from the actual entry point with approved fixture data.
- Rendered guide: screenshot decoded, boundary correct, no overlays, desktop and small viewport no clipping/overflow; zoom and keyboard/touch usable.
- Current/legacy switching, visible badge, screen index, search-route + highlight, same-screen multi-selection, Add/Copy, preservation of both text fields, exact scope, reverse selection of smallest verified target with only legend scroll, no page scroll or input focus, with actual touchscreen checks where available.
- Privacy/rights, authorized guide audience and exact publication receipt. An unavailable browser, physical touch/controller or true account workflow must be reported honestly.
- Record next visual/functional release as a guide update gate; validate old asset identity/history and scope before release. Keep both versioned data and source recoverable without relying on a temporary browser session.

## Native scroll-state coverage
For each meaningful scrollable region in the actual interface, record viewport, clipping/occlusion, native scroll extent, and measured fully visible target bounds in the capture. Preserve immutable earlier capture records and the same semantic screen/element IDs. A release may declare captureViews: {screenId:[{id: captureId,label: "Top"},{id: captureId,label:"Scrolled lower"}]}; first view matches the normal capture map. Use separate real native viewport images, not stitched/altered geometry; collect enough overlapping positions for finite controls. For long repeating items use representative first/middle/last and state counts/limits. Active capture renders only verified full rectangles and solid lines; clicking a reference measured in another capture chooses that view. Retain selected semantic IDs and typed feedback across views, include active scroll state once in Add/Copy, no text focus or automatic page scroll. Test both directions, switch top/lower and ensure hidden outlines disappear/reappear. No private hostnames, account identifiers, browser chrome or credentials: inspect image content and scan raw files plus metadata before authorized public delivery.

### Capture and release safeguards

Enumerate both horizontal and vertical native scroll regions. Preserve stable identities across actual capture views and show measured geometry only for the active view. If a composite and specific item share exact geometry, mark the composite hitTarget: false rather than making its child impossible to select from the image. Keep real intrinsic image dimensions in assetSizes and reserve the displayed frame before decode; test a delayed image response while switching between same-screen captures and confirm no outer layout/scroll movement. The independent guideVersion patch increments on every published game release or guide-only update. With Production, match its major/minor and reset guide patch to zero only when that Production prefix changes. Never reset on Canary-only advancement. Verify previous index gate.

### Full mode and complete list evidence

Use independent Full, Tablet, Mobile view modes in that exact order with Full default; Tablet and Mobile expose actual measured visible references, including precise clipped portions marked partial with Full continuation. Full pages have stable capture IDs and exact native image dimensions, one lazy-loaded active page with prev/next and selector. Enumerate the observed native list and ensure listCoverage references equals union of actual visible per-page references. No unverified active legend entry; documented missing modality-only controls and duplicate legacy aliases are explicit. Every unique measured target must be reverse-addressable when not completely covered by more specific children, and each selectable legend hover renders solid outline/line. Exact text Range fragments can use segments. Preserve each selected ref’s actual capture and page label when changing Full pages and adding/copying feedback. Include guide build version once. Keep public artifact within hosting limits, no unlicensed/private data, and verify delayed page image geometry plus native desktop mouse and tablet/mobile touch interaction; representative capture profile alone is not physical-device QA.

Use viewOrder [Full, Tablet, Mobile], defaultView Full, viewportProfiles per declared CSS landscape/portrait orientation and input, profileViews[mode][screenId] = {id,label}, and profilePairs[fullScreenId] = profileScreenId. Every mapped image must have actual intrinsic dimensions matching its profile. A partial placement is a measured visible intersection, not guessed offscreen geometry. Use profileUnavailable with explicit reason when an actual requested profile cannot be captured. Preserve profile-specific capture provenance in feedback and never relabel archive assets.

### Profile legend hierarchy

Each current profile has exact order, legendParents (child ID to same-screen parent ID), and legendOrderEvidence with a method, fullCaptureIds anchors and parentEvidence for every relation. Preserve actual semantic order of shared Full anchors; insert new targets at native measured reading-order positions under the most specific actual parent. Parent-first contiguous preorder is required. Document responsive read-order differences in responsiveOrderReason or native source ordering without an existing Full anchor in nativeOrderReason. Do not infer hierarchy merely from overlapping boxes or stable ID allocation order. Historical data and permanent IDs remain unchanged.

### Current profile orientation and integrity

Optional profileOrientationViews: mode (Tablet/Mobile) → orientation (landscape/portrait) → stable screen ID → {id,label}. Supply both actual native maps only if the app genuinely supports both; an explicitly unsupported/unavailable orientation uses profileOrientationUnavailable[mode][orientation][screenId] = actual reason. Existing profileViews single-map captures remain supported without falsely offering two orientations. Each orientation independently validates ordered viewport width and height, native PNG IHDR, assetSizes, complete displayed screenshot frame and measured visible rows. Full is independent of orientation and shows no orientation switch. A real layout may differ between orientations; never rotate or stretch an existing screenshot. Preserve stable logical IDs, same-screen selection, provenance and exact per-orientation partial continuation to a verified Full page.

For independently captured native scroll-state pages in an orientation, the profile record can include pages: [{id,label},...] with its primary id first. Every page must have the same logical screen, profile and ordered dimensions, exact visible rows and independent measured order. Show actual current page only, previous/next/select, stable logical selection and per-reference original capture/page provenance. Full continuation remains available for clipped targets.

### Common physical scale and capture ownership

For native Tablet/Mobile profiles, render the screenshot frame centered with width proportional to native width divided by native long side, using one shared long-side fit of the available container width and 76vh in the bundled template. Portrait and landscape at the same viewer size must have swapped long/short displayed dimensions within 2 CSS px. Full is unaffected, Enlarge intentionally separate. Geometry remains based on the real displayed image frame. Capture ID identifies semantic screen/page and provenance independently of image digest; equal image bytes may be deduplicated as files only, not merged as captures. Optional source-measured semanticAncestorIds are nearest-first actual UI ancestors and must produce nearest visible parent in legendParents; no guessing based on overlapping boxes. Disabled composites and aliases never compete in reverse resolver.

### Minimal Category Navigation And Chrome

Display the category strip only when two or more category destinations are available in the selected release. Hide it in layout and accessibility tree otherwise. Search and Screen Index remain independent; All Screens and Clear Search work without a singleton category button, preserving screen-specific selection and feedback. Title Case every word of generic visible labels, headings and buttons (deliberate all-caps exception); exact captured applications, source labels, brand spelling, stable IDs and prose remain verbatim.

Under the singleton condition also omit the duplicate category section heading and subtitle rather than reserving empty vertical space; meaningful search-result headings and multi-category section headings remain.

Bulky release note content belongs under a Release Notes button inside the existing Release Provenance disclosure. Show exact full release note in a native accessible modal (Close, Escape, focus restored); do not duplicate a gold note paragraph on the primary UI. An explicit release-specific criticalWarning may retain a genuine essential task/safety instruction once on primary UI; keep release notes exact and do not hide necessary warnings in the modal only.

Structured releaseNotes: optional nonempty array of unique meaningful factual strings reviewed against the immutable original note. Render two or more as ul/li, one as plain paragraph; absent uses the unmodified legacy note paragraph. Verify exact items, real button appearance/focus, Escape/Close and no duplicate inline disclosure. Never auto-split sentences.

An initial reviewed releaseNotes presentation supplement may be added to an existing current or archived release on a guide-only revision; original raw note, prior structured entries, source and capture provenance remain immutable.

Review distinct facts/topics (including capabilities, scope, provenance, limitations and navigation) in addition to release changes; use bullets for multiple distinct groups, plain text for one coherent topic. Preserve original wording and context. Do not split logically linked qualifications just to increase bullet count.

### Independent Release And Workflow Evidence

An app and its Field Guide have separate version identities. If only guide chrome, legend or release-note presentation changes, retain the previously verified app version and native capture provenance and advance the guide version alone. If app state or its environment gates change, collect or explicitly revalidate the affected captures. A chosen project release-numbering alignment never substitutes for actual version evidence. Publish a guide only within the appropriate audience/gate and keep legacy notes and captures intact.

For workflow screenshots, capture actual state transitions and annotate the evidence state (requested/queued, acknowledged, waiting for another reviewer, owner decision, unresolved, completed) without inferring backend or worker behavior. If a sample uses fixtures, preserve that provenance. Show a single scoped reference and do not duplicate an underlying approval identity; approval requires the product's authorized review workflow, not guide interaction. The intro, Release Provenance and Release Notes should communicate each fact once. Short visual success feedback is a separately verified state; capture before/after on the actual viewport when relevant and test that its dismissal does not shift the layout or remove required recovery.


### Mandatory Complete Current Release

The selected Current releases must match a separate, reviewed stable screen/state and
category inventory, **not** a count reconstructed from the proposed capture delta.
A completely captured Production cannot excuse a partial Canary. Designate the
intended current environments independently; each must have exactly one complete
current set. An unavailable environment must not be silently dropped or relabeled;
stop publication and report the blocker.

Add releaseCoverage: {version: 1, currentEnvironments: [...], releases: {...}} to
the index. Each full release record is keyed by its stable release set ID:

- reviewEvidence: actual independently reviewed inventory evidence (native
  journey/route audit and prior verified reference), not a claim inferred from the
  images already supplied.
- screens: map stable logical screen/state IDs to {section, views, unavailable}.
  The IDs and exact category membership must equal the resolved capture map
  and navigation sections. Count equality is insufficient. The five view keys are
  Full, Tablet.landscape, Tablet.portrait, Mobile.landscape, Mobile.portrait.
  views explicitly lists measured applicable views (Full required, including
  paired logical states); unavailable maps every remaining view to its genuine
  unavailable/not-applicable reason. Also preserve native profile restriction
  evidence in existing profile omission fields; never stretch/rotate a capture.
- baselineSet: prior independently reviewed same-environment full inventory.
  On an update this is the previous complete current set; do not overwrite its
  inventory. On initial adoption of an existing incomplete guide, recover the
  last independently verified complete baseline from the archived set and record
  actual source/capture evidence. For a new project, review the entire
  applicable initial inventory before captures. reviewedChanges maps every
  added/removed stable ID or changed view-applicability record to its explicit
  approved/reviewed reason; a capture-only delta has an empty map. Preserve original
  historic screen, reference and capture records even if no longer applicable.
- captureEvidence: every resolved primary, Full, capture variant and device
  continuation capture ID has kind (captured or revalidated), targetIdentity
  (environment, version, immutable exact source/build plus available
  sourceCommit/artifactDigest/buildId/featureGates), verifiedAt (zoned timestamp)
  and evidence. A revalidated capture additionally needs fromSet, exact
  fromIdentity and unchangedRenderPath describing actual checked equivalence,
  not mere equal bytes or commit similarity. Preserve original capture file,
  hash, capture time and provenance. Viewer discloses revalidation separately.
  Unknown/changed paths require fresh actual captures.

A baseSet delta resolves primary and continuation/profile pages for unchanged
screens; changed screens supply actual new pages. Independent inventory remains
full and exact source-bound evidence covers every inherited/newly captured asset.
For any update publication, pass both previous catalog/index paths to validator
AND assembler. Missing independent contract blocks Current publication.
Validation is structural: it cannot authenticate human review or prove stated
render equivalence; native/source verification remains mandatory.

A targeted local/private status: preview record requires explicit previewScope
and a label containing Preview. It is accessible only via the separate Limited
QA Preview selector, never Current or Legacy, never a public guide set or a
complete baseline. Keep the complete current release selected by default.

Acceptance: exercise all current environments in native representative desktop/
tablet/mobile; verify categories, Full and actual profiles, screen index, search
for a stable reference on a middle Full continuation page, confirm exact page
and forward outline geometry, reverse-hit the same reference, and copy original
capture/page identity. Negative fixtures reject delta-only, equal-count
substitution/duplicate mapping, hidden category, partial second environment,
unproven reuse and missing reviewed changes. The example_coverage.py helper is
synthetic test-only, never a way to mint real inventory or approval.

## Navigation Discoverability Qualification

The independent actual panel/tab/state navigation inventory and rendered Guide browser traversal must agree. See [navigation hierarchy gate](navigation-hierarchy.md) and its offline receipt validator. Existing archived manifests remain immutable; use the additional receipt for each new complete current release, not as invented retroactive history.
