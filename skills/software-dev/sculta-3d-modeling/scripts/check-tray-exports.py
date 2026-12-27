#!/usr/bin/env python3
"""Offline geometry check for Broville's specific storage-tray.sculta smoke fixture."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def near(actual, expected, tol):
    return all(math.isclose(a, b, rel_tol=0, abs_tol=tol)
               for a, b in zip(actual, expected)) and len(actual) == len(expected)


def check_stl(path):
    raw = path.read_bytes()
    require(len(raw) >= 84, "STL header missing")
    count, = struct.unpack_from("<I", raw, 80)
    require(count > 0 and len(raw) == 84 + 50 * count, "Bad binary STL triangle count")
    edges = Counter()
    points = set()
    volume = 0.0
    for i in range(count):
        vals = struct.unpack_from("<12fH", raw, 84 + 50 * i)
        a, b, c = [tuple(round(x, 6) for x in vals[j:j+3]) for j in (3, 6, 9)]
        require(all(math.isfinite(x) for v in (a, b, c) for x in v), "Nonfinite STL coordinates")
        require(len({a, b, c}) == 3, "Degenerate STL triangle")
        points.update((a, b, c))
        for p, q in ((a, b), (b, c), (c, a)):
            edges[p, q] += 1
        volume += (a[0]*(b[1]*c[2]-b[2]*c[1])
                   + a[1]*(b[2]*c[0]-b[0]*c[2])
                   + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    require(all(n == 1 and edges[q, p] == 1 for (p, q), n in edges.items()),
            "STL edge incidence or winding is incorrect")
    require(near(tuple(min(p[k] for p in points) for k in range(3)), (-32, -21, 0), 1e-5),
            "STL lower bounds are wrong")
    require(near(tuple(max(p[k] for p in points) for k in range(3)), (32, 21, 18), 1e-5),
            "STL upper bounds are wrong")
    require(math.isclose(volume, 17064, rel_tol=0, abs_tol=0.02), "STL volume/cavity wrong")
    return count


def check_glb(path):
    b = path.read_bytes()
    require(len(b) >= 20, "GLB header missing")
    magic, version, length = struct.unpack_from("<4sII", b)
    require(magic == b"glTF" and version == 2 and length == len(b), "Bad GLB header")
    n, kind = struct.unpack_from("<I4s", b, 12)
    require(kind == b"JSON" and n <= len(b) - 28, "Bad GLB JSON chunk")
    doc = json.loads(b[20:20+n])
    nbin, kind = struct.unpack_from("<I4s", b, 20+n)
    binary = b[28+n:]
    require(kind == b"BIN\x00" and nbin == len(binary), "Bad GLB BIN chunk")
    primitive = doc["meshes"][0]["primitives"][0]
    acc = doc["accessors"][primitive["attributes"]["POSITION"]]
    view = doc["bufferViews"][acc["bufferView"]]
    require(acc["type"] == "VEC3" and acc["componentType"] == 5126 and acc["count"] > 0
            and view["buffer"] == 0 and "sparse" not in acc, "Unexpected GLB position schema")
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride", 12)
    stop = start + (acc["count"] - 1)*stride + 12
    require(stride >= 12 and start >= 0 and stop <= min(len(binary),
            view.get("byteOffset", 0) + view["byteLength"]), "GLB position data out of bounds")
    pts = [struct.unpack_from("<3f", binary, start+i*stride) for i in range(acc["count"])]
    require(all(math.isfinite(x) for p in pts for x in p), "Nonfinite GLB coordinates")
    require(near(tuple(min(p[k] for p in pts) for k in range(3)), (-.032, 0, -.021), 1e-6),
            "GLB lower bounds do not match metres/Y-up")
    require(near(tuple(max(p[k] for p in pts) for k in range(3)), (.032, .018, .021), 1e-6),
            "GLB upper bounds do not match metres/Y-up")


def check_3mf(path):
    with zipfile.ZipFile(path) as z:
        name = "3D/3dmodel.model"
        require(z.getinfo(name).file_size < 1_000_000, "Unexpectedly large fixture model")
        require(z.testzip() is None, "3MF ZIP CRC failed")
        model = ET.fromstring(z.read(name))
    require(model.attrib.get("unit") == "millimeter", "3MF unit not mm")
    vertices = [tuple(float(v.attrib[k]) for k in ("x", "y", "z"))
                for v in model.findall(".//{*}vertex")]
    require(vertices and near(tuple(max(v[i] for v in vertices) - min(v[i] for v in vertices)
                                    for i in range(3)), (64, 42, 18), 1e-5), "3MF size wrong")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory
    triangles = check_stl(root / "tray.stl")
    check_glb(root / "tray.glb")
    check_3mf(root / "tray.3mf")
    obj = (root / "tray.obj").read_text(encoding="utf-8")
    require(any(s.startswith("v ") for s in obj.splitlines())
            and any(s.startswith("f ") for s in obj.splitlines()), "Missing OBJ geometry")
    step = (root / "tray.step").read_text(encoding="utf-8")
    require(step.startswith("ISO-10303-21;") and "END-ISO-10303-21;" in step, "Bad STEP envelope")
    png = (root / "tray.png").read_bytes()
    require(png[:8] == b"\x89PNG\r\n\x1a\n" and png[12:16] == b"IHDR"
            and struct.unpack_from(">II", png, 16) == (768, 768), "Bad preview PNG header")
    require(ET.parse(root / "tray.svg").getroot().tag.endswith("}svg"), "Bad blueprint SVG")
    print(f"Fixture: {triangles} STL triangles, 64 × 42 × 18 mm, nominal volume 17064 mm³")
    print("PASS: tray exports; STL manifold, dimensions and volume; GLB scale/axes; 3MF unit")


if __name__ == "__main__":
    main()
