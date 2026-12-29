#!/usr/bin/env python3
"""Read-only, offline verification of the Broville Workbench Sites deployment archive."""
import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path

BASELINE = {
    "workbench_state", "workbench_meta", "workbench_records", "workbench_pipeline_records",
    "workbench_attachment_records", "workbench_upload_sets", "workbench_upload_chunks",
    "workbench_upload_verified", "workbench_structured_review_records", "workbench_guide_records",
    "workbench_site_owner", "workbench_site_agent_grants",
}
PREFIX = "dist/.openai/drizzle/"


def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def verify(source, archive, site_id):
    migrations = source / "drizzle"
    journal = migrations / "meta" / "_journal.json"
    entries = json.loads(journal.read_bytes())["entries"]
    tags = [entry["tag"] for entry in entries]
    if not tags or [e["idx"] for e in entries] != list(range(len(entries))) or any(not re.fullmatch(r"\d{4}_[a-z0-9_]+", t) for t in tags):
        raise ValueError("Invalid ordered source migration journal")
    files = {tag + ".sql": (migrations / (tag + ".sql")).read_bytes() for tag in tags}
    if set(files) != {p.name for p in migrations.glob("*.sql")} or len(tags) != len(files):
        raise ValueError("Source migration files and journal disagree")
    tables = set(re.findall(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?["`]?([a-zA-Z_][a-zA-Z0-9_]*)', b"\n".join(files.values()).decode("utf-8"), re.I))
    if not BASELINE <= tables:
        raise ValueError("Required baseline schema declarations missing")
    files["meta/_journal.json"] = journal.read_bytes()
    with tarfile.open(archive, "r:*") as tar:
        members = {}
        for member in tar.getmembers():
            name = member.name.removeprefix("./")
            if name.startswith('/') or '..' in name.split('/') or '\\' in name:
                raise ValueError('Unsafe archive member path')
            if member.isfile():
                if name in members:
                    raise ValueError("Duplicate archive file")
                members[name] = member
            elif not member.isdir():
                raise ValueError("Nonregular archive member")
        def read(name):
            if name not in members:
                raise ValueError("Missing archive member: " + name)
            with tar.extractfile(members[name]) as f:
                return f.read()
        manifest = json.loads(read("dist/.openai/hosting.json"))
        if manifest.get("project_id") != site_id or manifest.get("d1") != "DB" or "mcp" not in manifest.get("capabilities", []) or manifest.get("static") is not None:
            raise ValueError("Incorrect Site, Worker, D1 or MCP manifest")
        if manifest != json.loads((source / ".openai/hosting.json").read_bytes()):
            raise ValueError("Packaged and source manifests disagree")
        if set(files) != {n.removeprefix(PREFIX) for n in members if n.startswith(PREFIX)}:
            raise ValueError("Archive migration sidecar differs from source")
        for relative, content in files.items():
            if read(PREFIX + relative) != content or read('dist/drizzle/' + relative) != content:
                raise ValueError("Packaged migration differs: " + relative)
        worker = read("dist/server/index.js")
        if not worker:
            raise ValueError("Empty Worker")
        if worker != (source / "dist/server/index.js").read_bytes():
            raise ValueError("Packaged Worker differs from verified local build")
    return {"archive_sha256": file_sha(archive), "worker_sha256": sha(worker),
            "migration_count": len(tags), "baseline_tables": len(BASELINE),
            "status": "exact package parity (not live D1 verification)"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--site-id", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.source, args.archive, args.site_id)))
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError) as exc:
        parser.exit(1, f"Bundle verification failed: {exc}\n")


if __name__ == "__main__":
    main()
