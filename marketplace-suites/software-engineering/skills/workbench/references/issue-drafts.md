# Actionable GitHub Issue Drafts

For GitHub-backed intake follow [Duplicate Issue Preflight](duplicate-issue-preflight.md) before drafting and repeat it before provider creation. Reuse the existing matching issue; never infer absence from missing search results. Use only sections relevant to the scale of the request. For verified #123-compatible instances, natural chat/voice or global Request Issue is an explicit immutable owner intake and agent notes are implementation context, not note-to-issue authority. Follow [Natural Intake, Agent Notes And Review History](capture-notes-review-history.md). Saved-note conversion applies only to an independently verified older compatible contract, using its exact retained ID, current text and project association. Preserve the original owner intake; distinguish observed facts from requirements and unresolved questions. Title the action, not a vague topic. Include exactly one **Acceptance Criteria** section with independently testable tasks. Link only authorized source, mockups or evidence. Never include private data or credentials; privately attach evidence if required. Approve the exact draft revision before provider creation. If Changes Requested, revise the exact non-adoption draft through the supported Issue Library or scoped agent revision path; Activity history is read-only and the new pending revision appears in Review Studio; use in-place detail navigation where supported, not automatic tab switching. Follow [Plain-English Owner Reviews](owner-facing-reviews.md) for the owner-facing Summary, What To Test and Important Limitations with full separate technical scope; use the actual supported `ownerSummary` or explicit Markdown fallback.

For substantial scope, use [Agent-Owned Specification And Test Evidence](delivery-practice.md): objective, executable repo commands, existing code/project conventions, test strategy, boundaries, assumptions, concrete independently measurable criteria. Material changes require the ordinary exact draft revision; planning and evidence between gates are agent-owned.

## Template

```markdown
# <Action-oriented title>

## Summary
<Plain-English desired outcome, why it matters, and what draft approval means.>

## What To Test
- <Concrete action and expected visible outcome.>

## Limitations
<Real unknowns or constraints, or omit if none.>

## Goal
<Full implementation objective, dependencies and preserved behavior.>

## Current Behavior
<Verified baseline or explicit unknown; for a bug, include environment,
reproduction steps, actual result and expected result.>

## Required Behavior
<Specific user-facing workflow or technical invariant; include relevant
constraints, exclusions, preserved behavior, security/accessibility, sequencing
and rollback implications.>

## References
<Authorized mockups, issue dependencies or source/evidence links, if needed.>

## Acceptance Criteria
- [ ] <Observable result with a concrete test and expected outcome.>
- [ ] <Relevant invariant, regression protection or deployment evidence.>
```

## Examples

### Feature: Open Project Details In A Dialog

**Goal:** Access controls without expanding the project list.

**Current Behavior:** Selecting a fictional project's row expands inline details.

**Required Behavior:** Open a dismissible dialog with existing controls, preserve list scroll and selection; keep keyboard focus within the dialog and restore it on close.

**Acceptance Criteria**
- [ ] Select a project; the dialog opens over the unchanged project list.
- [ ] Close by keyboard or close control; scroll and focus return to the selected row.

### Bug: Keep An Unsaved Draft During Refresh

**Goal:** Preserve draft text while an unrelated record updates.

**Current Behavior:** In a synthetic browser fixture, type into the draft field, then simulate an unrelated refresh; text is cleared. Expected: draft text remains.

**Required Behavior:** Refresh only changing records without overwriting local unsaved edits; continue rejecting actual stale draft approvals.

**Acceptance Criteria**
- [ ] The synthetic refresh preserves unsaved input; actual stale revision approval is still rejected.

### Documentation: Document Verified Deployment Readback

**Goal:** Let a new operator confirm the release rather than merely report build success.

**Current Behavior:** Existing example ends at artifact build output; live proof is absent.

**Required Behavior:** Add explicit source-revision and health readback commands with expected results, no change to application code or credentials.

**Acceptance Criteria**
- [ ] Follow the revised procedure on an authorized test fixture and verify source revision and health match; list any unverified step.
