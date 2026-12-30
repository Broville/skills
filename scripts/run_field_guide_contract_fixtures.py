"""Run reviewed Field Guide offline qualification across exact package forms."""
from pathlib import Path
import subprocess
import sys
import tempfile
from run_workbench_contract_fixtures import package_bytes

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "skills/software-dev/development-field-guide"
GENERATED = ROOT / "marketplace-suites/design/skills/development-field-guide"
FIXTURES = ("test_release_coverage.py", "test_release_lifecycle.py", "test_navigation_hierarchy.py")


def main():
    with tempfile.TemporaryDirectory(prefix="field-guide-installed-") as tmp:
        workspace = Path(tmp)
        subprocess.run([sys.executable,"-B",str(ROOT/"scripts/install_skills.py"),"--agent","codex","--workspace",str(workspace),"--skill","development-field-guide"],cwd=ROOT,check=True)
        installed=workspace/".agents/skills/development-field-guide"
        expected=package_bytes(CANONICAL)
        for label, package in (("canonical",CANONICAL),("generated",GENERATED),("installed",installed)):
            comparison={k:v for k,v in expected.items() if not k.startswith(".codex-plugin/")} if label=="installed" else expected
            if package_bytes(package)!=comparison:
                raise ValueError(f"{label}: Field Guide package bytes differ from canonical")
            for fixture in FIXTURES:
                print(f"[{label}] {fixture}",flush=True)
                subprocess.run([sys.executable,"-B",str(package/"scripts"/fixture)],cwd=package,check=True)
    print(f"Field Guide qualification: {len(FIXTURES)} reviewed fixtures x 3 exact package forms.",flush=True)


if __name__=="__main__":main()
