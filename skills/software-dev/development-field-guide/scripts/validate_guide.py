#!/usr/bin/env python3
"""Validate a local Development Field Guide manifest and immutable capture assets."""
from __future__ import annotations
import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")
HEX = re.compile(r"^[a-f0-9]{64}$")
RASTER = {".png", ".jpg", ".jpeg", ".webp"}
ROLES = {"production", "canary", "other"}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def string(obj: dict, key: str, where: str) -> str:
    val = obj.get(key)
    require(isinstance(val, str) and bool(val.strip()), f"{where}: missing {key}")
    return val


def identifier(obj: dict, key: str, where: str) -> str:
    val = string(obj, key, where)
    require(bool(ID.fullmatch(val)), f"{where}: invalid {key}")
    return val


def items(obj: dict, key: str, where: str) -> list:
    val = obj.get(key)
    require(isinstance(val, list), f"{where}: {key} must be a list")
    return val


def when(obj: dict, key: str, where: str) -> None:
    val = string(obj, key, where)
    try:
        dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
        require(dt.tzinfo is not None, f"{where}: {key} needs timezone")
    except ValueError as e:
        raise ValueError(f"{where}: invalid zoned {key}") from e


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def capture_asset(root: Path, name: str, example: bool) -> Path:
    require("\\" not in name and ":" not in name and "?" not in name and "#" not in name,
            "asset must be a simple relative file path")
    rel = Path(name)
    require(not rel.is_absolute() and ".." not in rel.parts and rel.parts,
            "asset must remain inside manifest directory")
    require(rel.suffix.lower() in RASTER or example and rel.suffix.lower() == ".svg",
            "real captures must be PNG, JPEG or WebP")
    p = root
    for part in rel.parts:
        p = p / part
        require(not p.is_symlink(), "asset path cannot traverse a symlink")
    require(p.resolve().is_relative_to(root.resolve()) and p.is_file(), "missing or escaped asset")
    return p


def validate(path: Path, allow_example: bool = False) -> tuple[dict, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(data, dict) and data.get("schema_version") == 1,
            "expected schema_version 1")
    string(data, "project", "manifest")
    audience = string(data, "audience", "manifest")
    require(audience in {"local", "private", "shared", "public"}, "invalid audience")
    if audience in {"shared", "public"}:
        require(data.get("audience_authorized") is True,
                "non-private audience requires explicit authorization record")
    current = items(data, "current_set_ids", "manifest")
    require(current and all(isinstance(i, str) for i in current)
            and len(current) == len(set(current)), "current IDs must be unique nonempty strings")
    sets = {}
    release_roles = {}
    captures = elements = 0
    for s in items(data, "sets", "manifest"):
        require(isinstance(s, dict), "set must be an object")
        sid = identifier(s, "id", "set")
        require(sid not in sets, f"duplicate set ID {sid}")
        sets[sid] = s
        env = string(s, "environment", sid)
        role = string(s, "environment_role", sid)
        require(role in ROLES, f"{sid}: invalid environment role")
        if sid in current:
            require(env.casefold() not in release_roles, "multiple current sets for one environment")
            release_roles[env.casefold()] = role
        string(s, "version", sid)
        when(s, "released_at", sid)
        status = string(s, "status", sid)
        require(status in {"verified", "unavailable"} or
                allow_example and status == "example" and audience == "local",
                f"{sid}: unverified example not permitted in normal guide")
        string(s, "verification_note", sid)
        string(s, "build_id", sid)
        if status != "unavailable":
            when(s, "observed_at", sid)
        if not s.get("source_revision") or not s.get("artifact_digest"):
            string(s, "identity_note", sid)
        for k in ("source_revision", "artifact_digest"):
            require(s.get(k) is None or isinstance(s[k], str) and bool(s[k].strip()),
                    f"{sid}: invalid {k}")
        require(isinstance(s.get("feature_gates"), dict), f"{sid}: feature_gates must be an object")
        gaps = items(s, "coverage_gaps", sid)
        require(all(isinstance(g, str) and g.strip() for g in gaps), f"{sid}: invalid coverage gap")
        cs = items(s, "captures", sid)
        require(status == "unavailable" or cs, f"{sid}: verified/example set needs captures")
        require(status != "unavailable" or not cs,
                f"{sid}: unavailable set cannot present stale assets as current evidence")
        seen_capture = set()
        for c in cs:
            require(isinstance(c, dict), f"{sid}: capture must be an object")
            cid = identifier(c, "id", sid)
            w = f"{sid}/{cid}"
            require(cid not in seen_capture, f"{w}: duplicate capture ID")
            seen_capture.add(cid)
            identifier(c, "screen_id", w)
            string(c, "screen_name", w)
            identifier(c, "category_id", w)
            string(c, "category_name", w)
            when(c, "captured_at", w)
            kind = string(c, "capture_kind", w)
            example = kind == "example"
            require(kind in {"live", "fixture", "revalidated"} or
                    allow_example and example and status == "example",
                    f"{w}: example or unsupported capture type")
            require((status == "example") == example, f"{w}: example/verified status mismatch")
            string(c, "provenance", w)
            if kind == "fixture":
                string(c, "fixture_notice", w)
            if kind == "revalidated":
                string(c, "revalidation_note", w)
            require(c.get("privacy_review") == "passed", f"{w}: privacy review required")
            asset = capture_asset(path.parent, string(c, "asset", w), example)
            expected = string(c, "sha256", w)
            require(bool(HEX.fullmatch(expected)) and sha(asset) == expected,
                    f"{w}: asset SHA256 mismatch")
            vp = c.get("viewport")
            require(isinstance(vp, dict), f"{w}: viewport object required")
            for k in ("width", "height"):
                require(type(vp.get(k)) is int and 0 < vp[k] <= 16384,
                        f"{w}: invalid viewport {k}")
            string(vp, "input", w)
            if asset.suffix.lower() == ".png":
                with asset.open("rb") as f:
                    header = f.read(24)
                require(len(header) == 24 and header[:8] == b"\x89PNG\r\n\x1a\n"
                        and header[12:16] == b"IHDR", f"{w}: invalid PNG header")
                size = tuple(int.from_bytes(header[i:i+4], "big") for i in (16, 20))
                require(size == (vp["width"], vp["height"]),
                        f"{w}: screenshot dimensions differ from manifest")
            es = items(c, "elements", w)
            require(es, f"{w}: capture needs at least one visible semantic reference")
            seen = set()
            for e in es:
                require(isinstance(e, dict), f"{w}: element must be an object")
                eid = identifier(e, "id", w)
                require(eid not in seen, f"{w}: duplicate element ID {eid}")
                seen.add(eid)
                string(e, "name", w)
                string(e, "description", w)
                b = e.get("bounds")
                require(isinstance(b, list) and len(b) == 4 and
                        all(type(v) in {int, float} and math.isfinite(v) for v in b),
                        f"{w}/{eid}: expected normalized numeric bounds")
                x, y, width, height = b
                require(x >= 0 and y >= 0 and width > 0 and height > 0 and
                        x + width <= 100.001 and y + height <= 100.001,
                        f"{w}/{eid}: bounds outside screenshot")
            captures += 1
            elements += len(es)
    require(all(i in sets for i in current), "current references unknown set")
    default = string(data, "default_set_id", "manifest")
    require(default in current, "default set must be current")
    if any(sets[i]["environment_role"] == "production" for i in current):
        require(sets[default]["environment_role"] == "production",
                "default current environment must be Production when present")
    return data, {"sets": len(sets), "captures": captures, "elements": elements}


def preserve(previous: dict, current: dict) -> None:
    new = {s["id"]: s for s in current["sets"]}
    for old in previous["sets"]:
        sid = old["id"]
        require(sid in new, f"previous set lost: {sid}")
        s = new[sid]
        for k in ("environment", "environment_role", "version", "build_id",
                  "source_revision", "artifact_digest", "released_at"):
            require(old.get(k) == s.get(k), f"historic release identity changed: {sid}/{k}")
        cs = {c["id"]: c for c in s["captures"]}
        for c in old["captures"]:
            cid = c["id"]
            require(cid in cs, f"previous capture lost: {sid}/{cid}")
            n = cs[cid]
            require(n["screen_id"] == c["screen_id"] and n["sha256"] == c["sha256"] and
                    n["viewport"] == c["viewport"],
                    f"historic capture identity changed: {sid}/{cid}")
            require({e["id"] for e in c["elements"]} <= {e["id"] for e in n["elements"]},
                    f"previous element IDs lost: {sid}/{cid}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--allow-example", action="store_true")
    args = parser.parse_args()
    try:
        data, counts = validate(args.manifest, args.allow_example)
        if args.previous:
            old, _ = validate(args.previous, args.allow_example)
            preserve(old, data)
        print("PASS guide manifest:", ", ".join(f"{v} {k}" for k, v in counts.items()))
        if args.allow_example:
            print("Example mode only; this is not verified app or publication evidence.")
        return 0
    except (ValueError, OSError, KeyError, TypeError) as e:
        print(f"FAIL guide manifest: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
