# Private Broville Workbench on ChatGPT Sites

Use this sequence in the authorized checkout. Do not deploy a demo or the legacy Project Workbench adapter. The actual standalone Worker uses the shared Workbench UI, reducers, protected API and dedicated D1 storage.

1. **Preflight.** Resolve the exact approved Broville/workbench commit/tree and existing Site ID (or register a new private Site if explicitly requested). Confirm Sites supports a Worker/D1 binding and Site MCP. Verify owner-only access and whether the target already holds data. For a new workspace use a fresh D1 binding; for an update retain the exact binding and prior version. No data import, project reassignment or overlapping dispatch by default.
2. **Configure in the private Site checkout.** Use the supported Sites source workflow to open the right repository. Copy the exact reviewed Workbench source; do not publish private deployment config to public GitHub. Set `.openai/hosting.json` to `{"project_id":"<actual-site-id>","d1":"DB","capabilities":["mcp"]}`; set `.openai/workbench-site.json` to `{"ownerEmail":"owner@example.test","sourceCommit":"<exact-40-hex-commit>"}` with the real authorized owner and source, in private source only. Keep native environment and credential handling separate; never spoof platform-authenticated identity headers.
3. **Build and package.** From the source checkout:
   ```sh
   npm ci --ignore-scripts
   npm test
   node scripts/build-sites.mjs
   ```
   Confirm the real Worker at `dist/server/index.js`, matching hosting manifest, source-root `drizzle/0000_workbench.sql` and `drizzle/meta/_journal.json`. Preserve prior applied migrations; append new ordered entries as needed. Use the host's supported Sites source helper to package the exact source and deployable archive. It must copy the root migration sidecar, including journal, under `dist/.openai/drizzle/` (the additional `dist/drizzle/` build copy is not sufficient). From the installed skill run:
   ```sh
   python scripts/check_sites_bundle.py --source <private-checkout> --archive <deployable-tar> --site-id <actual-site-id>
   ```
   This reports the artifact/Worker SHA-256 and verifies source/packaged migration parity and baseline schema declarations. It does not verify live D1.
4. **Isolated QA first.** In a separate owner-private Site with its own D1 and fictional project only, publish the exact candidate through the supported Sites workflow. Sign in as the owner; check the actual UI, durable project creation, reload and republish the same saved QA version; approved fictional local Request Issue remains in Managed Queue, and supported private attachment upload/download (e.g. progressive JPEG with sealed Verified Original preview, downloaded original bytes/hash equal before and after republish). Confirm owner-only platform ACL and signed-in owner identity. Test grant-dependent writes only when separately authorized; this procedure was verified with native MCP reads and Agent Access disabled. Do not reuse actual private records. Reserve a ready claim for verified results.
5. **Publish authorized destination.** Save the verified exact Site source revision and archive through the actual connected private publication operation, then poll that specific deployment ID to success. Preserve owner-only ACL and correct D1 binding. Do not change the audience or copy QA data to production.
6. **Read back real production.** Open the actual private Site with the authenticated owner; verify Connected, protected `/api/site/provenance` reports exact `sourceCommit`, `storage: D1`, `workspace: separate`, and actual schema/migration readback for all 12 baseline tables (compare against root `drizzle/0000_workbench.sql`). Use the supported Sites database overview with exact project_id and binding_name `DB` (on Sites, `sites_read_database_overview`); require selected binding DB and all 12 expected table names, no truncated/omitted table list. A package-only check or deployment status is not live schema proof. Connect its actual Site MCP integration with owner authorization; verify `list_projects` (new production: `revision: 0`, `projects: []`; existing production: unchanged expected state). Preserve owner-only access and disabled Agent Access; no production write probe or grant without separately authorized scope.

Agent Access may be enabled by the owner for one exact project/provider identity only after verifying no competing workspace. The Site MCP exposes project reads, scoped intake/reporting and private agent attachment staging/chunks/finish/seal; no owner approval, transfer of ownership, external provider credentials or execution. Observe actual scoped receipts via the discovered tool schemas. External issue creation/merge/release requires its own independently authorized adapter. Browser draft/approval remains distinct.

### Tiny Troubleshooting

- Missing D1 table: verify source-root migration SQL and journal are present and exact under **dist/.openai/drizzle** in the deployable archive; repair the controlled package and verify the destination schema before retrying. Do not create ad hoc production tables.
- Not Connected / owner denied: confirm exact Site identity and authorized owner identity (private config), ACL and native deployment status. No credential/header substitution or public exposure.
- MCP unavailable: verify actual current Site MCP provisioning and discovered connection; leave grants disabled and report the exact unsupported capability. A live URL alone is not a successful deployment.

[Source hosting adapter](https://github.com/Broville/workbench/blob/e518f3dd78d6b112a7fb1d40a1f613b800967f03/docs/sites-hosting.md) · verified baseline: actual separate private QA persistence across owner reload and same-version republish, exact progressive JPEG bytes and approved fictional draft; independent production owner access, 12 live D1 tables and empty native list at initial publication. No live grant-dependent write claim.
