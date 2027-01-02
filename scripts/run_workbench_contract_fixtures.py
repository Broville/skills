"""Run the reviewed offline Workbench contract fixtures from all package forms."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "skills/software-dev/workbench"
GENERATED = ROOT / "marketplace-suites/software-engineering/skills/workbench"
# New fixtures require an explicit inventory update, so they cannot silently
# escape this check (or be inadvertently executed simply by adding a file).
REVIEWED_FIXTURES = (
    "test_approval_handoff_recovery_contract.py",
    "test_auto_batch_contract.py",
    "test_capture_notes_history_contract.py",
    "test_check_sites_bundle.py",
    "test_ci_monitoring_contract.py",
    "test_ci_routing_contract.py",
    "test_compact_context_contract.py",
    "test_delivery_practice_contract.py",
    "test_duplicate_preflight_contract.py",
    "test_emergency_recovery_contract.py",
    "test_evidence_only_contract.py",
    "test_github_connection_contract.py",
    "test_guide_adoption_contract.py",
    "test_guide_inventory_contract.py",
    "test_native_client_contract.py",
    "test_native_update_contract.py",
    "test_nine_phase_workflow_contract.py",
    "test_owner_decisions_contract.py",
    "test_owner_facing_contract.py",
    "test_parallel_wave_contract.py",
    "test_planned_batch_contract.py",
    "test_post_pm_release_contract.py",
    "test_reconciliation_contract.py",
    "test_rest_agent_access_contract.py",
    "test_retirement_contract.py",
    "test_skill_startup_refresh_contract.py",
    "test_status_catalog_contract.py",
    "test_workshop_chat_contract.py",
)


def inventory(package):
    scripts = package / "scripts"
    found = {p.relative_to(scripts).as_posix() for p in scripts.rglob("test_*.py")}
    expected = set(REVIEWED_FIXTURES)
    if found != expected:
        raise ValueError(f"{package}: missing={sorted(expected-found)} unexpected={sorted(found-expected)}")
    for name in REVIEWED_FIXTURES:
        p = scripts / name
        if not p.is_file() or p.is_symlink():
            raise ValueError(f"Not a regular fixture: {p}")
    return tuple(scripts / name for name in REVIEWED_FIXTURES)


def package_bytes(package):
    """Compare actual distributed files, ignoring Python's ephemeral bytecode."""
    files = {}
    for p in package.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Unexpected package symlink: {p}")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            files[p.relative_to(package).as_posix()] = p.read_bytes()
    return files


def verify_forms(canonical, forms):
    expected = package_bytes(canonical)
    for name, package in forms:
        inventory(package)
        # The standard discovery installer deliberately excludes root plugin
        # metadata; all runtime skill files must still be byte-identical.
        comparison = ({k: v for k, v in expected.items() if not k.startswith(".codex-plugin/")}
                      if name == "installed" else expected)
        if package_bytes(package) != comparison:
            raise ValueError(f"{name}: Workbench package bytes differ from canonical")


def run_form(label, package, runner=subprocess.run):
    fixtures = inventory(package)
    for fixture in fixtures:
        print(f"[{label}] {fixture.name}", flush=True)
        runner([sys.executable, "-B", str(fixture)], cwd=package, check=True)
    print(f"[{label}] {len(fixtures)} reviewed fixture scripts passed", flush=True)


def main():
    inventory(CANONICAL)
    with tempfile.TemporaryDirectory(prefix="workbench-contract-installed-") as tmp:
        workspace = Path(tmp)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/install_skills.py"),
                        "--agent", "codex", "--workspace", str(workspace),
                        "--skill", "workbench"], cwd=ROOT, check=True)
        installed = workspace / ".agents/skills/workbench"
        forms = [("canonical", CANONICAL), ("generated", GENERATED), ("installed", installed)]
        verify_forms(CANONICAL, forms)
        for label, package in forms:
            run_form(label, package)
    print(f"Workbench contract coverage: {len(REVIEWED_FIXTURES)} fixtures x 3 exact package forms", flush=True)


if __name__ == "__main__":
    main()
