#!/usr/bin/env python3
"""Create an unexecuted notebook from the bundled experiment/tutorial template."""
import argparse
import json
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"


def make_notebook(kind, title):
    if kind not in ("experiment", "tutorial"):
        raise ValueError("Unknown notebook kind")
    notebook = json.loads((TEMPLATES / f"{kind}-template.ipynb").read_text(encoding="utf-8"))
    # Title remains Markdown data, never interpolated into executable code.
    if not title.strip() or "\n" in title or "\r" in title:
        raise ValueError("Choose a nonempty single-line notebook title")
    first = notebook["cells"][0]
    first["source"] = [line.replace("{{TITLE}}", title) for line in first["source"]]
    return notebook


def write_notebook(out, kind, title):
    target = Path(out)
    if target.suffix.lower() != ".ipynb":
        raise ValueError("Output must have .ipynb suffix")
    notebook = make_notebook(kind, title)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: existing files and symlinks are not overwritten.
    with target.open("x", encoding="utf-8") as handle:
        json.dump(notebook, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", required=True, choices=["experiment", "tutorial"])
    parser.add_argument("--title", required=True)
    parser.add_argument("--out", required=True, help="New output path (.ipynb)")
    args = parser.parse_args()
    try:
        write_notebook(args.out, args.kind, args.title)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Notebook creation failed: {error}\n")
    print(f"Created {args.kind} notebook: {args.out}")


if __name__ == "__main__":
    main()
