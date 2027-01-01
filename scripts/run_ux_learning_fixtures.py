"""Run the one reviewed UX-learning fixture from exact canonical/generated/installed forms."""
from pathlib import Path
import subprocess
import sys
import tempfile
from run_workbench_contract_fixtures import package_bytes

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "skills/software-dev/ux-first-design"
GENERATED = ROOT / "marketplace-suites/design/skills/ux-first-design"
FIXTURE = "scripts/test_ux_learning_contract.py"


def main():
    canonical_bytes = package_bytes(CANONICAL)
    with tempfile.TemporaryDirectory(prefix="ux-learning-installed-") as tmp:
        root = Path(tmp)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/install_skills.py"),
                        "--agent", "codex", "--workspace", str(root),
                        "--skill", "ux-first-design"], cwd=ROOT, check=True)
        installed = root / ".agents/skills/ux-first-design"
        forms = [("canonical", CANONICAL), ("generated", GENERATED), ("installed", installed)]
        for label, form in forms:
            expected = ({k: v for k, v in canonical_bytes.items() if not k.startswith(".codex-plugin/")}
                        if label == "installed" else canonical_bytes)
            if package_bytes(form) != expected:
                raise ValueError(f"{label}: UX Design package bytes differ")
            print(f"[{label}] {FIXTURE}", flush=True)
            subprocess.run([sys.executable, "-B", str(form / FIXTURE)], cwd=form, check=True)
    print("UX learning: one reviewed offline fixture x three exact package forms", flush=True)


if __name__ == "__main__":
    main()
