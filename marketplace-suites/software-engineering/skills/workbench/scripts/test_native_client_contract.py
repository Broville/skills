"""Offline guidance examples; not actual native clients or identity proof."""
from pathlib import Path
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]

def route(url, hosting, owner_verified):
    u = urlparse(url)
    if hosting == "managed":
        return "browser-only" if u.scheme == "https" and u.hostname else "reject"
    if not owner_verified or u.username or u.password or u.query or u.fragment:
        return "reject"
    if hosting == "standalone" and u.hostname in ("127.0.0.1", "::1", "localhost"):
        return "loopback" if u.scheme in ("http", "https") else "reject"
    if hosting == "cloudflare" and u.scheme == "https" and u.hostname:
        return "access"
    return "reject"

class NativeClientExamples(unittest.TestCase):
    def test_managed_site_and_custom_domain_are_browser_only(self):
        for url in ("https://fictional.chatgpt.site", "https://workspace.example.test"):
            self.assertEqual(route(url, "managed", True), "browser-only")
        self.assertEqual(route("https://workspace.example.test", "unknown", True), "reject")

    def test_supported_routes_require_same_verified_owner_service(self):
        self.assertEqual(route("http://127.0.0.1:8765", "standalone", True), "loopback")
        self.assertEqual(route("https://work.example.test", "cloudflare", True), "access")
        self.assertEqual(route("https://work.example.test", "cloudflare", False), "reject")
        self.assertEqual(route("http://work.example.test", "cloudflare", True), "reject")
        self.assertEqual(route("https://user:secret@work.example.test", "cloudflare", True), "reject")

    def test_actual_procedure_terms(self):
        entry = (ROOT / "SKILL.md").read_text()
        ref = (ROOT / "references/native-client.md").read_text()
        self.assertIn("(references/native-client.md)", entry)
        for required in ("Browser Access Only", "not** become Connected", "service bearer",
                         "Never extract browser cookies", "known-good rollback",
                         "codesign --verify", "--access-test", "stale read-only",
                         "not actual macOS/remote login proof", "stable project/provider IDs"):
            self.assertIn(required, ref)

if __name__ == "__main__":
    unittest.main()
