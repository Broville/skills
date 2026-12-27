#!/usr/bin/env python3
"""Portable tests with local illustrative data; never accesses any real app."""
import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from validate_guide import validate, preserve

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.path = self.root / "guide-manifest.json"
        self.data = json.loads((TEMPLATES / "guide-manifest.example.json").read_text())
        shutil.copyfile(TEMPLATES / "example-screen.svg", self.root / "example-screen.svg")

    def tearDown(self):
        self.tmp.cleanup()

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def bad(self, match):
        self.save()
        with self.assertRaisesRegex(ValueError, match):
            validate(self.path, allow_example=True)

    def test_example_requires_explicit_mode(self):
        self.save()
        with self.assertRaisesRegex(ValueError, "example"):
            validate(self.path)
        _, counts = validate(self.path, allow_example=True)
        self.assertEqual(counts, {"sets": 3, "captures": 3, "elements": 15})

    def test_current_set_identity(self):
        self.data["current_set_ids"].append("absent")
        self.bad("unknown set")

    def test_current_default_must_be_production(self):
        self.data["default_set_id"] = "canary-1-2-0"
        self.bad("Production")

    def test_separate_environment(self):
        self.data["sets"][1]["environment"] = "Production"
        self.bad("multiple current sets")

    def test_bounds_outside_screen(self):
        self.data["sets"][0]["captures"][0]["elements"][0]["bounds"] = [90, 10, 20, 10]
        self.bad("outside screenshot")

    def test_invalid_boolean_geometry(self):
        self.data["sets"][0]["captures"][0]["elements"][0]["bounds"] = [True, 1, 2, 3]
        self.bad("numeric bounds")

    def test_privacy_review(self):
        self.data["sets"][0]["captures"][0]["privacy_review"] = "unknown"
        self.bad("privacy review")

    def test_asset_path_escape(self):
        self.data["sets"][0]["captures"][0]["asset"] = "../example-screen.svg"
        self.bad("inside manifest")

    def test_asset_digest(self):
        self.data["sets"][0]["captures"][0]["sha256"] = "a" * 64
        self.bad("SHA256 mismatch")

    def test_missing_asset(self):
        self.data["sets"][0]["captures"][0]["asset"] = "missing.svg"
        self.bad("missing or escaped")

    def test_history_preserves_sets_and_elements(self):
        prior = copy.deepcopy(self.data)
        self.data["sets"].pop()
        with self.assertRaisesRegex(ValueError, "previous set lost"):
            preserve(prior, self.data)
        self.data = copy.deepcopy(prior)
        self.data["sets"][0]["captures"][0]["elements"].pop()
        with self.assertRaisesRegex(ValueError, "element IDs lost"):
            preserve(prior, self.data)
        self.data = copy.deepcopy(prior)
        self.data["sets"][1]["captures"][0]["sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "capture identity changed"):
            preserve(prior, self.data)
        self.data = copy.deepcopy(prior)
        self.data["sets"][0]["captures"][0]["elements"][0]["name"] = "Corrected title"
        preserve(prior, self.data)

    def test_private_example_cannot_be_public(self):
        self.data["audience"] = "public"
        self.bad("explicit authorization")
        self.data["audience_authorized"] = True
        self.bad("example")


if __name__ == "__main__":
    unittest.main(verbosity=2)
