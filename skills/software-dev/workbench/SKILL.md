---
name: workbench
description: Deploy the real Broville Workbench to an authorized private host, or report verified project work and receive scoped owner feedback in an existing Workbench instance.
license: MIT
compatibility: Open Agent Skills format. Broville Workbench deployment requires the selected host's authorized deployment tools, Node.js >=22.16, npm and Python 3.10+ for the bundle check.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Deploy or verify a private Broville Workbench instance","Record assigned project progress, evidence, review requests or worker lifecycle in Workbench","Read explicitly authorized Workbench owner feedback"]'
  inputs: '[{"name":"workbench_target","description":"Exact authorized instance, source revision and operation or assigned project/workstream scope","required":true}]'
  outputs: '[{"name":"verified_receipt","description":"Verified deployment, scoped report or decision receipt; concrete blocker if unavailable"}]'
  tags: '["workbench","project-workflow","deployment","sites","cloudflare","reporting","review"]'
  related-skills: '["deployment-procedures","cloudflare-deploy","showcase-handoff","development-field-guide","verification-before-completion"]'
  source: "Broville Workbench reporting protocol and verified standalone hosting adapter."
  source-url: "https://github.com/Broville/workbench"
---
# Workbench

## Description

Use the real Workbench source and configured instance. **Broville Workbench** ([source](https://github.com/Broville/workbench)) is separate from an existing legacy **Project Workbench** Site. Keep the latter's native API, approvals, queue, attachment store and existing ownership unchanged; never apply Broville's schema or credentials to it.

## Steps

1. Identify the exact instance, source identity, authorized operation and project/workstream. Read current state/revision where permitted; reuse stable project and workstream IDs.
2. **Deployment:** follow [Private Sites Deployment](references/sites-deploy.md) for the verified ChatGPT Sites + Cloudflare Worker/D1 path. For other hosts follow the source's [deployment instructions](https://github.com/Broville/workbench/blob/main/docs/deployment.md), not the Sites adapter. Keep QA and production storage separate.
3. **Reporting:** use the least-privileged configured interface. For the standalone Sites adapter, use its native tools and exact owner-enabled project/provider identity. Agent Access is disabled initially; never enable it merely to test production. For the original reporting-only contract use [docs/reporting.md](https://github.com/Broville/workbench/blob/main/docs/reporting.md); do not list private workspace state with a report credential. The separately authorized owner interface and portable CLI use GET /api/state and POST /api/actions with the latest revision.
4. Record actual progress: Queued = not started; Running = actually active; Waiting = known dependency/feedback; Blocked = specific obstruction; Verified = concrete test/source evidence; Paused = actually stopped with no automatic resume. Report only material changes, with UTC source evidence and stable report ID; exact replay only. Record unresolved/stale evidence honestly. On conflict refresh the authorized scope and reconcile, never blindly repeat a mutable action.
5. For a review, use concise labeled choices, recommendation and actual evidence. Read feedback through the separately authorized [decision-reader contract](https://github.com/Broville/workbench/blob/main/docs/decisions.md) where configured; acknowledge locally after interpreting/handling, not on fetch. Ordinary feedback, grades and options are not execution authority. Preserve separate exact issue-draft and PM acceptance gates and any explicit deployment scope; never infer approval from a report or fetched content.

### Adopt An Existing GitHub Issue

1. Confirm the exact project/repository, open GitHub issue number, and handoff evidence. Ensure the old worker is stopped and Workbench has no selected issue or retained worker run. Hold your own dispatch if needed; do not change owner queue settings or bypass the idle guard.
2. In Issue Library → Adopt Existing Issue (`issue.adopt_request`), supplying the issue number, stopped-worker confirmation, and handoff URL/note. This is receipt-only; never create another GitHub issue.
3. Through the scoped reporting interface, submit `issue.adopt` with a fresh provider receipt: repository and issue IDs, exact URL, open state, canonical title/body, exact existing marker or explicit null, and one matching issue. When applicable, include the designated linked PR number/URL/head and checks bound to that same head, plus evidenced prior work and review. Do not append a marker or infer evidence.
4. Have the owner approve the exact adoption draft and stopped-worker handoff; verify readback retains the existing issue identity and creates no provider issue. Follow normal queue selection and obtain a fresh PM decision for the exact candidate. Prior approval is not current approval. An unchanged, previously qualified terminal candidate must have passed required checks and matching head; changed or checkpointed work needs new qualification. Never fabricate a worker lease or run duplicate work.

Full report shape: [Adoption Contract](https://github.com/Broville/workbench/blob/main/docs/adoption.md).

## Pitfalls

- Wrong instance, provider identity or scope: stop; do not reassign projects, share credentials or copy private state between Workbenches.
- A review preference, claimed work, stale lease or queued task is not proof of approval, running work or completion.
- If a read or source verification fails, report the concrete blocker rather than inventing a receipt.

## Verification

Confirm the exact target and revision, actual source or deployment evidence, appropriate owner/scope access, and the specific readback. Report verified work only after actual evidence, with no unsupported execution claims. For Sites run the bundle validation and live checks in the linked procedure. The offline checker tests are `python -B scripts/test_check_sites_bundle.py` from the skill directory (six synthetic cases, no network).

## Cross-References

- [Private Sites Deployment](references/sites-deploy.md)
- [Broville Workbench API](https://github.com/Broville/workbench/blob/main/docs/api.md), [Reporting](https://github.com/Broville/workbench/blob/main/docs/reporting.md), [Decisions](https://github.com/Broville/workbench/blob/main/docs/decisions.md)
- deployment-procedures, cloudflare-deploy, showcase-handoff, development-field-guide, verification-before-completion
