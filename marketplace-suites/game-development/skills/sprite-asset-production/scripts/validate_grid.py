#!/usr/bin/env python3
"""Validate simple transparent, unpadded, RGBA sprite grids."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ints(value, length, minimum):
    return isinstance(value, list) and len(value) == length and all(
        type(v) is int and v >= minimum for v in value
    )


def validate(manifest_path):
    manifest_path = Path(manifest_path).resolve()
    root = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(isinstance(manifest, dict), "manifest must be an object")
    sheets = manifest.get("sheets")
    require(isinstance(sheets, list) and sheets, "sheets must be a nonempty list")
    seen = set()
    results = []
    for sheet in sheets:
        require(isinstance(sheet, dict), "each sheet must be an object")
        name = sheet.get("id")
        require(isinstance(name, str) and name and name not in seen, "invalid or duplicate sheet id")
        seen.add(name)
        cell = sheet.get("cell")
        require(ints(cell, 2, 1), f"{name}: invalid cell")
        w, h = cell
        directions = sheet.get("directions")
        require(isinstance(directions, list) and directions and all(
            isinstance(d, str) and d for d in directions
        ) and len(set(directions)) == len(directions), f"{name}: invalid directions")
        durations = sheet.get("durations_ms")
        require(isinstance(durations, list) and durations and all(
            type(v) is int and v > 0 for v in durations
        ), f"{name}: durations_ms must be positive integers")
        anchor = sheet.get("anchor")
        require(ints(anchor, 2, 0) and anchor[0] < w and anchor[1] < h, f"{name}: anchor out of cell")
        file = sheet.get("file")
        require(isinstance(file, str) and file, f"{name}: invalid file")
        relative = Path(file)
        path = (root / relative).resolve()
        require(not relative.is_absolute() and path.is_relative_to(root), f"{name}: file escapes manifest directory")
        allow_empty = sheet.get("allow_empty", False)
        require(type(allow_empty) is bool, f"{name}: allow_empty must be boolean")
        with Image.open(path) as image:
            require(image.format == "PNG" and image.mode == "RGBA", f"{name}: expected an RGBA PNG")
            expected = (w * len(durations), h * len(directions))
            require(image.size == expected, f"{name}: image size {image.size} != expected {expected}")
            alpha = image.getchannel("A")
            require(alpha.getextrema()[0] == 0, f"{name}: expected a transparent background")
            if not allow_empty:
                for row in range(len(directions)):
                    for column in range(len(durations)):
                        bounds = (column*w, row*h, (column+1)*w, (row+1)*h)
                        require(alpha.crop(bounds).getbbox() is not None,
                                f"{name}: empty frame row {row}, column {column}")
        results.append((name, len(directions), len(durations), hashlib.sha256(path.read_bytes()).hexdigest()))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        results = validate(args.manifest)
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    for name, rows, columns, checksum in results:
        print(f"OK: {name}: {rows} rows x {columns} frames; SHA-256 {checksum}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
