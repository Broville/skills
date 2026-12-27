# UX-first acceptance gates

Use applicable questions before building and again on the rendered candidate. Record pass/fail/unverified/not applicable and one evidence pointer for relevant gates. An unresolved gate affecting the task blocks a verified completion claim.

| Gate | Observable evidence |
|---|---|
| Task and hierarchy | Complete intended flow from actual entry state; next action is visibly distinct from secondary actions. |
| Information economy / communicate once (preflight) | Every visible item supports orientation, decision, action, feedback or recovery. A heading, recognizable icon, button or selected option communicates its purpose once: no adjacent explanatory text, duplicated affordance, or selectable placeholder that merely restates it. Remove generic category headings, single-setting section titles, and non-actionable empty or inactive affordances when context is already clear; preserve necessary orientation, accessible names (visually hidden if appropriate), meaningful labels, instructions, and recovery. |
| Navigation / single destination | A heading and CTA that lead to the same destination can be one identifiable, focusable, accessible heading link/action. Test its actual destination via pointer/touch/keyboard; separate genuinely distinct destinations or commands. |
| Progressive disclosure | Compare the primary summary with the on-demand detail. Omit duplicated inline evidence when one clearly named disclosure contains the same material; verify keyboard/touch access, focus return, and preserved visible next action, safety/decision context and meaningful alerts. |
| Status economy / evidence | Normal availability or obvious state is not repeated needlessly. Exceptional, changed, actionable and necessary states are distinguishable without color alone. Verify actual queued, active, completed, failed and stale cases; intent and old/provisional data are not proof. |
| Discoverability | Icons have meaningful accessible names; unknown icons have useful visible labels; details work via touch and keyboard, not hover only. |
| Legibility and targets | Read actual display size; measure contrast/targets against relevant platform requirements. Check focus, disabled and pressed states. |
| Responsive layout | Inspect rendered desktop and phone/compact layouts when supported, long/localized text, reachable scrolling and controls, no clipping. |
| Action and feedback | Test major paths, response, recovery, back/cancel and preserved state. A consequential control names its target/scope and effect; clear accessible labels include icon-only actions, visible meaning when ambiguous. |
| Workflow truth / scoped controls (when applicable) | Verify actual state/evidence or explicit uncertainty; owner Attention is not another reviewer’s Waiting. Counts correspond to meaningful distinct items, not duplicate labels. A significant reversible shelf/exception uses the approved semantic color plus text; never claim a pause/resume until the appropriate acknowledgement is verified. |
| Noncritical notifications | Observe notification fade after the agreed interval (about 5 seconds by default) without geometry/layout jump. Keyboard focus/Undo and meaningful failure/recovery survive; no premature success text. |
| Reactive updates | Change actual source state in a controlled fixture or test backend; verify only affected data updates without requiring needless manual refresh. Keep focus, current selection, scroll position, open dialogs and unsaved input intact. Test stale/error recovery and no false active/completed claims. |
| Time-critical scene | Busy-state capture verifies no blocked character, controls, hazards, meter or decisive feedback. |
| System fit | Existing visual language and mechanics preserved; unnecessary ornament/dependencies absent. Comparable heading, title, subtitle, button and label roles follow the approved convention; absent another approved style, capitalize every word, including short connecting words (or use intentional all-caps). Exact brand names, acronyms, identifiers, prose and source/user data are unchanged. |
| Cross-channel decision (when applicable) | Compact next-decision panel shows necessary context and action; full evidence is reachable by keyboard/touch through a named control. Copy the reference, resolve it to the exact candidate and gate, and verify a later candidate cannot inherit that scope or approval merely by reusing the reference. |
| Markdown evidence (when applicable) | Real issue/draft/PR/comment source renders once as semantic Markdown; exact source/digest and approval identity unchanged. Raw HTML/dangerous links inert; no automatic remote image requests. Narrow viewport has no global overflow; full evidence and Copy Original accessible. See [safe review evidence rendering](review-markdown.md). |
| Actionable non-approval response | Actual question before choices, recommendation not selected, submit blocked until explicit valid choice (or nonblank labeled free text); legacy text unchanged, no fabricated controls, exact immutable recorded response never advances an approval gate. Details secondary, passive reassurance badges removed only if redundant; actual access checks unchanged. Test keyboard/touch/desktop/tablet/mobile. |
| Development Field Guide | Current per-view captures and environment/build tags match real release; stable external legends, search and feedback context resolve correctly. |

### Short evidence record

- Task/constraint; concept or implementation:
- Actual rendered viewports/input modes:
- Main action and edge case exercised:
- Field Guide environment/build and screen/element:
- Remaining failed/unverified gates:
- Before/after capture or clip:

If a visual check cannot run, report design/source findings without representing them as a visual pass.
