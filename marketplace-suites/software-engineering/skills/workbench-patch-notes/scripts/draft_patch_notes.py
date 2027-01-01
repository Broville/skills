"""Pure formatting of reviewed comparison metadata. No Git, provider, files, network, publish."""
from __future__ import annotations
import argparse
from datetime import datetime
import json
import re
import sys

CATEGORIES = ("Added", "Changed", "Fixed", "Removed", "Security", "Deprecated")
MAX_BYTES = 128 * 1024
SHA = re.compile(r"[a-f0-9]{40}\Z")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}\Z")
BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}\Z")
# Conservative hygiene for this formatter only, never a replacement for audience/redaction review.
SENSITIVE = re.compile(r"(?i)(https?://|file:|bearer\s|gh[pousr]_[A-Za-z0-9_]+|sk-[A-Za-z0-9_-]{8,}|AKIA[A-Z0-9]{16}|password\s*[:=]|token\s*[:=]|[/\\][A-Za-z0-9_.-]+[/\\])")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_json_pairs(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = val
    return result


def is_sha(value):
    return isinstance(value, str) and bool(SHA.fullmatch(value))


def clean(text):
    require(isinstance(text, str) and 1 <= len(text) <= 240 and text == text.strip(), "Invalid note length")
    require(all(ch.isprintable() and ch not in "<>\x60[]{}" for ch in text), "Note must be one plain text line")
    require(not SENSITIVE.search(text), "Potentially sensitive note; review and redact")
    return text


def parse_time(value):
    require(isinstance(value, str) and len(value) <= 35 and "T" in value, "Expected offset-aware ISO datetime")
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Expected offset-aware ISO datetime") from None
    require(stamp.tzinfo is not None and stamp.utcoffset() is not None, "Expected offset-aware ISO datetime")
    return stamp


def normalize(data):
    keys = {"repository", "branch", "base", "head", "start", "end", "ancestry", "coverage", "redaction_reviewed", "changes"}
    require(isinstance(data, dict) and set(data) == keys, "Invalid comparison fields")
    repo, branch = data["repository"], data["branch"]
    require(isinstance(repo, str) and REPO.fullmatch(repo) and ".." not in repo and not repo.endswith("/."), "Invalid repository")
    require(isinstance(branch, str) and BRANCH.fullmatch(branch) and ".." not in branch and "//" not in branch and not branch.endswith(("/", ".lock")), "Invalid branch")
    require(is_sha(data["base"]) and is_sha(data["head"]), "Full immutable commit IDs required")
    require(parse_time(data["start"]) <= parse_time(data["end"]), "Invalid reporting interval")
    require(data["ancestry"] == "verified-ancestor" and data["coverage"] == "reviewed-complete", "Comparison requires reviewed scope; incomplete/diverged input is not a verified digest")
    require(data["redaction_reviewed"] is True, "Review audience and redaction before rendering")
    changes = data["changes"]
    require(isinstance(changes, list) and len(changes) <= 128, "Too many change rows")
    require(data["base"] != data["head"] or not changes, "No changes possible for identical base/head")
    by_group = {}
    commit_group = {}
    summary_group = {}
    for row in changes:
        require(isinstance(row, dict) and set(row) == {"pr", "commits", "category", "summary"}, "Invalid change fields")
        pr, commits, category = row["pr"], row["commits"], row["category"]
        require(pr is None or (type(pr) is int and 0 < pr <= 2**31-1), "Invalid PR number")
        require(isinstance(commits, list) and 1 <= len(commits) <= 128 and all(is_sha(c) for c in commits), "Full landed commit IDs required")
        require(pr is not None or len(set(commits)) == 1, "Standalone change must have one landed identity")
        require(data["base"] not in commits, "Base commit is outside the comparison")
        require(isinstance(category, str) and category in CATEGORIES, "Invalid category")
        summary = clean(row["summary"])
        group = ("PR", pr) if pr is not None else ("commit", commits[0])
        for commit in commits:
            require(commit_group.get(commit, group) == group, "Overlapping landed identities; reconcile the PR/commit group")
            commit_group[commit] = group
        # Identical outcome under a different category/group is ambiguous, not a second bullet.
        outcome = summary.casefold()
        identity = (group, category)
        require(summary_group.get(outcome, identity) == identity, "Duplicated outcome; reconcile before drafting")
        summary_group[outcome] = identity
        by_group.setdefault((group, category, outcome), (summary, pr, commits[0]))
    return [(category, row) for category in CATEGORIES
            for (_, group_category, _), row in by_group.items() if group_category == category]


def render(data, workbench=False):
    rows = normalize(data)
    if workbench:
        require(all(cat != "Deprecated" for cat, _ in rows), "Deprecated has no product summary grammar; use Markdown and review separately")
        require(bool(rows), "No notable notes; no Patch notes marker")
        return "\n".join(["Patch notes", *(f"{cat}: {summary}" for cat, (summary, _, _) in rows)])
    repo = data["repository"]
    compare = f"https://github.com/{repo}/compare/{data['base']}...{data['head']}"
    lines = ["# Patch Notes — Private Draft", "",
             f"Scope: {repo} / {data['branch']} ({data['start']} to {data['end']})",
             f"Comparison: {data['base']} → {data['head']} ([comparison]({compare}))",
             "Source: reviewed comparison metadata supplied; formatter did not inspect repository.",
             "Installed / deployed: unverified.", ""]
    if not rows:
        return "\n".join(lines + ["No notable net changes in the reviewed metadata."])
    for category in CATEGORIES:
        matching = [row for cat, row in rows if cat == category]
        if not matching:
            continue
        lines.append(f"## {category}")
        for summary, pr, commit in matching:
            label, path = (f"PR #{pr}", f"pull/{pr}") if pr is not None else (f"Commit {commit[:12]}", f"commit/{commit}")
            lines.append(f"- {summary} ([{label}](https://github.com/{repo}/{path}))")
        lines.append("")
    return "\n".join(lines).rstrip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbench-summary", action="store_true", help="Optional strict Workbench summary grammar, no publishing")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES, "Input too large")
        value = json.loads(raw, object_pairs_hook=unique_json_pairs)
        print(render(value, args.workbench_summary))
        return 0
    except (ValueError, TypeError, UnicodeError, RecursionError):
        # Avoid echoing incoming data or potential secrets on failure.
        print("Draft unavailable: invalid, incomplete or unsafe comparison metadata. Review the input privately.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
