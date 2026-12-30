"""Offline illustrative native update guidance, not executable delivery or trust proof."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def offer(trusted_installed, signed_manifest, build, current, compatible, unchanged=True):
    if not trusted_installed:
        return "unavailable"
    if not signed_manifest or not unchanged:
        return "reject"
    if build <= current:
        return "current"
    return "available" if compatible else "unavailable"

def architecture_compatible(artifact, native):
    return native in ("arm64", "x86_64") and artifact in (native, "universal")

def install(offer_status, clicked, archive_valid, bundle_valid, writable, relaunch):
    if offer_status != "available" or not clicked:
        return "unchanged"
    if not all((archive_valid,bundle_valid,writable)):
        return "unchanged"
    return "installed-retain-prior" if relaunch else "restore-prior"

class NativeUpdateExamples(unittest.TestCase):
    def test_ad_hoc_unavailable_and_monotonic_supported(self):
        self.assertEqual(offer(False, True, 12, 11, True),"unavailable")
        self.assertEqual(offer(True, True, 12, 11, True),"available")
        self.assertEqual(offer(True, True, 11, 11, True),"current")
        self.assertEqual(offer(True, True, 10, 11, True),"current")

    def test_untrusted_wrong_identity_incompatible(self):
        self.assertEqual(offer(True, False, 12, 11, True),"reject")
        self.assertEqual(offer(True, True, 12, 11, True, False),"reject")
        self.assertEqual(offer(True, True, 12, 11, False),"unavailable")

    def test_universal_allowlist_single_architecture_mismatch(self):
        self.assertTrue(architecture_compatible("universal", "arm64"))
        self.assertTrue(architecture_compatible("universal", "x86_64"))
        self.assertFalse(architecture_compatible("universal", "unknown"))
        self.assertFalse(architecture_compatible("arm64", "x86_64"))

    def test_explicit_update_invalid_artifact_and_rollback(self):
        self.assertEqual(install("available",False,True,True,True,True),"unchanged")
        self.assertEqual(install("available",True,False,True,True,True),"unchanged")
        self.assertEqual(install("available",True,True,False,True,True),"unchanged")
        self.assertEqual(install("available",True,True,True,False,True),"unchanged")
        self.assertEqual(install("available",True,True,True,True,True),"installed-retain-prior")
        self.assertEqual(install("available",True,True,True,True,False),"restore-prior")

    def test_actual_release_workflow_documented(self):
        ref = (ROOT/"references/native-update.md").read_text()
        for term in ("Developer ID","Ed25519","Gatekeeper","native-release.mjs prepare",
                     "native-release.mjs seal","workbench-native.json","monotonic","ad-hoc",
                     "Update Available","explicit owner Update","actual signed","atomic swap",
                     "Private key never","no duplicate workspace","No trusted update"):
            self.assertIn(term.lower(),ref.lower())

if __name__ == "__main__":
    unittest.main()
