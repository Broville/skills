"""Synthetic asset receipt qualification; not real scene or listening proof."""
import math
import unittest


def qualified(assets, audio, budget):
    if len(assets) > budget["attempts"] or sum(a["cost"] for a in assets) > budget["cost"]:
        return False
    for a in assets:
        if not all(a[k] for k in ("id", "source", "rights", "owner_choice", "motion_receipt")):
            return False
        if a["cost"] > 0 and not a["cost_approved"]:
            return False
        if any(not math.isfinite(x) or x <= 0 for x in a["dimensions"]):
            return False
        if not math.isclose(a["contact"], a["native_base"], abs_tol=budget["ground_tolerance"]):
            return False
        if not math.isclose(a["scale"], a["target_scale"], rel_tol=0.01) or not a["direction_checked"]:
            return False
        if a["reused"] and not a["unchanged_verified"]:
            return False
    for clip in audio:
        if not clip["rights"] or not clip["gameplay_receipt"] or clip["clipped"]:
            return False
        if abs(clip["event_ms"] - clip["sound_ms"]) > budget["sync_tolerance_ms"]:
            return False
        if clip["variation_required"] and len(set(clip["variants"])) < 2:
            return False
    return True


class Example(unittest.TestCase):
    def setUp(self):
        self.asset = dict(id="porter", source="fixture-original", rights="owned", owner_choice="A",
                          motion_receipt="fictional-native-receipt", cost=0, cost_approved=False,
                          dimensions=(2, 3), contact=0, native_base=0, scale=1, target_scale=1,
                          direction_checked=True, reused=False, unchanged_verified=False)
        self.clip = dict(rights="owned", gameplay_receipt="fictional-listening-receipt", clipped=False,
                         event_ms=100, sound_ms=105, variation_required=True, variants=["a", "b"])
        self.budget = dict(attempts=2, cost=0, ground_tolerance=0.01, sync_tolerance_ms=20)

    def test_original_receipts_meet_stated_bounds(self):
        self.assertTrue(qualified([self.asset], [self.clip], self.budget))

    def test_grounding_and_direction_regression(self):
        self.assertFalse(qualified([self.asset | {"native_base": 0.2}], [self.clip], self.budget))
        self.assertFalse(qualified([self.asset | {"direction_checked": False}], [self.clip], self.budget))

    def test_rights_payments_and_reuse(self):
        self.assertFalse(qualified([self.asset | {"rights": ""}], [self.clip], self.budget))
        self.assertFalse(qualified([self.asset | {"cost": 1}], [self.clip], self.budget | {"cost": 1}))
        self.assertFalse(qualified([self.asset | {"reused": True}], [self.clip], self.budget))
        self.assertTrue(qualified([self.asset | {"reused": True, "unchanged_verified": True}], [self.clip], self.budget))

    def test_audio_clipping_sync_variation_and_batch_cap(self):
        for variant in ({"clipped": True}, {"sound_ms": 125}, {"variants": ["a"]}, {"rights": ""}):
            self.assertFalse(qualified([self.asset], [self.clip | variant], self.budget))
        self.assertFalse(qualified([self.asset] * 3, [self.clip], self.budget))

if __name__ == "__main__":
    unittest.main()
