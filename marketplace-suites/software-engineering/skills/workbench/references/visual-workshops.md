# Private Visual Preferences

Visual comparison and feedback remain supported in Review Studio as Visual Preferences on verified #123-compatible instances, distinct from natural chat/voice, retired standalone Workshop and implementation approval. The backward-compatible report type review.workshop is technical identity, not a current standalone tab. Preserve same-project visual review source and immutable feedback; older verified pinned instances may use the legacy [Project Workshop Chat](workshop-chat.md) link only where actually supported.

1. For an authorized visual decision, render two to five distinct raster options at useful review size. Retain the original bytes and prepare appropriately optimized previews (prefer WebP where suitable; PNG for compatibility). Give each a concise distinct label and description; do not upload private work to public GitHub.
2. Choose one stable unique workshop source ID. In the scoped connector, prepare attachment uploads bound to `{projectId, kind:"review", sourceId}`. Upload chunks, finish each file and seal the set against its manifest digest. Verify the exact sealed raster artifact IDs, dimensions and bytes; each option must reference a distinct verified original raster. Use the actual supported preview path, not a fabricated URL.
3. Submit one `report_project` report with fresh observation and stable report ID:
   ```json
   {
     "type": "review.workshop",
     "projectId": "<authorized project ID>",
     "reportId": "<stable report ID>",
     "observedAt": "<fresh UTC>",
     "sourceId": "<unique stable workshop source ID>",
     "title": "Choose a visual direction",
     "description": "Compare the alternatives.",
     "options": [
       {"artifactId":"<sealed original A ID>","label":"Option A","description":"First direction"},
       {"artifactId":"<sealed original B ID>","label":"Option B","description":"Second direction"}
     ],
     "artifactIds": []
   }
   ```
   Optional `artifactIds` are additional sealed attachments; an authorized HTTPS `evidenceUrl` may accompany the report. For a revision, choose a new source ID and supply exact eligible `previousReviewId` and `previousDraftRevision`; no changed contents reuse an existing source.
4. Verify accepted receipt, `reviewId` (workshop source ID), revision, unique `visualIds` and `approval:false`. Original scope/source and identical content are idempotent even if a fresh report ID is used; conflicting content, reused IDs or cross-project evidence fail. Confirm the owner can open the private Visual Preference review and match displayed option labels/IDs to the receipt; on an older verified instance use its actual supported view. If the connector version does not expose this report, use the authorized owner path; do not invent a capability.
5. Await the owner's exact visual selection or feedback; only the owner decides. Treat the direction as a preference, not issue draft approval, PM acceptance, code execution, merge or deployment authority. Apply the chosen direction only in separately approved implementation scope.
