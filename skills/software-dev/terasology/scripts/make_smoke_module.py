"""Generate original example Terasology 5.4 block content; no engine or network needed."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def make_tile():
    # An original dark/amber pixel mosaic: 16x16 RGB, fixed color and geometry.
    dark = bytes((48, 61, 66))
    light = bytes((207, 169, 71))
    edge = bytes((107, 117, 98))
    rows = []
    for y in range(16):
        row = bytearray((0,))
        for x in range(16):
            border = x in (0, 15) or y in (0, 15)
            inlay = 5 <= x <= 10 and 5 <= y <= 10
            row.extend(edge if border else light if inlay else dark)
        rows.append(row)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(b"".join(rows), level=9))
        + png_chunk(b"IEND", b"")
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory named BrovilleBlockDemo")
    args = parser.parse_args()
    path = args.destination
    if path.name != "BrovilleBlockDemo":
        parser.error("destination directory must be named BrovilleBlockDemo")
    if path.exists() or path.is_symlink():
        parser.error("destination must not exist")
    path.mkdir()
    files = {
        "module.txt": (json.dumps({
            "id": "BrovilleBlockDemo",
            "version": "1.0.0",
            "displayName": "Broville Block Demo",
            "description": "Original visual verification tile",
            "dependencies": [{"id": "engine", "minVersion": "5.4.0", "maxVersion": "5.5.0"}],
            "isAsset": True,
        }, indent=2) + "\n").encode(),
        "assets/blocks/FieldTile.block": (json.dumps({
            "displayName": "Field Tile",
            "tile": "BrovilleBlockDemo:FieldTile",
            "hardness": 3,
        }, indent=2) + "\n").encode(),
        "assets/blockTiles/FieldTile.png": make_tile(),
    }
    for relative, contents in files.items():
        target = path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(contents)
        if target.read_bytes() != contents:
            raise RuntimeError(f"readback failed: {relative}")
    digest = hashlib.sha256()
    for relative in sorted(files):
        digest.update(relative.encode() + b"\0" + files[relative])
    print(f"PASS module=BrovilleBlockDemo block=BrovilleBlockDemo:FieldTile sha256={digest.hexdigest()}")


if __name__ == "__main__":
    main()
