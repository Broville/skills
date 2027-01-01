"""Deterministic fictional host fixture; never updates a real agent install."""
import tempfile
import unittest
from pathlib import Path
from skill_startup_refresh import (Identity, Release, StartupState, OFFICIAL,
                                   package_identity, startup_check)
OLD = Identity("1.26.0", "a" * 64)
NEW = Identity("1.27.0", "b" * 64)


def release(package=NEW, **kw):
    fields = dict(origin=OFFICIAL, skill="workbench", commit="c"*40,
                  tree="d"*40, manifest_digest="e"*64, package=package,
                  compatibility="compatible", verified=True)
    return Release(**(fields | kw))


class Adapter:
    scope = "workbench"
    def __init__(self, *, mismatch=False, fail=False, restore=True):
        self.current=OLD
        self.calls=[]
        self.mismatch=mismatch
        self.fail=fail
        self.restorable=restore
    def prepare(self, candidate):
        self.calls.append("prepare")
        return OLD if self.mismatch else candidate.package
    def activate(self, *, expected, release):
        self.calls.append("activate")
        if self.current != expected:
            return False
        self.current = release.package
        if self.fail:
            raise RuntimeError("fictional uncertain activation")
        return True
    def readback(self):
        self.calls.append("readback")
        return self.current
    def restore(self, *, expected, attempted):
        self.calls.append("restore")
        if not self.restorable:
            return False
        self.current=expected
        return True


class StartupContract(unittest.TestCase):
    def run_check(self, *, state=None, startup="startup-1", installed=OLD,
                  official=release(), signal=None, adapter=None,
                  active=False, allowed=True, known=True):
        state = state if state is not None else StartupState()
        fn = official if callable(official) else lambda: official
        return startup_check(state,startup,installed,known_good=known,active_issue=active,
                             inspect_signal=signal,verify_official=fn,adapter=adapter,
                             install_authorized=allowed)
    def test_same_version_once(self):
        calls=[]
        state=StartupState()
        def read():
            calls.append("official")
            return release(OLD)
        a=Adapter()
        self.assertEqual(self.run_check(state=state,official=read,adapter=a).status,"up_to_date")
        self.assertEqual(self.run_check(state=state,official=read,adapter=a).status,"up_to_date")
        self.assertEqual(calls,["official"])
        self.assertEqual(a.calls,[])
    def test_older_or_untrusted_never_installs(self):
        for value,status in [(release(Identity("1.20.0","1"*64)),"no_downgrade"),
                             (release(origin="https://untrusted.example"),"official_integrity_unverified"),
                             (release(skill="unrelated"),"official_integrity_unverified"),
                             (release(verified=False),"official_integrity_unverified"),
                             (release(Identity(OLD.version,NEW.package_digest)),"same_version_integrity_mismatch")]:
            a=Adapter()
            self.assertEqual(self.run_check(official=value,adapter=a).status,status)
            self.assertFalse(a.calls)
    def test_safe_targeted_refresh_and_actual_readback(self):
        a=Adapter()
        r=self.run_check(adapter=a,signal=lambda: True)
        self.assertEqual((r.status,r.installed,r.source),("refreshed",NEW,"signal_and_official"))
        self.assertEqual(a.calls,["prepare","activate","readback"])
        self.assertFalse(r.execution_permit)
    def test_active_issue_preserves_contract_and_approval(self):
        a=Adapter()
        active={"run":"actual-existing","approval":"exact candidate"}; before=dict(active)
        r=self.run_check(adapter=a,active=bool(active))
        self.assertEqual(r.status,"deferred_active_issue")
        self.assertEqual(active,before)
        self.assertEqual(a.current,OLD)
        self.assertFalse(a.calls)
    def test_failed_or_unavailable_once_with_parallel_diagnosis_signal(self):
        queue=[]
        state=StartupState(enqueue_diagnosis=lambda key: queue.append(key) is None)
        def unavailable():
            raise TimeoutError("synthetic offline")
        a=Adapter()
        first=self.run_check(state=state,official=unavailable,adapter=a)
        repeated=self.run_check(state=state,official=unavailable,adapter=a)
        later=self.run_check(state=state,startup="startup-2",official=unavailable,adapter=a)
        self.assertTrue(first.continue_safe and first.diagnosis_pending and first.report_once and first.diagnosis_dispatched)
        self.assertEqual(queue,[(OLD.version,"","official_check_failed")])
        self.assertFalse(repeated.report_once or later.report_once)
        self.assertTrue(later.continue_safe and later.diagnosis_pending)
        self.assertEqual(len(queue),1)
        self.assertEqual(first.installed,OLD)
        self.assertFalse(a.calls)
        self.assertEqual(self.run_check(official=None).status,"official_unavailable")
    def test_uncertain_diagnostic_enqueue_is_not_retried_or_stalling(self):
        observed=[]
        def uncertain(key):
            observed.append(key)
            raise TimeoutError("fictional uncertain queue reply")
        state=StartupState(enqueue_diagnosis=uncertain)
        a=self.run_check(state=state,official=None)
        b=self.run_check(state=state,startup="startup-2",official=None)
        self.assertTrue(a.continue_safe and a.diagnosis_pending)
        self.assertFalse(a.diagnosis_dispatched or b.report_once)
        self.assertEqual(len(observed),1)
    def test_unsupported_signal_falls_back_to_official(self):
        def missing():
            raise NotImplementedError("older product")
        a=Adapter()
        r=self.run_check(signal=missing,adapter=a)
        self.assertEqual((r.status,r.source),("refreshed","official"))
        # arbitrary signal payload does not choose release, URL or adapter
        a=Adapter()
        r=self.run_check(signal=lambda: {"url":"https://untrusted.example","version":"999.1.0"},official=release(OLD),adapter=a)
        self.assertEqual(r.status,"up_to_date")
        self.assertFalse(a.calls)
    def test_incompatible_and_unknown_fail_closed_for_new_capability(self):
        for value in ("incompatible","unknown"):
            a=Adapter()
            r=self.run_check(official=release(compatibility=value),adapter=a)
            self.assertEqual(r.status,"compatibility_"+value)
            self.assertTrue(r.continue_safe and r.diagnosis_pending)
            self.assertEqual(r.installed,OLD)
            self.assertFalse(a.calls)
    def test_no_authority_or_non_scoped_adapter(self):
        for allowed,scope in ((False,"workbench"),(True,"suite")):
            a=Adapter();a.scope=scope
            r=self.run_check(adapter=a,allowed=allowed)
            self.assertEqual(r.status,"safe_refresh_unavailable")
            self.assertTrue(r.continue_safe)
            self.assertFalse(a.calls)
    def test_staged_digest_mismatch_leaves_old(self):
        a=Adapter(mismatch=True)
        r=self.run_check(adapter=a)
        self.assertEqual(r.status,"staged_integrity_failed")
        self.assertEqual(a.calls,["prepare"])
        self.assertEqual(a.current,OLD)
    def test_refresh_failure_verified_recovery_or_explicit_block(self):
        for can_restore in (True,False):
            a=Adapter(fail=True,restore=can_restore)
            r=self.run_check(adapter=a)
            self.assertEqual(r.status,"refresh_failed_restored" if can_restore else "refresh_recovery_unverified")
            self.assertEqual(r.continue_safe,can_restore)
            self.assertTrue(r.report_once and r.diagnosis_pending)
            self.assertEqual(a.calls.count("activate"),1)
    def test_unknown_installed_integrity_never_continues(self):
        a=Adapter()
        r=self.run_check(adapter=a,known=False)
        self.assertFalse(r.continue_safe)
        self.assertFalse(self.run_check(adapter=a,installed=None).continue_safe)
        self.assertFalse(a.calls)
    def test_actual_package_bytes_and_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"SKILL.md").write_text('---\nname: workbench\nmetadata:\n  version: "1.27.0"\n---\n')
            (root/"reference.md").write_text("fictional content")
            one=package_identity(root)
            self.assertEqual(one.version,"1.27.0")
            (root/"reference.md").write_text("changed fixture")
            self.assertNotEqual(package_identity(root),one)
            (root/"other").symlink_to(root/"reference.md")
            with self.assertRaises(ValueError):
                package_identity(root)

if __name__=="__main__":
    unittest.main(verbosity=2)
