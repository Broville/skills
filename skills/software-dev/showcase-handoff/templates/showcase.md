# Showcase Template

Fill from verified evidence; never send placeholder brackets. A heading identifies Project And Version without redundant copy. Repeat this section independently for each deliverable (including an independently versioned Field Guide). Do not paste a shared URL under mismatched versions.

## Verified Showcase

**{{project}} · {{deliverable}} {{version}}**

Open: [{{link_label}}]({{verified_direct_url}})

Changes
- {{specific_change}}
- {{additional_change_if_any}}

What To Test
1. {{specific_action_and_expected_result}}
2. {{second_step_if_useful}}

Issue: {{verified_issue_link}}
PR: {{verified_designated_pr_link}} · Head {{exact_head}} · Base {{verified_base_ref}}
Checks: {{actual_check_summary_and_reference}}
Attachments: {{relevant_native_screenshots_or_exact_accessible_diff}}

Decision Reference: {{exact_candidate_gate_reference_if_needed}}

Approval Scope: {{explicit_gate_effect_if_approval_requested}}

Status: {{material_limitation_if_any}}

## Fill Rules

- Use exact verified access. For a file, attach the actual authorized artifact or use the exact verified recipient-accessible file link; never use a private local path. Replace Open with the attachment label if needed. In plain-text channels, use a bare URL.
- For a GitHub issue Showcase, include the actual verified issue, one designated PR/head/base, applicable checks and relevant native attachments. For a non-PR task, omit absent optional items rather than inventing them. PM Testing begins only when the usable verified handoff is delivered. No separate routine Canary approval.
- Keep only applicable change/test rows. Omit Decision Reference, Approval Scope and Status entirely if not needed. If accepting the exact candidate also authorizes its normal PR merge under the project policy, say that clearly; do not imply Production approval. Never label mere review as approval. Distinguish actual version and environment in the heading or Open label when material.
- This is a **verified target handoff**, not a claim that the handoff itself is delivered yet. After the send tool succeeds, record delivery and Ready/100% status. Do not insert an unsupported Ready label in the message.
- If actual access, version or primary path is not verified, do not use the verified showcase. Give a short pending status with the exact blocker, and no guessed/wrong version link. An explicit progress-only question gets only `N%` if measurable, not this template.
- An independent PM testing/acceptance or release gate may still be pending after a showcase handoff is Ready. A changed backend with identical delivered binary must state the exact environment and superseding test instructions, not an invented new binary. State that if it matters; do not claim the user's approval or merge/deployment authority.
