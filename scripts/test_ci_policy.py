"""Read-only fixture for the Skills library workflow and evidence decisions.

This is not a CI router or a tool for setting provider statuses. It exercises
the conservative qualification rules in README.md against synthetic receipts.
"""
from copy import deepcopy
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/validate-agent-skills.yml"
WORKFLOW_NAME = "Validate agent skills"
LINUX_CHECK = "ubuntu-latest"
REQUIRED_COMMANDS = (
    "python -m pip install --require-hashes --only-binary=:all: -r requirements-validation.txt",
    "python -m pip check",
    "python -m pip list --format=freeze",
    "python scripts/validate_skills.py",
    "python scripts/test_install_skills.py",
    "python scripts/validate_marketplace.py",
    "python scripts/build_marketplace.py --check",
    "python scripts/test_marketplace.py",
    "python -B skills/software-dev/showcase-handoff/references/two-gate-fixture.py",
    "python -B scripts/run_field_guide_contract_fixtures.py",
    "python -B skills/monitoring/bambu-p2s/scripts/test_plugin.py",
    "python -B scripts/test_workbench_contract_runner.py",
    "python -B scripts/run_workbench_contract_fixtures.py",
    "python -B scripts/run_ux_learning_fixtures.py",
    "node skills/creative/gestures/scripts/test-gesture-policy.mjs",
    "python -B skills/software-dev/context-engineering/scripts/test_restart_receipt.py",
    "python -B skills/software-dev/performance-optimization/scripts/test_reference_integrity.py",
    "node --test scripts/test_coding_examples.mjs",
    "python -B scripts/run_game_production_fixtures.py",
    "python -B skills/productivity/youtube-transcript/scripts/test_offline.py",
    "python -B scripts/test_ci_policy.py",
)


def qualification_decision(current, receipt):
    """Assess an already recorded synthetic Linux check; never fabricate one."""
    if not receipt:
        return "fresh_linux_required"
    # Same relevant inputs/tree alone cannot certify a different PR or push.
    fields = ("head", "tree", "workflow_inputs", "event", "context")
    if any(current.get(k) is None or current.get(k) != receipt.get(k) for k in fields):
        return "fresh_linux_required"
    if receipt.get("check") != LINUX_CHECK or receipt.get("runner_os") != "Linux":
        return "fresh_linux_required"
    if receipt.get("state") != "completed":
        return "wait_for_actual_result"
    conclusion = receipt.get("conclusion")
    if conclusion == "cancelled" and not receipt.get("runner_assigned") and not receipt.get("executed_steps"):
        return "unqualified_no_execution"
    if conclusion == "failure":
        return "failed_inspect_actual_evidence"
    if conclusion != "success":
        return "unqualified_incomplete"
    if not receipt.get("runner_assigned"):
        return "unqualified_incomplete"
    if not set(REQUIRED_COMMANDS).issubset(receipt.get("successful_commands", [])):
        return "unqualified_incomplete"
    # A separate required provider check is never satisfied by our own claim.
    if set(current.get("provider_required_contexts", [])) - set(receipt.get("provider_verified_contexts", [])):
        return "blocked_required_context"
    return "reuse_exact_completed_linux_result"


class LinuxWorkflowFixture(unittest.TestCase):
    def setUp(self):
        self.workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))

    def test_single_linux_context_preserves_trigger_semantics(self):
        self.assertEqual(self.workflow["name"], WORKFLOW_NAME)
        events = self.workflow.get("on", self.workflow.get(True))
        self.assertEqual(events, {"pull_request": None, "push": {"branches": ["main"]}})
        self.assertEqual(set(self.workflow["jobs"]), {"validate"})
        job = self.workflow["jobs"]["validate"]
        self.assertEqual(job["name"], LINUX_CHECK)
        self.assertEqual(job["runs-on"], LINUX_CHECK)
        self.assertNotIn("strategy", job)
        self.assertNotIn("if", job)
        self.assertNotIn("continue-on-error", job)
        self.assertNotIn("concurrency", self.workflow)

    def test_field_guide_wrapper_preserves_existing_fixture(self):
        from run_field_guide_contract_fixtures import FIXTURES
        self.assertIn("test_release_coverage.py", FIXTURES)
        self.assertIn("test_release_lifecycle.py", FIXTURES)

    def test_pins_least_privilege_and_every_existing_check(self):
        self.assertEqual(self.workflow["permissions"], {"contents": "read"})
        steps = self.workflow["jobs"]["validate"]["steps"]
        actions = [s for s in steps if "uses" in s]
        self.assertEqual(len(actions), 2)
        for s in actions:
            self.assertRegex(s["uses"], r"^actions/(?:checkout|setup-python)@[0-9a-f]{40}$")
            self.assertNotIn("if", s)
        self.assertEqual(actions[0]["with"], {"persist-credentials": False})
        self.assertEqual(actions[1]["with"], {"python-version": "3.12"})
        self.assertTrue(any("venv.create(root, with_pip=True)" in step.get("run", "") for step in steps))
        actual = [command.strip() for step in steps for command in step.get("run", "").splitlines()]
        for check in REQUIRED_COMMANDS:
            with self.subTest(check=check):
                self.assertEqual(actual.count(check), 1)
        for step in steps:
            self.assertNotIn("continue-on-error", step)
            self.assertNotIn("if", step)


class ReusableTemplateRuntimeFixture(unittest.TestCase):
    def test_templates_and_examples_use_verified_immutable_action_runtime_pins(self):
        # Offline snapshot of the qualified release commits. Update only after
        # checking exact upstream action metadata and composite descendants;
        # keeping the fixture offline makes ordinary CI reproducible.
        qualified = {
            "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
            "actions/setup-node": "8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce",
            "actions/setup-python": "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
            "docker/login-action": "8aa5831fb8d48d8f76594c7ddde61ae58019f550",
            "docker/metadata-action": "dc802804100637a589fabce1cb79ff13a1411302",
            "docker/build-push-action": "c3c9e263c25d99ce0380d002d59b67737d91b0dc",
            "codecov/codecov-action": "84b928902c8a96b3233d9019a0c1384c2a593d32",  # Node 24 descendants
            "github/codeql-action/upload-sarif": "536ab0cf61cdc964bbc218ac93b5274e7c297b2c",
            "github/codeql-action/init": "536ab0cf61cdc964bbc218ac93b5274e7c297b2c",
            "github/codeql-action/analyze": "536ab0cf61cdc964bbc218ac93b5274e7c297b2c",
            "aquasecurity/trivy-action": "ed142fd0673e97e23eac54620cfb913e5ce36c25",  # Node 24 descendants
            "gitleaks/gitleaks-action": "e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e",
            "bridgecrewio/checkov-action": "eefa087739fe265b796c25a602def48679ad1b8f",  # Docker, not JavaScript
        }
        actual = set()
        for name in ("github-actions-templates", "ci-security-pipeline"):
            package = ROOT / "skills/devops" / name
            for path in [package / "SKILL.md", *sorted((package / "templates").glob("*.yml"))]:
                text = path.read_text(encoding="utf-8")
                if path.suffix == ".yml":
                    # Catch syntactically broken workflows in the same fixture.
                    yaml.safe_load(text)
                for action, ref in re.findall(r"(?m)\buses:\s*([\w./-]+)@([^\s#]+)", text):
                    with self.subTest(path=path.name, action=action):
                        self.assertIn(action, qualified)
                        self.assertRegex(ref, r"^[0-9a-f]{40}$")
                        self.assertEqual(ref, qualified[action])
                    actual.add(action)
        self.assertEqual(actual, set(qualified))


class QualificationFixture(unittest.TestCase):
    def setUp(self):
        self.current = {
            "head": "synthetic-head", "tree": "synthetic-tree",
            "workflow_inputs": "synthetic-inputs", "event": "pull_request",
            "context": "pr:1", "provider_required_contexts": [LINUX_CHECK],
        }
        self.receipt = {
            **self.current, "check": LINUX_CHECK, "runner_os": "Linux",
            "state": "completed", "conclusion": "success", "runner_assigned": True,
            "executed_steps": 18, "successful_commands": list(REQUIRED_COMMANDS),
            "provider_verified_contexts": [LINUX_CHECK],
        }

    def test_relevant_or_docs_only_changes_get_one_fresh_linux_run(self):
        for paths in (["skills/example/SKILL.md"], ["README.md"], [".github/workflows/a.yml"]):
            with self.subTest(paths=paths):
                current = dict(self.current, changed_paths=paths)
                self.assertEqual(qualification_decision(current, None), "fresh_linux_required")

    def test_exact_existing_result_no_redundant_manual_rerun(self):
        self.assertEqual(qualification_decision(self.current, self.receipt),
                         "reuse_exact_completed_linux_result")

    def test_identical_tree_merge_push_and_distinct_collaborator_context(self):
        for changed in (
            {"head": "merge-commit", "event": "push", "context": "main"},
            {"head": "direct-push", "tree": "new-tree", "event": "push", "context": "main"},
            {"context": "pr:another-collaborator"},
            {"workflow_inputs": "changed-lock-or-test"},
            {"tree": "changed-source"},
        ):
            with self.subTest(changed=changed):
                self.assertEqual(qualification_decision(dict(self.current, **changed), self.receipt),
                                 "fresh_linux_required")

    def test_cancelled_no_execution_vs_failure_and_uncertain_interruption(self):
        no_execution = dict(self.receipt, conclusion="cancelled", runner_assigned=False, executed_steps=0)
        failed = dict(self.receipt, conclusion="failure")
        uncertain = dict(self.receipt, conclusion="cancelled", runner_assigned=True, executed_steps=3)
        self.assertEqual(qualification_decision(self.current, no_execution), "unqualified_no_execution")
        self.assertEqual(qualification_decision(self.current, failed), "failed_inspect_actual_evidence")
        self.assertEqual(qualification_decision(self.current, uncertain), "unqualified_incomplete")

    def test_missing_complete_workbench_fixture_runner_cannot_pass(self):
        for command in ("python -B scripts/test_workbench_contract_runner.py",
                        "python -B scripts/run_workbench_contract_fixtures.py"):
            with self.subTest(command=command):
                partial = deepcopy(self.receipt)
                partial["successful_commands"].remove(command)
                self.assertEqual(qualification_decision(self.current, partial), "unqualified_incomplete")

    def test_missing_ux_learning_fixture_cannot_pass(self):
        partial = deepcopy(self.receipt)
        partial["successful_commands"].remove("python -B scripts/run_ux_learning_fixtures.py")
        self.assertEqual(qualification_decision(self.current, partial), "unqualified_incomplete")

    def test_missing_offline_transcript_suite_cannot_pass(self):
        partial = deepcopy(self.receipt)
        partial["successful_commands"].remove("python -B skills/productivity/youtube-transcript/scripts/test_offline.py")
        self.assertEqual(qualification_decision(self.current, partial), "unqualified_incomplete")

    def test_pending_or_missing_commands_and_provider_context_cannot_pass(self):
        self.assertEqual(qualification_decision(self.current, dict(self.receipt, state="in_progress")),
                         "wait_for_actual_result")
        partial = deepcopy(self.receipt)
        partial["successful_commands"].pop()
        self.assertEqual(qualification_decision(self.current, partial), "unqualified_incomplete")
        required = dict(self.current, provider_required_contexts=[LINUX_CHECK, "separate-required-check"])
        self.assertEqual(qualification_decision(required, self.receipt), "blocked_required_context")
        mac = dict(self.receipt, runner_os="macOS")
        self.assertEqual(qualification_decision(self.current, mac), "fresh_linux_required")


if __name__ == "__main__":
    unittest.main(verbosity=2)
