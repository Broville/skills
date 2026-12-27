---
name: ux-first-design
description: "Design or refine a product interface around actual user tasks, minimize redundant information and controls, and maintain a shared Development Field Guide grounded in real visual evidence. Use for user-visible screens, menus, HUDs, dashboards, flows, and release review."
license: MIT
compatibility: "Open Agent Skills format. Requires access to existing product context and relevant rendering/testing tools for verified implementation claims."
metadata:
  author: Broville
  version: "0.1.8"
  platforms: '["linux","macos","windows"]'
  triggers: '["Design or change a user-facing screen, menu, dashboard or HUD","Reduce UX friction or information clutter","Prepare user-visible work or a release for review using a Development Field Guide"]'
  inputs: '[{"name":"user_task","description":"Desired user outcome, constraints and product context","required":true},{"name":"existing_ui","description":"Existing UI, product design system and Field Guide if available","required":false}]'
  outputs: '[{"name":"ui_result","description":"Scoped design or implemented change with acceptance evidence and unresolved trade-offs"},{"name":"field_guide","description":"Current visual reference or an honest blocked verification status"}]'
  tags: '["ux","interaction","design","accessibility","game-ui","review","field-guide"]'
  related-skills: '["design-taste-frontend","impeccable","animate","review-animations","adversarial-ux-test","web-accessibility","design-system-engineering","verification-before-completion","development-field-guide","showcase-handoff"]'
  source: "Original Broville workflow draft informed by iterative product playtesting."
---

# UX-first design

## Description

Start with what the person is trying to do, not what the screen can display. Deliver the simplest interface that supports the task, including essential information, unusual states and reliable input. Fewer words do not automatically make better UX. Establish and maintain a Development Field Guide as the shared visual language between product direction and implementation.

This skill governs task hierarchy and usability. Use taste skills for aesthetic direction, motion skills for animation craft, and QA skills for broader defect discovery. Follow the user's brief and project conventions.

## Steps

1. **Understand the moment.** Inspect the current interface, project rules, styles, and Field Guide. Identify the task, primary action, supported input modes and consequential states (loading, error, confirm, active run). Write one internal acceptance sentence: “A user can [action] while [constraint], without losing [essential information].” Inspect a real before-state where available.
2. **Give every element a job. Communicate purpose once.** Do not add visible copy, duplicate icons or a selectable placeholder that merely restates an obvious heading, control, button label, or selected option. Remove generic category labels or section headings when the entity or single setting already identifies the context. Omit absent/inactive affordances or empty-state copy when they provide no useful action or context; keep explanations and recovery when an unavailable feature affects the task. Keep accessible names (visually hidden if appropriate), distinct actions, meaningful instructions and ambiguous/critical labels. Keep information needed to act, understand consequences, or recover. Move occasional details into accessible disclosure. If an inline detail body duplicates the exact evidence already available in a modal or popover, omit the duplicate body and retain one clearly named, touch/keyboard-accessible disclosure. Keep the primary summary's essential next action, decision/safety context and meaningful alerts visible without requiring extra interaction. Merge duplicate controls that do the same thing; make a card itself actionable if there is no distinct action. A heading can itself be the accessible link or button when it opens exactly the same destination as a repeated CTA; preserve heading structure, recognizable interaction and meaningful names. Do not repeat routine availability or an obvious normal state across cards. Prefer visible exceptional, changed, actionable or decision-relevant states; keep a meaningful durable status when its absence could mislead. Keep visible labels for unfamiliar, critical or ambiguous icons. Recognizable icons need accessible names and usable hover/focus/touch explanation where necessary. Never hide a warning, current state, value or recovery route simply to reduce text.
3. **Make the next action obvious.** Emphasize the primary action by placement, contrast, size and spacing. Group related content, use existing design tokens and components. Apply the project's approved casing convention consistently within each equivalent heading/control/label role. When no different approved convention exists, capitalize the first letter of every word (including short connecting words) in visual headings, titles, subtitles, buttons and labels, unless an intentional all-caps style is used. Preserve exact brand/proper names, acronyms, identifiers, code, prose and user/source data; never apply a blanket transformation. Avoid nested ornamental cards, needless borders, redundant headings and competing primary buttons. Prefer approved raster artwork or real 3D for new pictorial assets unless vectors are requested or required by the project; established UI icon primitives and native controls remain appropriate. Avoid drawing new illustrative SVG substitutes by default.
4. **Protect the interaction.** Keep alerts, overlays, tooltips, timers and input hints from hiding essential content or obstructing time-critical actions. Adapt hints to intentional modality where supported. Preserve alternative access, focus, target sizes and meaningful status cues. For consequential actions, communicate which item or scope will change and its effect; name icon-only controls accessibly and visibly clarify ambiguous or destructive actions. Use automatic selective refresh when the project supports it: update only changed data, preserve focus, scroll, selections and open dialogs, and avoid silently replacing in-progress input. Use manual retry/refresh when genuinely necessary or when stale data needs explicit recovery. Do not change gameplay mechanics, data or dependencies purely to simplify appearance. Noncritical confirmation notices may fade after about five seconds without shifting surrounding layout; keep Undo and other actionable/focused feedback accessible, pause or extend dismissal appropriately, and retain important failures/recovery. For evidence-driven workflows and reversible pause/resume controls, apply the [workflow acceptance detail](references/workflow-review.md) rather than guessing process state.
5. **Render, inspect, repair.** Use normal project preview/test commands in an approved environment. Capture and actually inspect relevant desktop and phone/tablet sizes, compact layouts, and input modes. Exercise the intended task, secondary actions, focus/back/escape, long text, critical states and a high-density scenario when relevant. Measure rendered targets/contrast using platform requirements where possible. Fix clear in-scope issues before presenting; do not iterate indefinitely on taste. Use [acceptance gates](references/review-checklist.md).
6. **Update the Development Field Guide.** Every user-visible UI/game/project change and release needs the corresponding actual visual reference, including environment and backend changes that alter the visible experience. Load the companion skill development-field-guide. If it is unavailable, use the existing guide or establish a minimal local actual screenshot reference before review; record build/environment, stable screen/element IDs and copyable feedback context. Keep current Canary and Production distinct from legacy; never fabricate a capture, claim a blocked guide update, or change hosting/access permissions.
7. **Present evidence, not claims.** State what changed, what was truly exercised, and what remains unverified. Separate a user's requested or queued action, last-known state, current observed activity, verified completion and failure; never label work active or complete merely because stale data or an intent suggests it. If freshness is uncertain, say so at the relevant decision point. Where a decision or approval crosses channels, show a compact next-decision summary with one named access point to full evidence and a human-readable, copyable reference bound to the exact candidate/version and decision gate. A new candidate needs a new reference; the reference identifies scope, not approval itself, and must not expose private data. Use the companion showcase-handoff procedure for review-ready deliverables and exact delivered version links when present. Being ready for PM testing is not the same as PM acceptance or release. Use exact Field Guide references from the real implementation; screenshots and motion clips are evidence, not proof of user-study results. If only a concept was requested, label it as such and distinguish it from actual captured UI. Ask about subjective alternatives only when material decisions need the product owner.

## Pitfalls

- Removing labels blindly creates mystery icons; hover-only disclosure excludes touch and keyboard users.
- Redundant buttons and info icons are removable only when they convey no separate function or necessary affordance; title actions must not turn distinct commands into indistinguishable links.
- Repeated status pills add noise; removing a meaningful waiting, blocked or stale state can mislead. Polling or live updates that reset the task, close a dialog or steal focus are not improvements.
- Attractive static mockups do not prove responsiveness, target hit areas, contrast, interactions or working production.
- Use applicable platform requirements rather than treating web CSS pixels as universal native/game units.
- Avoid new components, toggles, animation or design debates for every small repair. Preserve scope and project behavior.
- Do not let an obsolete guide or environment mismatch become the source of current feedback.

## Verification

A verified completion claim requires actual task completion, understandable hierarchy/cues, no essential overlap/clipping at tested sizes/states, preserved controls, scoped actions, truthful status and accessibility, state-preserving updates where applicable, and a current Field Guide for the affected release/view. Compare before/after when available. Run the project's normal checks and git diff --check for code changes. Mark missing checks and guide updates unverified, not passed. Use [test fixtures](references/test-fixtures.md) for hypothetical rehearsal; these are not product test results.

## Cross-References

- development-field-guide: companion for actual captured views, versioned legends and feedback workflow.
- showcase-handoff: concise exact delivery and review communication; PM acceptance and release remain separate.
- design-taste-frontend and impeccable: aesthetic identity/polish.
- animate and review-animations: purposeful motion and its review.
- web-accessibility and design-system-engineering: platform requirements and component systems.
- adversarial-ux-test and verification-before-completion: deeper discovery and acceptance evidence.
