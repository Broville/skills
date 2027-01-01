# Offline draft contract

Optional formatter for already reviewed metadata. It has no source access, verification, Workbench mutation, live delivery checks, file writes, scheduling or publication. Read the exact instructions before using it. Run only on an authorized and redacted comparison; example input is fictional.

    python -B scripts/draft_patch_notes.py < references/fictional-comparison.json
    python -B scripts/draft_patch_notes.py --workbench-summary < references/fictional-comparison.json
    python -B scripts/test_draft_patch_notes.py

The input declares the exact repository/branch/base/head and offset-aware reporting period, plus independently reviewed ancestor and coverage status. These are assertions supplied by an authorized reviewer, not authenticated proof. The renderer refuses incomplete or divergent inputs, duplicate JSON fields, unexpected fields, invalid identities, overlap between distinct PR/commit groups and duplicated outcomes across categories. PR and constituent commits sharing the same verified PR and outcome collapse into one bullet. It does not infer PR associations, inspect diffs, verify ancestry, check labels, detect all secrets, verify any live environment or prove that an entry was notable. Those remain required separate reviews following SKILL.md. Evidence links are constructed only from supplied scope and verified PR/commit identifiers; check actual destinations and audience separately. The default Markdown always identifies installed/deployed state as unverified, not merely merged. Blank complete comparison reports no notable net change; incomplete comparisons do not produce notes.

For a qualified Workbench product explicitly opting into the parser, the optional summary mode emits only:

    Patch notes
    Added: Added a compact inventory view for smaller screens.
    Fixed: Fixed a menu that could lose its selection.
    Removed: Removed the redundant inventory shortcut.

This is an ownerSummary.summary **draft**, not an action. The standalone case-sensitive marker and one-line Added/Changed/Fixed/Removed/Security entries are intentionally strict; categories may repeat for distinct owner-visible outcomes. No Markdown headings, links, HTML, multiline bullets, semver invention or private content. Verify the actual product supports the grammar before adopting it. The exact review, source/revision evidence binding, approval and independently observed release/installed status remain separate Workbench fields. Never write the summary or create a review without authorization. If unsupported, unverified, incomplete, empty or not expressible (e.g. Deprecated), keep the private Markdown draft or evidence-only report; no marker that could fabricate a release change.
