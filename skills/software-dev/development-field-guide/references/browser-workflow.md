# Browser workflow QA (reusable test)
Run against the actual assembled guide and repeat after changing layout or interaction.
Use the approved browser/testing tool available to the project. This static template does not need a backend, third-party script, or a new hosted site.

## Assemble the illustrative fixture
```sh
python3 scripts/assemble_catalog.py templates/guide/reference-catalog.json templates/guide/guide.json example-guide --allow-example
node scripts/test_renderer.mjs
```
For a content-substitution test, change the illustrative project's name, a category and screen name, and two element labels in a separate copies of the catalog and index. Keep asset hash and semantic IDs stable. Copy the fixture SVG beside it, assemble to a fresh output directory and serve that directory through your approved local preview tool. Verify the substituted names render without editing the renderer, CSS or HTML. For a real guide, use actual authorized app captures, omit `--allow-example`, and do not publish a sample.

## Acceptance
1. Observe initial current Production, its actual build label and independent current Canary/Legacy choices; no repeated instruction option.
2. Select a real screenshot using screen index. Click the center of a verified child target inside a verified panel, then tap/hover the panel-only area; confirm the correct legend row, only the legend scrolls and page/image/focus are unchanged. Verify an unverified target cannot be reverse-selected. Verify the blue 0 Whole screen row has a persistent version-neutral screen ID; hover/choose it to outline the exact capture frame, combine with an ordinary numbered element, and verify both in Copy. Confirm identical title/description copy is not repeated, selectors remain grouped with their labels, and meaningful provenance is intact. Hover a Panel and heading: one transient cyan outline/leader, distinct exact outlines; no text labels over art. Toggle two different rows; gold outlines and gold leaders persist after cursor departure, selected hovered target stays gold, and neither text field receives focus. Verify the screenshot remains visible while scrolling the legend; hide lines for selected rows scrolled out of view and restore them when visible. Deselect one and confirm the others persist.
3. Click Add as an ordinary visible-button click, not a locator that auto-scrolls for testing. Verify scrolling is unchanged, focus is not on a text input, both fields enable, and reference context contains exactly those two IDs and the correct screen ID, name/variant, release and environment.
4. Deliberately type in What happened and Expected behavior. Toggle one off and another on. Add should replace references but preserve both inputs. Copy and independently read the clipboard; compare exact project/version/environment, screen name/variant/ID, reference IDs and text.
5. Switch screenshot, category, current environment and legacy version. All states are independently scoped. Return to the original and confirm its text and selected references are retained within the page session. Search a stable ID; choose its result, verify matching screen and selection without focus/scroll to input.
6. Perform the same using keyboard Tab, Enter and Space and representative touch. Verify no synthetic mouse-event workaround is needed: touch uses native button activation, not UA or device type. On a physical tablet/phone ensure no keyboard appears until directly tapping a field.
7. Check desktop, narrow mobile and landscape viewports. No clipped controls or horizontal overflow; screenshot and legend readable, enlarge/close works, Add and Copy adjacent and no obstruction. Record any viewport/input limitation honestly.
8. Test at least 20 selections in a dense real screen or unit fixture; no arbitrary cap or cross-screen aggregation. Check privacy/rights and environment gate provenance.
9. Capture exact verification receipt and release/manifest identity; no automatically sent feedback.

## Verified reference implementation
The earlier production-derived template was exercised in a managed desktop browser against a separately assembled generic illustrative guide with substituted manifest labels. Actual two-reference selection, separate outlines, explicit Add, typed fields, exact clipboard, current/legacy switching with scoped restoration and search navigation passed. The actual underlying reference implementation also demonstrated a visible Add click with unchanged page scroll, and its pure renderer test verified 25 selections. Physical touch/mobile-browser emulation was unavailable in this test harness: that remains a required acceptance gate where supported. No live app, account or publication is implied by the illustrative example.

### Current stable-catalog test receipt
The actual assembled generic fixture was served under a non-root subpath in a
managed browser. Verified HM000 whole-screen ordinal 0, hierarchy with the
Profile Panel and Play Panel preceding its heading/actions, direct screenshot
reverse selection of nested HM004, gold HM004/HM000 simultaneous leaders,
native Add/Copy and exact concise project/release/screen/reference content,
independent Canary/legacy selections with equal HM000 identity, and restored
typed Production fields on return. Ten new schema tests and 25-reference
renderer test pass. Current sample is illustrative only; no actual customer,
product release or real touch hardware is implied.

### Required hierarchy-scope regression
Capture placements can carry a visual hierarchy group (e.g. play/menu/nav),
which is not a persistent screen ID. Card legend click and Enter/Space must
always scope state to the actual enclosing screen ID; only search results
use their explicit resolved destination screen. The illustrated fixture
contains group metadata to test this distinction. Actual managed browser
click HM004, Enter HM002 and normal screenshot HM003 share one selection set,
enable Add, preserve screenshot/page position, and never focus a text field.

## Native scroll-state coverage
For each meaningful scrollable region in the actual interface, record viewport, clipping/occlusion, native scroll extent, and measured fully visible target bounds in the capture. Preserve immutable earlier capture records and the same semantic screen/element IDs. A release may declare captureViews: {screenId:[{id: captureId,label: "Top"},{id: captureId,label:"Scrolled lower"}]}; first view matches the normal capture map. Use separate real native viewport images, not stitched/altered geometry; collect enough overlapping positions for finite controls. For long repeating items use representative first/middle/last and state counts/limits. Active capture renders only verified full rectangles and solid lines; clicking a reference measured in another capture chooses that view. Retain selected semantic IDs and typed feedback across views, include active scroll state once in Add/Copy, no text focus or automatic page scroll. Test both directions, switch top/lower and ensure hidden outlines disappear/reappear. No private hostnames, account identifiers, browser chrome or credentials: inspect image content and scan raw files plus metadata before authorized public delivery.

### Verified v25 scroll-view sample
Actual assembled generic browser (not an application capture) selected the visible primary action, then a legend-only Practice action. The native static guide selected Scrolled lower, drew the measured solid outline, preserved both stable refs in Add, included the active scroll state, and re-selected Top without drawing the offscreen outline or focusing text. Eleven version-neutral schema tests, twelve legacy tests and renderer tests passed.

### Capture and release safeguards

Enumerate both horizontal and vertical native scroll regions. Preserve stable identities across actual capture views and show measured geometry only for the active view. If a composite and specific item share exact geometry, mark the composite hitTarget: false rather than making its child impossible to select from the image. Keep real intrinsic image dimensions in assetSizes and reserve the displayed frame before decode; test a delayed image response while switching between same-screen captures and confirm no outer layout/scroll movement. The independent guideVersion patch increments on every published game release or guide-only update. With Production, match its major/minor and reset guide patch to zero only when that Production prefix changes. Never reset on Canary-only advancement. Verify previous index gate.

### Full mode and complete list evidence

Use independent Full, Tablet, Mobile view modes in that exact order with Full default; Tablet and Mobile expose actual measured visible references, including precise clipped portions marked partial with Full continuation. Full pages have stable capture IDs and exact native image dimensions, one lazy-loaded active page with prev/next and selector. Enumerate the observed native list and ensure listCoverage references equals union of actual visible per-page references. No unverified active legend entry; documented missing modality-only controls and duplicate legacy aliases are explicit. Every unique measured target must be reverse-addressable when not completely covered by more specific children, and each selectable legend hover renders solid outline/line. Exact text Range fragments can use segments. Preserve each selected ref’s actual capture and page label when changing Full pages and adding/copying feedback. Include guide build version once. Keep public artifact within hosting limits, no unlicensed/private data, and verify delayed page image geometry plus native desktop mouse and tablet/mobile touch interaction; representative capture profile alone is not physical-device QA.

### Device ratio and metadata acceptance

Store capture viewport immutably at capture start; use separate element rectangle width/height in normalization. Compare the declared profile orientation and actual PNG IHDR dimensions to the capture viewport and assetSizes. Reject mismatches and any crop/stretch/fullPage substitution for active representative profiles. After ordinary image decode in an assembled browser verify actual rendered screenshot frame and image bounds each preserve intrinsic width/height ratio within CSS pixel rounding; no clipping or excess letterbox inside the annotation frame, no horizontal overflow, and reverse targets align. A valid PNG and a schema pass alone cannot prove layout. Run the included browser script against the served assembled guide using PLAYWRIGHT_MODULE and optional CHROMIUM_PATH; test each current profile and its deliberate square-frame, stretched-image, and wrong-viewport negatives.

Verify both native orientation selectors for projects supporting both, exact independently captured width/height and prior selected refs across orientation switches. Full has no orientation selector. A single-orientation project documents the absent alternative and must not draw it as fake rotated art. The illustrative fixture includes independently composed portrait SVG examples only, explicitly not native app evidence.

Example profile browser verification command (use your installed browser tooling, not an unapproved new install):

    PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core CHROMIUM_PATH=/absolute/path/to/chromium node scripts/test_profile_browser.mjs http://127.0.0.1:YOUR_PREVIEW_PORT/

Optional per-orientation pages begin with the primary record and expose the existing prev/next/select pager, not duplicate screen cards. Test page change with same-screen selected elements from both pages: only current measured targets can highlight, previous selections persist in Add/Copy with the exact page where selected. Search must select the actual matching page. Validate every native page geometry and declared orientation.

### Shared rendered physical scale acceptance (v1.3.5)

Run the separate real browser scale suite after native ratio verification:

    PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core CHROMIUM_PATH=/absolute/path/to/chromium node scripts/test_profile_scale_browser.mjs http://127.0.0.1:YOUR_PREVIEW_PORT/

At identical viewer viewport dimensions of 1366, 820 and 400 CSS widths, test both supported orientations of each device profile and every measured subpage. Compare all landscape/portrait page pairs: their displayed bounding rectangles must swap width and height within two CSS px, not just pass independent image ratio checks. The template shares one long-side fit constrained by container width and 76vh; a project may change the same cap for both rotations when justified. Test the actual annotation frame and drawn image, reverse pointer/touch target, selected leader/outline, and feedback page label. The browser suite deliberately forces independent portrait fit-to-width to confirm the guard rejects the old behavior. Full has no orientation control and is not subject to physical profile sizing; deliberately enlarged preview separately fits its own window.

### Singleton Chapter And Chrome QA

Assemble a disposable one-vs-two-category example: python3 scripts/assemble_navigation_fixture.py ./navigation-preview. Serve it locally, then run scripts/test_chapter_navigation_browser.mjs with the same approved browser module/executable environment as the profile test. Verify singleton nav is hidden in layout and accessibility tree (zero space), duplicate category heading and blurb absent, search results still labeled, conditional Clear Search and All Screens reset accessible, and both feedback fields accept actual sequential keyboard input after explicit Add (not just programmatic fill), Add does not focus an editor, repeated Add and remount preserve both drafts, native clipboard includes both descriptions and exact reference, and typed feedback restores after switching releases. Verify the active native page reference appears once; a disabled editor must not retain stale non-editable native state after enabling. Preserve important release policy or safety instructions once in its appropriate context, not redundant chapter copy. Generic chrome labels Title Case Every Word; do not recase exact app source names or IDs.

Release Notes acceptance: open Release Provenance; open Release Notes, compare exact complete build.note text, close using Close and Escape, verify focus restoration to triggering button. No normal inline duplicate note; explicit criticalWarning displays once in its primary meaningful context. Verify at desktop and mobile widths, switching releases updates modal content.

Structured releaseNotes: optional nonempty array of unique meaningful factual strings reviewed against the immutable original note. Render two or more as ul/li, one as plain paragraph; absent uses the unmodified legacy note paragraph. Verify exact items, real button appearance/focus, Escape/Close and no duplicate inline disclosure. Never auto-split sentences.

Review distinct facts/topics (including capabilities, scope, provenance, limitations and navigation) in addition to release changes; use bullets for multiple distinct groups, plain text for one coherent topic. Preserve original wording and context. Do not split logically linked qualifications just to increase bullet count.

### Independent Version Handoff And Transient States

Verify and hand off the guide separately from the actual app/build. Test the loaded guide version badge and actual captured app identity, including a guide-only patch with unchanged app version. In workflow examples use actual or clearly isolated synthetic states, not inferred worker activity. Test a transient confirmation notification's visible/faded states and stable geometry, including keyboard/touch recovery when available; never claim queued and acknowledged actions are interchangeable. A guide capture or handoff is not authorization to approve a project release.


## Complete Current-Release Acceptance

Assemble the local illustrative complete baseline + delta + isolated preview:

    python3 scripts/test_release_coverage.py
    python3 scripts/assemble_completeness_fixture.py example-complete
    python3 -m http.server 8765 --bind 127.0.0.1 --directory example-complete
    node scripts/test_completeness_browser.mjs http://127.0.0.1:8765/

Use the actual installed browser or set CHROMIUM_PATH/PLAYWRIGHT_MODULE as already
documented. This is synthetic renderer QA, not evidence of the real application.
For real releases validate and assemble against the prior full catalog/index,
inspect each designated environment's independent stable inventory and actual
native views. Verify the middle Full page search, exact ID/geometry/clipboard,
and ensure a partial QA preview is separate from Current and Legacy. Report
actual coverage and blockers rather than calling targeted evidence complete.
