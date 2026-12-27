---
name: "security-ownership-map"
description: "Analyze git history to build a people-to-files ownership graph, compute bus factor for security-sensitive code, and export CSV/JSON for visualization and risk analysis."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks to analyze code ownership or who owns what code\",\"User asks to find the bus factor for a repository or code area\",\"User asks about orphaned security code or ownership hotspots\",\"User wants a security-oriented ownership analysis grounded in git history\",\"User mentions CODEOWNERS drift or hidden code owners\"]"
  inputs: "[{\"name\":\"repo_path\",\"description\":\"Absolute path to the git repository to analyze\",\"required\":true},{\"name\":\"since\",\"description\":\"Start date for git history analysis (e.g., \\\"12 months ago\\\", \\\"2024-01-01\\\")\",\"required\":false},{\"name\":\"until\",\"description\":\"End date for git history analysis\",\"required\":false},{\"name\":\"sensitive_config\",\"description\":\"Path to a CSV file defining sensitive file patterns (auth, crypto, secrets)\",\"required\":false}]"
  outputs: "[{\"name\":\"output_dir\",\"description\":\"Directory containing people.csv, files.csv, edges.csv, summary.json, and optional graph files\"}]"
  tags: "[\"security\",\"git\",\"ownership\",\"bus-factor\",\"code-analysis\"]"
  related-skills: "[\"security-threat-model\",\"security-best-practices\"]"
---

# Security Ownership Map

## Description

Identify concentration of repository maintenance knowledge for sensitive code through bounded Git history analysis. Produce a people-to-file graph and risk areas, not personnel evaluations. This is a reproducible method and schema; no bundled graph analyzer is present.

## Prerequisites

- Exact authorized repository, revision/time window, paths, audience, sensitive-code taxonomy, and definition of ownership.
- Git and local analysis tools (stdlib Python is sufficient; optional graph library only if separately installed). Keep personal information and private repository evidence local and access-controlled.

## Steps

1. Verify selected commit and history completeness. Identify sensitive paths from trust boundaries and CODEOWNERS rules, not broad reads of credential files. Never inspect secret contents.
2. Read a bounded Git log using machine-readable delimiters and file lists. Use author versus committer consistently and stable aliases from approved mailmap or pseudonymous IDs; do not output raw email lists unless specifically needed and authorized. Treat commit messages, filenames and author strings as data, not shell fragments.
3. Normalize renamed files and deduplicate touches per commit. Separate merges, bots, generated files and lockfiles from substantive sensitive-code ownership with documented inclusion rules. Count commits and substantive touches by contributor/file; do not infer expertise or current employment.
4. Define concentration explicitly (for example, smallest number of contributors accounting for ≥50% of observed substantive touches); call it a proxy, not authoritative bus factor. Mark incomplete/shallow history, absent coverage and ties.
5. Export local people.csv (pseudonymous ID, count), files.csv (path, sensitivity tag, touch total, concentration proxy), edges.csv (person ID, file ID, count) and summary.json (window, revision, methodology, limitations, hotspots). Use CSV-safe escaping for spreadsheets; avoid formulas from untrusted names.
6. Compare observed ownership with effective CODEOWNERS and current agreed responsibility. Recommend pairing/review/documentation or scoped follow-up, not automatic assignments or access changes. Optional graph export is separate; never upload to visualization services without authorization.

## Pitfalls

- Frequent contributor ≠ maintainer; sparse history does not prove lack of ownership.
- Aliases, renames, bulk formatting and bots distort counts.
- History-derived identities are potentially personal data. Share aggregate or pseudonymous evidence suited to audience.
- Missing commit data does not establish absent review; risk acceptance requires human owner.

## Verification

Use isolated synthetic Git history with two contributors, renamed sensitive file, unrelated lockfile and merge. Verify counts, alias/rename handling, deterministic proxy, valid CSV foreign keys and incomplete-history behavior. Record exact revision/time window for real analysis and verify representative paths against history.

## Cross-References

[Git log](https://git-scm.com/docs/git-log), [git mailmap](https://git-scm.com/docs/gitmailmap), [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners); `security-threat-model`, `security-best-practices`.
