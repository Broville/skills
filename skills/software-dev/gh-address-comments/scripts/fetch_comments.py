#!/usr/bin/env python3
"""Read PR conversation comments, reviews, and complete inline review threads."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from urllib.parse import urlsplit

PR_FIELDS = "number,url,title,state"
COMMENT_FIELDS = "id databaseId body createdAt updatedAt author { login }"
CONNECTIONS = {
    "comments": COMMENT_FIELDS,
    "reviews": "id state body submittedAt author { login }",
    "reviewThreads": """id isResolved isOutdated path line diffSide startLine
      startDiffSide originalLine originalStartLine resolvedBy { login }
      comments(first:100) { pageInfo { hasNextPage endCursor } nodes { """ + COMMENT_FIELDS + """ } }""",
}


def run_json(args: list[str], *, stdin: str | None = None) -> dict:
    proc = subprocess.run(args, input=stdin, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        # Raw CLI output can contain private data; avoid streaming it into a public report.
        raise RuntimeError(f"GitHub CLI read failed (exit {proc.returncode})")
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError("GitHub CLI response was not JSON") from None
    if not isinstance(result, dict) or result.get("errors"):
        raise RuntimeError("GitHub API returned invalid or incomplete data")
    return result


def resolve_pr(selector: str | None) -> tuple[str, str, str, int, dict]:
    if selector is not None and (selector.startswith("-") or "\n" in selector):
        raise ValueError("PR selector must be a number, branch or canonical URL")
    args = ["gh", "pr", "view"]
    if selector:
        args.append(selector)
    pr = run_json(args + ["--json", PR_FIELDS])
    url = urlsplit(pr["url"])
    path = re.fullmatch(r"/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)/?", url.path)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.query or url.fragment or not path:
        raise ValueError("Unexpected canonical PR URL")
    owner, repo, number = path.groups()
    if int(number) != int(pr["number"]):
        raise ValueError("PR URL and number disagree")
    # The canonical PR URL identifies the BASE repository, not a contributor's fork.
    return url.hostname, owner, repo, int(number), pr


def graphql(host: str, query: str, **variables) -> dict:
    args = ["gh", "api", "graphql", "--hostname", host, "-F", "query=@-"]
    for key, value in variables.items():
        if value is not None:
            # Typed integers use -F; other fields are GraphQL String/ID variables.
            args += ["-F" if isinstance(value, int) else "-f", f"{key}={value}"]
    result = run_json(args, stdin=query)
    data = result.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("GitHub GraphQL data missing")
    return data


def read_connection(fetch_page) -> list[dict]:
    output, seen_ids, seen_cursors = [], set(), set()
    cursor = None
    for _ in range(1000):
        page = fetch_page(cursor)
        for node in page.get("nodes") or []:
            if not node or not node.get("id"):
                raise RuntimeError("Unexpected missing node identity")
            if node["id"] not in seen_ids:
                seen_ids.add(node["id"])
                output.append(node)
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            return output
        cursor = info.get("endCursor")
        if not cursor or cursor in seen_cursors:
            raise RuntimeError("Pagination did not advance; refusing partial result")
        seen_cursors.add(cursor)
    raise RuntimeError("Pagination limit reached; narrow scope")


def fetch_all(host: str, owner: str, repo: str, number: int, meta: dict) -> dict:
    result = {"pull_request": {**meta, "owner": owner, "repo": repo}}
    for name, fields in CONNECTIONS.items():
        query = (
            "query($owner:String!,$repo:String!,$number:Int!,$cursor:String){"
            "repository(owner:$owner,name:$repo){pullRequest(number:$number){"
            f"{name}(first:100,after:$cursor){{pageInfo{{hasNextPage endCursor}} nodes{{{fields}}}}}"
            "}}}"
        )
        def fetch(cursor):
            data = graphql(host, query, owner=owner, repo=repo, number=number, cursor=cursor)
            return data["repository"]["pullRequest"][name]
        nodes = read_connection(fetch)
        if name == "reviewThreads":
            nested = (
                "query($id:ID!,$cursor:String){node(id:$id){... on PullRequestReviewThread{"
                "comments(first:100,after:$cursor){pageInfo{hasNextPage endCursor} nodes{"
                + COMMENT_FIELDS + "}}}}}"
            )
            for thread in nodes:
                initial = thread["comments"]
                def thread_page(cursor):
                    if cursor is None:
                        return initial
                    return graphql(host, nested, id=thread["id"], cursor=cursor)["node"]["comments"]
                thread["comments"] = {"nodes": read_connection(thread_page)}
        result[{"comments":"conversation_comments","reviews":"reviews","reviewThreads":"review_threads"}[name]] = nodes
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", help="Canonical PR URL, number or branch; default current branch")
    args = parser.parse_args()
    try:
        host, owner, repo, number, meta = resolve_pr(args.pr)
        result = fetch_all(host, owner, repo, number, meta)
    except (ValueError, RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired, OSError) as exc:
        print(f"PR read failed: {type(exc).__name__}; verify selected target, authentication and API compatibility.", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
