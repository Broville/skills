"""Offline illustrations of documented routing; no runner invocation or status writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def route(preference, eligible, *, provider_required=False, actual_failure=False,
          exact_success=None, already_pending=False):
    """Illustrative verified eligibility includes enablement, OS, authorization and resources."""
    if actual_failure:
        return "blocked_failure"
    if exact_success and (not provider_required or exact_success == "github_verified_provider"):
        return "reuse"
    if already_pending:
        return "pending"
    for kind in (preference, "local" if preference == "github" else "github"):
        if eligible.get(kind) and (not provider_required or kind == "github"):
            return kind
    return "blocked"


class CIRoutingExamples(unittest.TestCase):
    def test_standard_linux_and_no_native_matrix(self):
        lanes = {"standardLinux": True, "linux": False, "macos": False, "windows": False}
        self.assertEqual([name for name, required in lanes.items() if required], ["standardLinux"])
        self.assertEqual(route("github", dict(github=True, local=True)), "github")
        self.assertEqual(route("local", dict(github=True, local=True)), "local")

    def test_missing_preferred_route_qualified_fallback(self):
        self.assertEqual(route("github", dict(github=False, local=True)), "local")
        self.assertEqual(route("local", dict(github=True, local=False)), "github")
        self.assertEqual(route("local", dict(github=False, local=False)), "blocked")

    def test_actual_failure_and_existing_evidence(self):
        eligible = dict(github=True, local=True)
        self.assertEqual(route("local", eligible, actual_failure=True), "blocked_failure")
        self.assertEqual(route("github", eligible, exact_success="local"), "reuse")
        self.assertEqual(route("github", eligible, already_pending=True), "pending")

    def test_provider_required_check_not_waived(self):
        self.assertEqual(route("local", dict(github=True, local=True),
                               provider_required=True, exact_success="local"), "github")
        self.assertEqual(route("local", dict(github=False, local=True),
                               provider_required=True, exact_success="local"), "blocked")
        self.assertEqual(route("local", dict(github=False, local=True),
                               provider_required=True, exact_success="github_verified_provider"), "reuse")

    def test_doc_routes_authority_and_planner_shape(self):
        entry=(ROOT/"SKILL.md").read_text(encoding="utf-8")
        ref=(ROOT/"references/ci-routing.md").read_text(encoding="utf-8")
        self.assertIn("(references/ci-routing.md)", entry)
        for term in ("project.ciPolicy", "standardLinux", "compatibility", "ci.configure",
                     "policyRevision", "permissionSatisfied", "providerCheckVerified",
                     "requirementsVerified:true", "protected provider-required",
                     "actual test failure", "no execution permit", "Linux-only CI",
                     "no automatic OS matrix", "qualified authorized local",
                     "genuine owner-required decision"):
            self.assertIn(term, ref)


if __name__ == "__main__":
    unittest.main()
