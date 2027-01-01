"""Run all six explicitly reviewed fictional game-production examples in each package form."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "game-production-direction", "game-vertical-slice-prototyping", "game-combat-feel-lab",
    "game-playtesting", "branching-narrative-state", "game-art-audio-direction",
)


def contents(path):
    files = {}
    for p in path.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Unexpected link: {p}")
        if p.is_file() and "__pycache__" not in p.parts:
            files[p.relative_to(path).as_posix()] = p.read_bytes()
    return files


def main():
    with tempfile.TemporaryDirectory(prefix="game-production-fixtures-") as tmp:
        workspace = Path(tmp)
        for name in SKILLS:
            subprocess.run([sys.executable, "-B", str(ROOT/"scripts/install_skills.py"),
                            "--agent", "codex", "--workspace", str(workspace), "--skill", name],
                           cwd=ROOT, check=True)
            canonical = ROOT/"skills/software-dev"/name
            generated = ROOT/"marketplace-suites/game-development/skills"/name
            installed = workspace/".agents/skills"/name
            expected = contents(canonical)
            for label, p in (("canonical", canonical), ("generated", generated), ("installed", installed)):
                comparison = {k:v for k,v in expected.items() if not k.startswith(".codex-plugin/")} if label == "installed" else expected
                if contents(p) != comparison:
                    raise ValueError(f"{name}/{label}: package bytes differ")
                fixtures = sorted(f.relative_to(p).as_posix() for f in (p/"scripts").rglob("test_*.py"))
                if fixtures != ["scripts/test_example.py"]:
                    raise ValueError(f"{name}/{label}: unexpected or missing fixture {fixtures!r}")
                print(f"[{label}] {name}", flush=True)
                subprocess.run([sys.executable, "-B", str(p/"scripts/test_example.py")], cwd=p, check=True)
    print(f"{len(SKILLS)} game production skills x 3 exact package forms verified", flush=True)


if __name__ == "__main__":
    main()
