"""Synthetic competing-team and legacy contract checks, not live provider proof."""
from dataclasses import replace
from threading import Barrier, Lock, Thread
import unittest
from nine_phase_policy import (Capability, Claim, GATES, PHASES, automation_settings,
                              intake_next, qualification_path, workflow_path, next_release_step)


class SyntheticCAS:
    """A fictional atomic coordinator used only to model required invariants."""
    def __init__(self):
        self.revision = 0
        self.claim = None
        self.lock = Lock()

    def acquire(self, expected, team, candidate, target="shared"):
        with self.lock:
            if self.revision != expected or self.claim is not None:
                return None
            self.revision += 1
            self.claim = Claim(target, team, candidate, f"fictional-{self.revision}", self.revision)
            return self.claim

    def relinquish(self, exact, *, safe):
        with self.lock:
            if not safe or self.claim != exact:
                return False
            self.claim = None
            self.revision += 1
            return True


class NinePhaseContract(unittest.TestCase):
    def test_exact_phases_and_two_gates(self):
        self.assertEqual(len(PHASES), 9)
        self.assertEqual(GATES, ("Issue Draft Approval", "PM Testing Approval"))

    def test_pending_product_preserves_legacy_and_blocks_new_team(self):
        absent = Capability()
        self.assertEqual(workflow_path(absent, started=True, existing_version="v1", multiple_teams=False, shared_target_requires_lock=False), "retain_v1")
        self.assertEqual(workflow_path(absent, started=False, existing_version="", multiple_teams=False, shared_target_requires_lock=False), "legacy_v1")
        self.assertEqual(workflow_path(absent, started=False, existing_version="", multiple_teams=True, shared_target_requires_lock=True), "blocked_shared_release_coordination")
        self.assertEqual(workflow_path(absent, started=True, existing_version="v1", multiple_teams=False, shared_target_requires_lock=True), "blocked_shared_release_coordination")

    def test_verified_future_coordination_preserves_existing_approvals_and_source_only(self):
        target = Capability(workflow_verified=True, team_claims_verified=True, release_coordinator_verified=True)
        self.assertEqual(workflow_path(target, started=False, existing_version="", multiple_teams=True, shared_target_requires_lock=True, staging_exists=False), "nine_phase")
        self.assertEqual(workflow_path(target, started=False, existing_version="", multiple_teams=True, shared_target_requires_lock=True, staging_exists=True), "blocked_independent_team")
        current = dict(started=True, existing_version="v1", multiple_teams=False, shared_target_requires_lock=True)
        self.assertEqual(workflow_path(target, **current), "blocked_unverified_legacy_release_bridge")
        self.assertEqual(workflow_path(target, **current, legacy_release_bridge_verified=True), "retain_v1")

    def test_optional_settings_preserve_explicit_off(self):
        existing = {"autoImplementation": False, "autoOrder": False}
        self.assertEqual(automation_settings(existing, new_registration=False, defaults_verified=True), existing)
        self.assertEqual(automation_settings(existing, new_registration=True, defaults_verified=False), existing)
        self.assertEqual(automation_settings(existing, new_registration=True, defaults_verified=True),
                         {**existing, "autoBatch": True})

    def test_clear_intent_duplicate_gate_and_lookup_fence(self):
        params = dict(intends_draft=False, ambiguity=False, duplicate="distinct", approved=False,
                      creation_reserved=False, uncertain_create=False)
        self.assertEqual(intake_next(**params), "capture_ideation")
        self.assertEqual(intake_next(**{**params, "intends_draft": True}), "prepare_exact_draft")
        self.assertEqual(intake_next(**{**params, "intends_draft": True, "ambiguity": True}), "clarify")
        self.assertEqual(intake_next(**{**params, "intends_draft": True, "approved": True, "duplicate": "unavailable"}), "reconcile_duplicate_or_unavailable")
        self.assertEqual(intake_next(**{**params, "intends_draft": True, "approved": True}), "reserve_once_after_fresh_recheck")
        self.assertEqual(intake_next(**{**params, "uncertain_create": True}), "lookup_only")

    def test_qa_always_optional_environment_and_guide(self):
        self.assertEqual(qualification_path(evidence_only=True, staging_exists=False, guide_exists=False), ("actual_read_only_evidence", GATES[1]))
        for staging in (False, True):
            for guide in (False, True):
                stages = qualification_path(evidence_only=False, staging_exists=staging, guide_exists=guide)
                self.assertIn("QA", stages)
                self.assertEqual("Staging QA" in stages, staging)
                self.assertEqual(any("Guide" in s for s in stages), guide)
                self.assertEqual(stages[-1], GATES[1])

    def test_two_teams_simultaneous_cas_one_winner(self):
        c = SyntheticCAS(); start = Barrier(2); results = []
        def contend(team):
            rev = c.revision
            start.wait()
            results.append(c.acquire(rev, team, team+"-sha"))
        workers = [Thread(target=contend, args=(team,)) for team in ("alpha", "beta")]
        for w in workers: w.start()
        for w in workers: w.join()
        winner = next(r for r in results if r is not None)
        self.assertEqual(sum(r is not None for r in results), 1)
        self.assertFalse(c.relinquish(winner, safe=False))  # failed release cannot be stolen
        self.assertIsNone(c.acquire(c.revision, "other", "other-sha"))
        self.assertTrue(c.relinquish(winner, safe=True))
        replacement = c.acquire(c.revision, "other", "new-sha")
        self.assertIsNotNone(replacement)
        self.assertFalse(c.relinquish(winner, safe=True))  # stale old token cannot clear new claim

    def test_release_wait_repair_and_gate_invalidation(self):
        c = SyntheticCAS(); claim = c.acquire(0, "alpha", "sha")
        p = dict(claim=claim, actual_claim=claim, target="shared", team="alpha", candidate="sha",
                 approved_candidate="sha", coordinator_verified=True, shared_target=True,
                 base_current=True, expanded_scope=False, required_checks_passed=True,
                 release_verified=False, guide_applicable=True, guide_verified=False)
        self.assertEqual(next_release_step(**p), "normal_guarded_release")
        cases = [
            ({"coordinator_verified": False}, "blocked_unverified_coordinator"),
            ({"team": "beta"}, "wait_exact_claim"),
            ({"actual_claim": replace(claim, revision=99)}, "wait_exact_claim"),
            ({"base_current": False}, "sdd_light_tdd_light_requalify_recheck"),
            ({"approved_candidate": "old"}, "relinquish_then_requalify_and_pm_testing"),
            ({"expanded_scope": True}, "relinquish_then_refine_and_draft"),
            ({"required_checks_passed": False}, "hold_required_checks"),
            ({"release_verified": True}, "retain_until_release_guide_verified"),
            ({"release_verified": True, "guide_verified": True}, "record_verified_completion_and_release_claim"),
        ]
        for overrides, expected in cases:
            self.assertEqual(next_release_step(**{**p, **overrides}), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
