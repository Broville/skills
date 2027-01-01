"""Offline decision model for the intended workflow, never an execution permit.

Values represent independently observed evidence in a fictional fixture; the
deployed product/provider must establish and enforce real grants and CAS.
"""
from dataclasses import dataclass
from typing import Optional

GATES = ("Issue Draft Approval", "PM Testing Approval")
PHASES = (
    "Ideation", "Refine And Draft", "Create And Queue", "Plan And Implement",
    "Verify And Qualify", "Production Release", "Verify Release",
    "Close Issue", "Cleanup And Continue",
)


@dataclass(frozen=True)
class Capability:
    workflow_verified: bool = False
    team_claims_verified: bool = False
    release_coordinator_verified: bool = False
    isolated_staging_verified: bool = False


def workflow_path(capability: Capability, *, started: bool, existing_version: str,
                  multiple_teams: bool, shared_target_requires_lock: bool,
                  staging_exists: bool = True, legacy_release_bridge_verified: bool = False) -> str:
    # Existing scoped work keeps exact plan/history even during an upgrade.
    if shared_target_requires_lock and not (capability.workflow_verified and capability.release_coordinator_verified):
        return "blocked_shared_release_coordination"
    if started:
        if existing_version == "v1" and shared_target_requires_lock and not legacy_release_bridge_verified:
            return "blocked_unverified_legacy_release_bridge"
        if existing_version == "v1" or (existing_version == "nine_phase" and capability.workflow_verified):
            return "retain_" + existing_version
        return "blocked_unknown_existing_contract"
    if not capability.workflow_verified:
        return "blocked_independent_team" if multiple_teams else "legacy_v1"
    if multiple_teams and not (capability.team_claims_verified and capability.release_coordinator_verified
                               and (not staging_exists or capability.isolated_staging_verified)):
        return "blocked_independent_team"
    return "nine_phase"


def automation_settings(current: dict, *, new_registration: bool, defaults_verified: bool) -> dict:
    """Model verified defaults only; never write an owner setting."""
    result = dict(current)
    if new_registration and defaults_verified:
        for key in ("autoImplementation", "autoOrder", "autoBatch"):
            result.setdefault(key, True)
    return result


def intake_next(*, intends_draft: bool, ambiguity: bool, duplicate: str,
                approved: bool, creation_reserved: bool, uncertain_create: bool) -> str:
    if uncertain_create or creation_reserved:
        return "lookup_only"
    if not intends_draft:
        return "capture_ideation"
    if ambiguity:
        return "clarify"
    if duplicate != "distinct":
        return "reconcile_duplicate_or_unavailable"
    return "reserve_once_after_fresh_recheck" if approved else "prepare_exact_draft"


def qualification_path(*, evidence_only: bool, staging_exists: bool, guide_exists: bool) -> tuple:
    if evidence_only:
        return ("actual_read_only_evidence", GATES[1])
    stages = ["PR", "CI", "QA"]
    if staging_exists:
        stages.append("Staging QA")
    if guide_exists:
        stages.append("Staging Field Guide" if staging_exists else "Source Field Guide")
    return (*stages, "Showcase", GATES[1])


@dataclass(frozen=True)
class Claim:
    target: str
    team: str
    candidate: str
    token: str
    revision: int


def next_release_step(*, claim: Optional[Claim], actual_claim: Optional[Claim], target: str,
                      team: str, candidate: str, approved_candidate: str,
                      coordinator_verified: bool, shared_target: bool,
                      base_current: bool, expanded_scope: bool,
                      required_checks_passed: bool, release_verified: bool,
                      guide_applicable: bool, guide_verified: bool) -> str:
    """Return a recommendation, not a grant. Recheck at the actual provider."""
    if shared_target and not coordinator_verified:
        return "blocked_unverified_coordinator"
    if shared_target and (claim is None or claim != actual_claim or
                          (claim.target, claim.team, claim.candidate) != (target, team, candidate)):
        return "wait_exact_claim"
    if expanded_scope:
        return "relinquish_then_refine_and_draft"
    if candidate != approved_candidate:
        return "relinquish_then_requalify_and_pm_testing"
    if not base_current:
        return "sdd_light_tdd_light_requalify_recheck"
    if not required_checks_passed:
        return "hold_required_checks"
    if not release_verified:
        return "normal_guarded_release"
    if guide_applicable and not guide_verified:
        return "retain_until_release_guide_verified"
    return "record_verified_completion_and_release_claim"
