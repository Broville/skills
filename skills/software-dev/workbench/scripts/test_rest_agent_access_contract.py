"""Offline synthetic REST guidance examples, not a live client or authority."""
from pathlib import Path
import unittest


def transport(*, available, authorized, preset, operation, legacy_authorized=False, same_identity=False):
    if not available:
        return "legacy_compatible" if legacy_authorized and same_identity else "checkpoint"
    if not authorized:
        return "deny"
    if operation in {"human_approve","human_reject","credentials","owner_action","provider_write"}:
        return "deny"
    if preset in {"read_only","full_agent"} and operation=="read":
        return "read"
    if preset=="full_agent" and operation in {"intake","typed_report","scoped_evidence"}:
        return operation
    return "deny"


def issue_key(*, kind, expiry, no_expiration=False):
    """Owner-side validation example; never creates credentials."""
    if kind=="personal":
        return bool(expiry and 0<expiry<=365 and not no_expiration)
    return kind=="service" and (bool(expiry and expiry>0) != bool(no_expiration))


def new_intake(*, key, body, revision, expected, previous=None):
    if not key or not body:
        return "invalid"
    if previous is not None:
        return "replay" if previous==(key,body) else "conflict"
    if expected is None:
        return "428"
    return "propose_only" if revision==expected else "409"


def report(*, known_project, typed, same_run, previous=None, identity=None):
    if not known_project or not typed or not same_run:
        return "deny"
    if previous is not None:
        return "replay" if previous==identity else "conflict"
    return "guarded_receipt_only"


def attachment(*, same_actor, same_project, exact_source, sealed=False, abandon=False):
    if not same_actor or not same_project or not exact_source:
        return "deny"
    if abandon:
        return "deny" if sealed else "own_unbound_only"
    return "scoped_evidence"


def response(status, uncertain=False):
    if uncertain:
        return "reconcile_read_only"
    return {401:"stop_credential",403:"verify_scope",404:"verify_capability",409:"reconcile_exact_scope",428:"fresh_revision",429:"hold_retry_after"}.get(status,"inspect_exact_error")


class ContractExamples(unittest.TestCase):
    def test_read_only_mutations_denied(self):
        self.assertEqual(transport(available=True,authorized=True,preset="read_only",operation="read"),"read")
        for op in ("intake","typed_report","scoped_evidence","provider_write"):
            self.assertEqual(transport(available=True,authorized=True,preset="read_only",operation=op),"deny")

    def test_full_agent_guarded_workflow(self):
        for op in ("read","intake","typed_report","scoped_evidence"):
            self.assertEqual(transport(available=True,authorized=True,preset="full_agent",operation=op),op)
        self.assertEqual(report(known_project=True,typed=True,same_run=True),"guarded_receipt_only")

    def test_both_human_gates_and_owner_actions_denied(self):
        for preset in ("read_only","full_agent"):
            for op in ("human_approve","human_reject","credentials","owner_action","provider_write"):
                self.assertEqual(transport(available=True,authorized=True,preset=preset,operation=op),"deny")

    def test_legacy_never_upgraded(self):
        self.assertEqual(transport(available=True,authorized=True,preset="legacy",operation="typed_report"),"deny")

    def test_capability_fallback_pinned_identity(self):
        a=dict(available=False,authorized=True,preset="full_agent",operation="read")
        self.assertEqual(transport(**a,legacy_authorized=True,same_identity=True),"legacy_compatible")
        self.assertEqual(transport(**a,legacy_authorized=True,same_identity=False),"checkpoint")

    def test_expiration_kind(self):
        self.assertTrue(issue_key(kind="personal",expiry=365))
        self.assertFalse(issue_key(kind="personal",expiry=None,no_expiration=True))
        self.assertTrue(issue_key(kind="service",expiry=None,no_expiration=True))
        self.assertTrue(issue_key(kind="service",expiry=30))
        self.assertFalse(issue_key(kind="service",expiry=None))

    def test_intake_preserves_human_gate_and_revision(self):
        self.assertEqual(new_intake(key="fixture",body="fictional",revision=3,expected=3),"propose_only")
        self.assertEqual(new_intake(key="fixture",body="fictional",revision=3,expected=2),"409")
        self.assertEqual(new_intake(key="fixture",body="fictional",revision=3,expected=None),"428")

    def test_intake_exact_replay(self):
        a=dict(key="fixture",body="fictional",revision=4,expected=3,previous=("fixture","fictional"))
        self.assertEqual(new_intake(**a),"replay")
        self.assertEqual(new_intake(**{**a,"body":"changed"}),"conflict")

    def test_report_scope_and_exact_replay(self):
        a=dict(known_project=True,typed=True,same_run=True,previous=("id","body"),identity=("id","body"))
        self.assertEqual(report(**a),"replay")
        self.assertEqual(report(**{**a,"identity":("id","changed")}),"conflict")
        self.assertEqual(report(**{**a,"same_run":False}),"deny")
        self.assertEqual(report(**{**a,"known_project":False}),"deny")

    def test_scoped_evidence_never_cross_actor_or_source(self):
        a=dict(same_actor=True,same_project=True,exact_source=True)
        self.assertEqual(attachment(**a),"scoped_evidence")
        self.assertEqual(attachment(**{**a,"same_actor":False}),"deny")
        self.assertEqual(attachment(**{**a,"exact_source":False}),"deny")
        self.assertEqual(attachment(**a,abandon=True,sealed=True),"deny")

    def test_error_reconciliation(self):
        self.assertEqual(response(429),"hold_retry_after")
        self.assertEqual(response(409),"reconcile_exact_scope")
        self.assertEqual(response(401),"stop_credential")
        self.assertEqual(response(503,uncertain=True),"reconcile_read_only")
        self.assertEqual(transport(available=True,authorized=False,preset="full_agent",operation="read"),"deny")

    def test_documented_contract_boundaries(self):
        doc=(Path(__file__).resolve().parents[1]/"references/rest-agent-access.md").read_text()
        for phrase in ("exactly one instance-wide preset","No Expiration","Idempotency-Key","If-Match","workflow/reports","Retry-After","exact active issue/batch", "current authenticated worker", "owner Capture are retired", "Older pinned deployments","never a human decision"):
            self.assertIn(phrase,doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
