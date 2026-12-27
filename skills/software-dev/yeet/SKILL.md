---
name: "yeet"
description: "Stage a reviewed change set, commit and push an explicitly authorized feature branch, then create or update its intended GitHub pull request. Use only the operations the user requested; never merge or widen permissions implicitly."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"User explicitly asks to commit and push a reviewed change set\",\"User asks to open or update a pull request for an authorized branch\",\"User explicitly authorizes the full feature-branch commit, push, and PR workflow\"]"
  inputs: "[{\"name\":\"delivery_scope\",\"description\":\"Exact repository, approved changed paths, branch and external operations\",\"required\":true}]"
  outputs: "[{\"name\":\"pr_receipt\",\"description\":\"Verified commit, push/PR head and check state as authorized\"}]"
  tags: "[\"git\",\"github\",\"pr\",\"commit\",\"push\",\"ship\"]"
  related-skills: "[\"git-advanced-workflows\",\"code-review-checklist\"]"
---

# Yeet — Scoped Pull Request Delivery

## Description

Use for GitHub feature-branch delivery. Interpret “ship it” in context: it does not automatically authorize merging, deployment, opening a public PR, or pushing an unrelated working tree. If the task is only commit or only push, stop there.

## Prerequisites

- Git and an authorized GitHub connector or installed GitHub CLI.
- Exact intended repository, branch/base, changed files, and permitted remote actions.

## Steps

1. Inspect the current branch, remote identity, working tree, and staged diff. Avoid displaying credential-bearing remote URLs; verify the remote using sanitized metadata. Preserve unrelated work. Read actual project validation and approval gates.
2. Create a scoped branch from the verified base if required; do not switch or overwrite a workspace with unrelated changes.
3. Stage only reviewed, intended paths. Inspect staged content and secret-scan locally without exposing findings:
   ```sh
   git status --short
   git add -- <approved-path-1> <approved-path-2>
   git diff --cached --stat
   git diff --cached --check
   git diff --cached
   ```
   If unrelated changes are already staged, isolate the work or ask before altering that index. Do not use `git add -A`, force-add ignored files, or include credentials/private assets.
4. Run project-authorized checks in the approved environment. Commit the reviewed diff with a meaningful conventional title; record exact commit SHA. Failed, skipped, or unavailable tests are distinct.
5. Push only if authorized and remote head/base still match the reviewed state. Use a normal fast-forward push of the exact candidate into the intended feature ref. A rejected push is a blocker: inspect divergence, do not force, rebase, or change protection automatically.
6. Check for the intended existing PR by repository, head, and base; preserve its scope. Draft or update only as authorized. Example with checked literal repository, head, base and reviewed body:
   ```sh
   gh pr create --repo <owner/repo> --base <base> --head <head> --draft --title "<title>" --body-file <reviewed-body.md>
   ```
   Avoid automatic forks, ambiguous branches, review requests, and linking private URLs in public PRs. Record exact head and test evidence. Use the same PR for later revisions unless the project requires otherwise.
7. Re-read remote head and PR metadata. A PR is not merged or deployed; report CI status separately. Obtain the applicable separate approval for merge or release.

## Pitfalls

- A clean local commit is not a verified push. Check the actual remote head.
- Do not broaden OAuth scopes, workflow permissions, repository visibility, access, or branch protection to make publication succeed.
- PR description, logs, and comments can include credentials or private data. Use only audience-appropriate evidence.
- An existing PR with a different base/head is not the intended target.

## Verification

- Staged paths exactly match user-authorized scope; no unrelated changes or secrets.
- Local commit SHA matches the actual remote feature head; PR head/base and build/check state are confirmed.
- User receives the exact PR link and known limitations, not a claim of merge/release.

## Cross-References

- `git-advanced-workflows`, `code-review-checklist`, `verification-before-completion`.
- Official [git add](https://git-scm.com/docs/git-add), [git push](https://git-scm.com/docs/git-push), [GitHub PR create](https://cli.github.com/manual/gh_pr_create).
