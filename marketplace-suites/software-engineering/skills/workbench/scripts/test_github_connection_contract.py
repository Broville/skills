"""Synthetic decision examples for the released GitHub connection guidance.

No HTTP, OAuth exchange, credential, real repo or provider mutation; product
integration evidence remains the released Workbench qualification.
"""
from pathlib import Path
import unittest


def connect_return(*, supported, owner, signed, fresh, user_match, inventory, legacy_known=False):
    if not supported:
        return "compatible_existing_only"
    if owner and signed and fresh and inventory and (user_match or legacy_known):
        return "automatic_verified"
    return "recover_without_binding"


def verify_repo(*, configured, public, legacy_token=False, exact=False, permission=False, active=True):
    if configured:
        return "installation_read_only" if exact and permission and active else "fail_closed"
    return "legacy_read_only" if legacy_token else "public_read_only" if public else "fail_closed"


def throttle(*, read, transient=False, short=False, reset=False, already_retried=False):
    if not read or already_retried:
        return "reconcile_only"
    if transient or short:
        return "retry_failed_get_once"
    return "hold_one_bounded_observation" if reset else "stop_unknown"


def disconnect(*, owner, exact, absence):
    return "clear_exact_local_binding" if owner and exact and absence else "retain_binding"


def forget(*, owner, connections, pending):
    return "local_registration_only" if owner and not connections and not pending else "retain_registration"


class PolicyExamples(unittest.TestCase):
    def test_optional_older_instance(self):
        self.assertEqual(connect_return(supported=False,owner=False,signed=False,fresh=False,user_match=False,inventory=False),"compatible_existing_only")
        self.assertEqual(verify_repo(configured=False,public=True),"public_read_only")

    def test_owner_fresh_unknown_org(self):
        self.assertEqual(connect_return(supported=True,owner=True,signed=True,fresh=True,user_match=True,inventory=True),"automatic_verified")

    def test_wrong_owner_stale_or_unverified_inventory(self):
        good=dict(supported=True,owner=True,signed=True,fresh=True,user_match=True,inventory=True)
        for field in ("owner","signed","fresh","user_match","inventory"):
            with self.subTest(field=field):
                self.assertEqual(connect_return(**{**good,field:False}),"recover_without_binding")

    def test_legacy_known_account_only(self):
        args=dict(supported=True,owner=True,signed=True,fresh=True,user_match=False,inventory=True)
        self.assertEqual(connect_return(**args,legacy_known=True),"automatic_verified")
        self.assertEqual(connect_return(**args),"recover_without_binding")

    def test_exact_read_only_and_no_cross_repo(self):
        self.assertEqual(verify_repo(configured=True,public=True,exact=True,permission=True),"installation_read_only")
        self.assertEqual(verify_repo(configured=True,public=True,exact=False,permission=True),"fail_closed")

    def test_configured_denial_never_falls_back(self):
        for args in (dict(permission=False,active=True),dict(permission=True,active=False)):
            self.assertEqual(verify_repo(configured=True,public=True,legacy_token=True,exact=True,**args),"fail_closed")
        self.assertEqual(verify_repo(configured=False,public=False,legacy_token=True),"legacy_read_only")

    def test_throttle_is_read_only_and_bounded(self):
        self.assertEqual(throttle(read=True,short=True),"retry_failed_get_once")
        self.assertEqual(throttle(read=True,reset=True),"hold_one_bounded_observation")
        self.assertEqual(throttle(read=True,reset=True,already_retried=True),"reconcile_only")
        self.assertEqual(throttle(read=False,transient=True),"reconcile_only")

    def test_disconnect_uncertain_never_clears(self):
        self.assertEqual(disconnect(owner=True,exact=True,absence=True),"clear_exact_local_binding")
        self.assertEqual(disconnect(owner=True,exact=True,absence=False),"retain_binding")
        self.assertEqual(disconnect(owner=False,exact=True,absence=True),"retain_binding")
        self.assertEqual(disconnect(owner=True,exact=False,absence=True),"retain_binding")

    def test_forget_only_local_when_settled(self):
        self.assertEqual(forget(owner=True,connections=0,pending=False),"local_registration_only")
        self.assertEqual(forget(owner=True,connections=1,pending=False),"retain_registration")
        self.assertEqual(forget(owner=True,connections=0,pending=True),"retain_registration")

    def test_documentation_boundary(self):
        doc=(Path(__file__).resolve().parents[1]/"references/github-connection.md").read_text()
        for phrase in ("5,000 requests/hour","both human gates","one exact repository","no second Workbench confirmation","independently authorized GitHub writer","No agent or routine verifier runs either action","fails closed"):
            self.assertIn(phrase,doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
