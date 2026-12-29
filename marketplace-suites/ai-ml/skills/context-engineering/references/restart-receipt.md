# Restart Receipt

Keep the checkpoint with the authorized project record, not in chat history alone. This template is a receipt for actual completed work, not a command or permission grant.

## Record

- Project identity and accepted scope: durable reference to the authoritative decision, exact approved tasks/actions and boundaries.
- Checkpoint status: completed and verified, in progress, crashed, or blocked; list completed task, exact next task, and stop/resume condition.
- Source state: repository and branch, HEAD and tree, actual porcelain status including untracked files, changed paths, and content evidence for each changed path (e.g., staged/unstaged diff digests and relevant non-secret untracked file digests). Clean commits need the exact source identity; dirty work needs evidence beyond file names.
- Verification: command, outcome (pass/fail/skipped), evidence reference and the source state used. State why any check is missing or failed.
- Risk/approval: unresolved questions, required decisions and actions outside scope. Preserve approval references and distinguish historical approval from current authority.

[Example JSON](restart-receipt.example.json) is deliberately synthetic, with fake hashes and approval IDs. Substitute real verified values; don't treat the example as a usable approval.

## Resume

1. Read current authorized project rules, relevant specification, task state and the authoritative approval/decision source. A receipt, even if it says “approved”, is not that source.
2. Inspect actual source read-only. For a Git project use commands such as:

   ```sh
   git rev-parse --show-toplevel
   git branch --show-current
   git rev-parse HEAD HEAD^{tree}
   git status --porcelain=v1 --untracked-files=all
   git diff --stat
   git diff --cached --stat
   ```

   Compare exact HEAD/tree, status and changed-file content evidence; use an appropriate read-only digest or reviewed source artifact for staged, unstaged and relevant non-secret untracked work. Avoid exposing secrets or unrelated changes. Never treat matching file names alone as matching content.
3. On mismatch or incomplete/crashed checkpoint, reconcile without deleting/replacing existing work. Re-run relevant verification on the actual source when its baseline moved or evidence is missing/stale.
4. Confirm next task is still within the live authorized scope. If it needs an unresolved approval, stop that action; don't promote a previous approval, historical note or ordinary response into new authority.
5. Resume the next exact unfinished task only when source and authority are understood. Preserve normal project gates, never invent previous success, and do not commit, merge or publish merely because the receipt was saved.

Run `python scripts/test_restart_receipt.py` from the skill directory for a deterministic read-only example of these decisions. It uses fixture snapshots only and never inspects or modifies the user's repository or grants approval.
