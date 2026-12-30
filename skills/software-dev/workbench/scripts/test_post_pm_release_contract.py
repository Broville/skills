"""Offline illustrative release handoff checks, not authorization or publishing."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def prepared(plan, receipt):
    return (
        receipt["approved"] and receipt["revision"] == plan["revision"]
        and receipt["candidate"] == plan["candidate"]
        and receipt["current_main_tree"] == plan["tree"]
        and receipt["opening"] == plan["prior_private"]
        and receipt["main"] not in (plan["prior_private"], plan["prior_canonical"])
        and receipt["acl"] == plan["acl"]
        and receipt["target"] == plan["target"]
        and receipt["checks"] == "passed"
        and receipt["overlay_preserved"]
    )

def verified(plan, receipt):
    return (prepared(plan, receipt) and receipt["platform_authorized"]
            and receipt["new_private"] not in (receipt["opening"], receipt["main"], None)
            and receipt["live_canonical"] == receipt["main"]
            and receipt["live_private"] == receipt["new_private"]
            and receipt["version"] and receipt["deployment"]
            and receipt["rollback"] == plan["rollback"]
            and receipt["healthy"] and receipt["owner_only"] and receipt["data_preserved"])

class ReleaseExamples(unittest.TestCase):
    def setUp(self):
        self.plan = dict(revision=3, candidate="C", tree="T", prior_private="P",
                         prior_canonical="A", acl=1, target="fictional", rollback="V1")
        self.receipt = dict(approved=True, revision=3, candidate="C", current_main_tree="T",
                            opening="P", main="M", acl=1, target="fictional", checks="passed",
                            overlay_preserved=True, platform_authorized=True, new_private="N",
                            live_canonical="M", live_private="N", version="V2", deployment="E",
                            rollback="V1", healthy=True, owner_only=True, data_preserved=True)

    def test_fictional_distinct_sources_and_rollback(self):
        self.assertTrue(verified(self.plan, self.receipt))
        for patch in (dict(opening="M"), dict(main="P"), dict(new_private="P"),
                      dict(new_private="M"), dict(live_canonical="A"), dict(rollback="V2")):
            self.assertFalse(verified(self.plan, self.receipt | patch))

    def test_stale_approval_wrong_tree_acl_and_real_platform_boundary(self):
        for patch in (dict(approved=False), dict(revision=2), dict(candidate="old"),
                      dict(current_main_tree="other"), dict(acl=2), dict(target="wrong"),
                      dict(checks="failed"), dict(overlay_preserved=False),
                      dict(platform_authorized=False), dict(data_preserved=False),
                      dict(healthy=False), dict(owner_only=False)):
            self.assertFalse(verified(self.plan, self.receipt | patch))

    def test_documented_receipts(self):
        entry = (ROOT / "SKILL.md").read_text()
        ref = (ROOT / "references/post-pm-release.md").read_text()
        self.assertIn("(references/post-pm-release.md)", entry)
        for term in ("GitHub Issue Draft Approval", "PM Testing Approval", "current-main-after-pm",
                     "pm.merge_scope", "release.record", "priorSiteSourceSha",
                     "priorCanonicalSha", "platform_confirmation", "executionPermit:false",
                     "productionAuthorized:false", "actual provider closure", "last-known-good rollback"):
            self.assertIn(term, ref)

def normal_path(policy, approved, exact_candidate, exact_branch, required_checks,
                explicit_restriction=False, mandatory_blocker=False):
    if not approved or not exact_candidate or not exact_branch or not required_checks:
        return "reconcile"
    if explicit_restriction:
        return "promotion-restricted"
    if mandatory_blocker:
        return "release-blocked"
    if policy == "source-only-after-pm":
        return "merged-qualified-verified"
    if policy in ("current-main-after-pm", "existing-production-after-pm"):
        return "merged-qualified-prepared-publishing-verified"
    return "verify-target"


class UniversalFinalPMExamples(unittest.TestCase):
    def test_halo_style_existing_branch_and_workbench_site(self):
        for policy in ("existing-production-after-pm", "current-main-after-pm"):
            self.assertEqual(normal_path(policy, True, True, True, True),
                             "merged-qualified-prepared-publishing-verified")
        self.assertEqual(normal_path("existing-production-after-pm", True, True, False, True),
                         "reconcile")

    def test_skills_source_only_has_no_production_stage(self):
        self.assertEqual(normal_path("source-only-after-pm", True, True, True, True),
                         "merged-qualified-verified")

    def test_actual_exception_not_extra_gate(self):
        self.assertEqual(normal_path("existing-production-after-pm", True, True, True, True,
                                     explicit_restriction=True), "promotion-restricted")
        self.assertEqual(normal_path("existing-production-after-pm", True, True, True, True,
                                     mandatory_blocker=True), "release-blocked")
        self.assertEqual(normal_path("existing-production-after-pm", True, False, True, True),
                         "reconcile")
        self.assertEqual(normal_path("existing-production-after-pm", True, True, True, False),
                         "reconcile")
        self.assertEqual(normal_path("unknown", True, True, True, True), "verify-target")

    def test_typed_plan_and_receipt_guidance(self):
        ref = (ROOT / "references/post-pm-release.md").read_text()
        for term in ("final routine decision for every project", "existing-production-after-pm",
                     "source-only-after-pm", "normalDeliveryAuthorized:true",
                     "promotionRestricted:true", "distributionVerified:true",
                     "exact branch", "artifactDigest", "accessPreserved",
                     "legacy false/missing", "failed deployment", "no fake completion"):
            self.assertIn(term, ref)

if __name__ == "__main__":
    unittest.main()
