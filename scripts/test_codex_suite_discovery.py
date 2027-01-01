#!/usr/bin/env python3
"""Targeted Codex host smoke: discover every canonical skill in a suite-only fixture.

Use the installed official CLI explicitly. Only committed source is archived;
the marketplace, plugins and app server live in a disposable HOME/CODEX_HOME.
No model requests, skill execution, credential setup or provider tools.
This is an additional native smoke, not a replacement for hosted Linux checks.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import tarfile
import tempfile
import threading

from validate_skills import Validation, parse_frontmatter


def skill_name(path: Path) -> str:
    validation = Validation()
    parsed = parse_frontmatter(path, validation)
    if parsed is None or validation.errors:
        raise ValueError(f"invalid skill metadata: {path.name}")
    return parsed[0]["name"]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
    return subprocess.run(
        command, cwd=cwd, env=env, check=True, capture_output=True,
        text=True, timeout=90,
    ).stdout


def archive_commit(repo: Path, destination: Path) -> str:
    top = Path(run(["git", "rev-parse", "--show-toplevel"], repo).strip()).resolve()
    if top != repo.resolve():
        raise ValueError("repo root must be the exact Git checkout")
    if run(["git", "status", "--porcelain", "--untracked-files=no"], repo).strip():
        raise ValueError("commit the reviewed candidate before the runtime smoke")
    revision = run(["git", "rev-parse", "HEAD"], repo).strip()
    archive = subprocess.run(["git", "archive", "--format=tar", revision], cwd=repo,
                             check=True, capture_output=True, timeout=90).stdout
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as source:
        members = source.getmembers()
        if any(not (member.isfile() or member.isdir()) for member in members):
            raise ValueError("nonregular candidate archive member")
        source.extractall(destination, members=members, filter="data")
    return revision


def app_server_skills(cli: str, cwd: Path, home: Path, env: dict[str, str]) -> dict:
    messages: queue.Queue[str | None] = queue.Queue()
    logs = home / "logs"
    logs.mkdir()
    with (home / "stderr.log").open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(
            [cli, "app-server", "--stdio"] + (["--log-dir", str(logs)] if "--log-dir" in run([cli, "app-server", "--help"], cwd, env) else []),
            cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr, text=True, bufsize=1,
        )
        assert process.stdin and process.stdout

        def receive() -> None:
            assert process.stdout
            for line in process.stdout:
                messages.put(line)
            messages.put(None)

        threading.Thread(target=receive, daemon=True).start()

        def send(message: dict) -> None:
            assert process.stdin
            process.stdin.write(json.dumps(message) + "\n")
            process.stdin.flush()

        def response(request_id: int) -> dict:
            from time import monotonic
            deadline = monotonic() + 30
            while True:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError("isolated app-server response timed out")
                try:
                    line = messages.get(timeout=remaining)
                except queue.Empty as exc:
                    raise TimeoutError("isolated app-server response timed out") from exc
                if line is None:
                    raise RuntimeError("isolated app server exited before response")
                message = json.loads(line)
                if message.get("id") != request_id:
                    continue
                if "error" in message:
                    raise RuntimeError(f"app-server request failed: {message['error']}")
                return message["result"]

        try:
            send({"id": 1, "method": "initialize", "params": {
                "clientInfo": {"name": "broville-suite-smoke", "version": "1.0"},
            }})
            response(1)
            send({"method": "initialized", "params": {}})
            send({"id": 2, "method": "skills/list", "params": {
                "cwds": [str(cwd)], "forceReload": True,
            }})
            data = response(2)["data"]
            if len(data) != 1:
                raise ValueError("expected one isolated workspace result")
            return data[0]
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


def smoke(repo: Path, cli: str) -> None:
    with tempfile.TemporaryDirectory(prefix="broville-suite-runtime-") as temporary:
        temp = Path(temporary).resolve()
        source = temp / "source"
        source.mkdir()
        revision = archive_commit(repo, source)
        home, codex_home, workspace = (temp / name for name in ("home", "codex-home", "workspace"))
        for path in (home, codex_home, workspace):
            path.mkdir(mode=0o700)
        # Do not inherit the caller's provider credentials or active CODEX_HOME.
        env = {
            "HOME": str(home), "CODEX_HOME": str(codex_home),
            "PATH": os.defpath, "GIT_TERMINAL_PROMPT": "0",
        }
        config = codex_home / "config.toml"
        config.write_text("[analytics]\nenabled = false\n", encoding="utf-8")
        version = run([cli, "--version"], workspace, env).strip()
        catalog = json.loads((source / ".agents/plugins/marketplace.json").read_text())
        entries = [entry for entry in catalog["plugins"] if entry["name"].startswith("broville-suite-")]
        if not entries or catalog["name"] != "broville-skills":
            raise ValueError("missing canonical suite marketplace")
        expected: dict[str, str] = {}
        for path in sorted(source.glob("skills/*/*/SKILL.md")):
            name = skill_name(path)
            if name in expected:
                raise ValueError(f"duplicate canonical skill {name}")
            expected[name] = digest(path)

        run([cli, "plugin", "marketplace", "add", str(source), "--json"], workspace, env)
        plugin_ids = {f"{entry['name']}@broville-skills" for entry in entries}
        for entry in entries:
            package = source / entry["source"]["path"]
            native = json.loads((package / ".codex-plugin/plugin.json").read_text())
            if native.get("skills") != "./skills/" or any(k in native for k in ("mcpServers", "apps", "hooks")):
                raise ValueError(f"unexpected suite integration or root: {entry['name']}")
            run([cli, "plugin", "add", f"{entry['name']}@broville-skills", "--json"], workspace, env)
        listed = json.loads(run([cli, "plugin", "list", "--marketplace", "broville-skills", "--json"], workspace, env))
        if len(listed["installed"]) != len(entries):
            raise ValueError("isolated installer did not retain exactly the suite profile")

        cache = (codex_home / "plugins/cache").resolve()
        result = app_server_skills(cli, workspace, codex_home, env)
        names: collections.Counter[str] = collections.Counter()
        for item in result["skills"]:
            if item.get("pluginId") not in plugin_ids or not item["enabled"]:
                continue
            path = Path(item["path"]).resolve()
            if not path.is_relative_to(cache) or not path.is_file():
                raise ValueError("discovered skill escaped isolated plugin cache")
            name = skill_name(path)
            if digest(path) != expected.get(name):
                raise ValueError(f"discovered skill differs from canonical bytes: {name}")
            names[name] += 1
        errors = [error for error in result["errors"] if "broville-skills" in error["path"]]
        missing = sorted(set(expected) - set(names))
        extra = sorted(set(names) - set(expected))
        duplicates = sorted(name for name, count in names.items() if count != 1)
        if missing or extra or duplicates or errors:
            raise ValueError(
                f"runtime discovery failed: missing={missing}, extra={extra}, "
                f"duplicates={duplicates}, suite errors={len(errors)}"
            )
        if json.loads(run([cli, "mcp", "list", "--json"], workspace, env)):
            raise ValueError("suite-only fixture unexpectedly configured an MCP service")
        print(json.dumps({
            "candidate": revision, "codex": version, "suite_packages": len(entries),
            "canonical": len(expected), "discovered_exact_once": len(names),
            "duplicate_names": 0, "missing_names": 0, "suite_errors": 0,
            "configured_mcp_services": 0,
        }, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--codex-cli", required=True, help="path or command name for installed official Codex CLI")
    args = parser.parse_args()
    cli = shutil.which(args.codex_cli)
    if cli is None:
        parser.error("Codex CLI not found; targeted native smoke not run")
    try:
        smoke(args.repo_root.resolve(), str(Path(cli).resolve()))
    except (OSError, ValueError, RuntimeError, TimeoutError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Codex suite discovery failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
