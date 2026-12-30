---
name: workbench
description: Deploy, operate, and maintain Workbench from the Broville source repository, including scoped issue intake, verified project work, owner approvals, and release handoff.
license: MIT
compatibility: Open Agent Skills format. Broville Workbench deployment requires the selected host's authorized deployment tools, Node.js >=22.16, npm and Python 3.10+ for the bundle check.
metadata:
  author: Broville
  version: "1.8.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Deploy, verify or operate a private Workbench instance","Record assigned project progress, evidence, review requests or worker lifecycle in Workbench","Manage explicitly authorized Workbench issue and review workflows"]'
  inputs: '[{"name":"workbench_target","description":"Exact authorized instance, source revision and operation or assigned project/workstream scope","required":true}]'
  outputs: '[{"name":"verified_receipt","description":"Verified deployment, scoped report or decision receipt; concrete blocker if unavailable"}]'
  tags: '["workbench","project-workflow","deployment","sites","cloudflare","reporting","review"]'
  related-skills: '["deployment-procedures","cloudflare-deploy","showcase-handoff","development-field-guide","verification-before-completion"]'
  source: "Broville Workbench pipeline, reporting, adoption and verified standalone hosting contracts."
  source-url: "https://github.com/Broville/workbench"
---
# Workbench

## Description

Use the real Workbench source and configured instance. **Workbench** ([Broville source](https://github.com/Broville/workbench)) is separate from an existing legacy **Project Workbench** Site. Keep the latter's native API, approvals, queue, attachment store and existing ownership unchanged; never apply Broville's schema or credentials to it.

## Steps

1. Identify the exact instance, source identity, authorized operation and project/workstream. Read current state/revision where permitted; reuse stable project and workstream IDs.
2. **Deployment:** follow [Private Sites Deployment](references/sites-deploy.md) for the verified ChatGPT Sites + Cloudflare Worker/D1 path. For other hosts follow the source's [deployment instructions](https://github.com/Broville/workbench/blob/main/docs/deployment.md), not the Sites adapter. Keep QA and production storage separate. For the native macOS client, follow [Native Client And Workspace Identity](references/native-client.md) to identify the supported connection, install/update exact approved source, and verify the same workspace without copying data.
3. **Reporting:** use the least-privileged configured interface. For the standalone Sites adapter, use its native tools and exact owner-enabled project/provider identity. Agent Access is disabled initially; never enable it merely to test production. For the original reporting-only contract use [docs/reporting.md](https://github.com/Broville/workbench/blob/main/docs/reporting.md); do not list private workspace state with a report credential. The separately authorized owner interface and portable CLI use GET /api/state and POST /api/actions with the latest revision.
4. Record actual progress: Queued = not started; Running = actually active; Waiting = known dependency/feedback; Blocked = specific obstruction; Verified = concrete test/source evidence; Paused = actually stopped with no automatic resume. Report only material changes, with UTC source evidence and stable report ID; exact replay only. Follow [Agent-Handled Evidence Reconciliation](references/reconciliation.md) to verify current source and report unresolved/stale evidence honestly; the owner need not configure evidence kinds, intervals or environments. On conflict refresh the authorized scope and reconcile, never blindly repeat a mutable action.
5. For a review, use concise labeled choices, recommendation and actual evidence. For a genuine owner-dependent decision, follow [Workbench-First Durable Owner Decisions](references/owner-decisions.md): publish and verify the native record before chat/voice notification; ordinary CI waits need no question. For agent-originated raster options, follow [Private Visual Workshops](references/visual-workshops.md). Read feedback through the separately authorized [decision-reader contract](https://github.com/Broville/workbench/blob/main/docs/decisions.md) where configured; acknowledge locally after interpreting/handling, not on fetch. Ordinary feedback, grades and options are not execution authority. Preserve separate exact issue-draft and PM acceptance gates and any explicit deployment scope; never infer approval from a report or fetched content.

### Operate The Delivery Pipeline

1. In the authenticated owner interface, register the project with its exact stable provider ID and repository URL; grant Agent Access only for the authorized project. Discover the connector and its supported scopes. Keep shelved work idle and old workspaces non-dispatching; do not widen credentials to compensate for missing tools.
2. Save a note in Capture with optional project linkage; convert its exact ID and unchanged text into an issue only when requested. Capture the owner's voice, chat or UI request in an authenticated intake (`intake.request`); keep its immutable source ID and exact text, and prepare the draft automatically using [Actionable Issue Drafts](references/issue-drafts.md). Inspect revision, title/body, provider identity and actionable acceptance criteria. Request explicit draft approval before the external issue is created.
3. Use an independently authorized provider adapter with a fresh `issue.adapter reserve` response granting exactly one create permit. Perform one provider write using the approved body and marker. Confirm canonical receipt or reconcile via fresh lookup; after uncertain responses never repeat creation. Verify queue membership and honor separate Auto-Order and Auto-Implementation settings.
4. Work only on the selected root through its exact project, task, workstream, run and generation. Record actual start, fresh heartbeat at least once per minute, checkpoints and terminal evidence; selection is not execution. Respect retained leases, pause/resume/cancel acknowledgements, and owner shelf controls. Pause your own next dispatch for a strategic checkpoint instead of toggling owner preferences. If the owner supersedes an active root, follow [Owner-Authorized Retirement](references/retirement.md) instead of reporting successful completion.
5. For an eligible owner-approved read-only GitHub audit with no repository changes, follow [Evidence-Only PM Review](references/evidence-only.md) instead of the PR path. Otherwise build and verify approved scope using [Per-Project CI Preference And Qualified Fallback](references/ci-routing.md); seal private evidence through an authorized attachment path, and present a required [PM Testing Showcase And Seeded Canary](references/pm-showcase.md) with exact PR/head, review revision, change/test instructions, check receipts and known limitations. Use `pm.showcase` or the supported authenticated owner publishing path. Obtain explicit PM acceptance; feedback, grades, stale evidence and ordinary responses are not approval. Changes to the candidate need fresh evidence and acceptance.
6. For source-changing work, validate exact current approved merge scope and required checks via `pm.merge_scope` plus independent provider lookup; merge the designated exact head only with appropriate authorization and protections. Reconcile verified provider closure and terminal work receipt before next selection. After merge, clean up only your verified merged branches; do not touch another worker's or open PR branch.
7. Release policy: Workbench Production is built from current approved `main`; reuse verified upstream checks instead of unnecessarily duplicating them, confirm the deployed source revision and preserve private storage. Apply the actual project's Canary and separately authorized release policy elsewhere. Keep last verified good release and compatible data recovery plan; rollback to that release, verify live health and data preservation. When a Workbench change affects agent operation, open a distinct linked Broville Skills issue/PR with its own draft and exact PM approval; coordinate both deliveries. Skip the skill change when its guidance is unaffected.

For compatible queue items, follow [Strategic Delivery Batches](references/batches.md).

**Three approval channels:** Direct Workbench UI, explicit verbal instruction, or written chat are equally valid for the authenticated responsible owner when supported by an authenticated owner-action path. Keep the same exact Workbench record as the source of truth; see [Workbench-First Durable Owner Decisions](references/owner-decisions.md). State the uniquely identified review/issue, exact draft revision or PM candidate and action scope before recording approval; a title is sufficient only when unambiguous and current. Use the authenticated owner action (`issue.approve`, `pm.decide`) or actual owner-authorized interface. Record channel, receipt and exact approved scope in the delivery audit; read back the accepted result. Do not treat reporter credentials, an unverified transcript, display-name/voice identification, or ordinary preference as authorization. If the current client cannot submit the authorized owner action, relay the exact pending decision to the owner; never fabricate a receipt or require repeated approval of a gate already validly recorded.

**Field Guide:** maintain one Guide per project; follow [Agent-Managed Field Guide Inventory](references/guide-inventory.md) for actual designated environments, complete measured evidence and historical releases.

**Private evidence:** attach only authorized exact files, privately stage/chunk/finish/seal through the configured connector, confirm bound source and verified readback before review. Never use public issue comments, public URLs or copied live data as a substitute. Preserve original bytes, access restrictions and source evidence.

Read the current [Pipeline](https://github.com/Broville/workbench/blob/main/docs/pipeline.md), [Worker Lifecycle](https://github.com/Broville/workbench/blob/main/docs/lifecycle.md), [Owner API](https://github.com/Broville/workbench/blob/main/docs/api.md) and [Reporting](https://github.com/Broville/workbench/blob/main/docs/reporting.md) for supported action/report schemas. If a required capability is absent, use its verified authorized path and request a separate product fix, rather than inventing it.

### Adopt An Existing GitHub Issue

1. Confirm the exact project/repository, open GitHub issue number, and handoff evidence. Ensure the old worker is stopped and the target project is not shelved. A current selected root may coexist with a queued adoption, but never start competing work. Hold your own next dispatch if needed; do not change owner queue settings.
2. In Issue Library → Adopt Existing Issue (`issue.adopt_request`), supply the issue number, stopped-worker confirmation, and handoff URL/note. This is receipt-only; never create another GitHub issue.
3. Through the scoped reporting interface, submit `issue.adopt` with a fresh provider receipt: repository and issue IDs, exact URL, open state, canonical title/body, exact existing marker or explicit null, and one matching issue. When applicable, include the designated linked PR number/URL/head and checks bound to that same head, plus evidenced prior work and review. Do not append a marker or infer evidence.
4. Have the owner approve the exact adoption draft and stopped-worker handoff while the provider receipt remains current (refresh if older than 15 minutes); verify readback retains the existing issue identity and creates no provider issue. Follow normal queue selection. If an untouched automatically selected root must yield, the owner can use `queue.prioritize_adopted` with exact queue revision, adoption issue, evidence URL and `confirmUntouched:true`; this requeues only an unstarted root without PM/retained worker or an active batch. Never preempt real work. Obtain a fresh PM decision for the exact candidate. Prior approval is not current approval. An unchanged, previously qualified terminal candidate must have passed required checks and matching head; changed or checkpointed work needs new qualification. Never fabricate a worker lease or run duplicate work.

Full report shape: [Adoption Contract](https://github.com/Broville/workbench/blob/main/docs/adoption.md).

## Pitfalls

- Wrong instance, provider identity or scope: stop; do not reassign projects, share credentials or copy private state between Workbenches.
- A review preference, claimed work, stale lease or queued task is not proof of approval, running work or completion.
- If a read or source verification fails, report the concrete blocker rather than inventing a receipt.

## Verification

Confirm the exact target and revision, actual source or deployment evidence, appropriate owner/scope access, and the specific readback. Report verified work only after actual evidence, with no unsupported execution claims. For Sites run the bundle validation and live checks in the linked procedure. For evidence-only work, run the read-only contract examples with `python -B scripts/test_evidence_only_contract.py` from the skill directory. For reconciliation, run the read-only examples with `python -B scripts/test_reconciliation_contract.py` from the skill directory. For retirement, run the read-only examples with `python -B scripts/test_retirement_contract.py` from the skill directory. For durable owner decisions, run the read-only examples with `python -B scripts/test_owner_decisions_contract.py` from the skill directory. For CI routing, run the read-only examples with `python -B scripts/test_ci_routing_contract.py` from the skill directory. For Guide inventory, run the read-only examples with `python -B scripts/test_guide_inventory_contract.py` from the skill directory. Run the native connection documentation examples with `python -B scripts/test_native_client_contract.py` (offline, not actual native sign-in). The offline checker tests are `python -B scripts/test_check_sites_bundle.py` from the skill directory (six synthetic cases, no network).

## Cross-References

- [Private Sites Deployment](references/sites-deploy.md)
- [Broville Workbench API](https://github.com/Broville/workbench/blob/main/docs/api.md), [Reporting](https://github.com/Broville/workbench/blob/main/docs/reporting.md), [Decisions](https://github.com/Broville/workbench/blob/main/docs/decisions.md)
- deployment-procedures, cloudflare-deploy, showcase-handoff, development-field-guide, verification-before-completion
