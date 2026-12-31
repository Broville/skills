"""Fictional A/B numeric observations; not actual combat or interaction playback."""
import unittest


def compare(base, variant, rules):
    if any(base[k] != variant[k] for k in ("seed", "arena", "inputs", "target", "samples")):
        return False
    if base["samples"] < rules["min_samples"]:
        return False
    if variant["outcomes"] != base["outcomes"]:
        return False
    if not 0 <= variant["telegraph_ms"] <= variant["event_ms"] <= variant["recovery_ms"]:
        return False
    return (
        variant["overlap_count"] == 0 and variant["blocked_action_changed_state"] is False and
        0 <= variant["response_ms"] <= rules["response_ms"] and
        0 <= variant["frame_p95_ms"] <= rules["frame_p95_ms"]
    )


class Example(unittest.TestCase):
    def setUp(self):
        self.base = dict(seed=8, arena="courtyard", inputs=("move", "action", "block"),
                         target="fixed-profile", samples=5, outcomes=(1, 0),
                         telegraph_ms=20, event_ms=100, recovery_ms=240, response_ms=55,
                         frame_p95_ms=15, overlap_count=0, blocked_action_changed_state=False)
        self.variant = self.base | {"response_ms": 43, "event_ms": 90}
        self.rules = dict(min_samples=4, response_ms=70, frame_p95_ms=20)

    def test_equal_rules_with_bounded_feedback(self):
        self.assertTrue(compare(self.base, self.variant, self.rules))

    def test_collision_and_blocking_regression(self):
        self.assertFalse(compare(self.base, self.variant | {"overlap_count": 1}, self.rules))
        self.assertFalse(compare(self.base, self.variant | {"blocked_action_changed_state": True}, self.rules))
        self.assertFalse(compare(self.base, self.variant | {"outcomes": (1, 1)}, self.rules))

    def test_unfair_comparison_or_bad_budget(self):
        self.assertFalse(compare(self.base, self.variant | {"seed": 2}, self.rules))
        self.assertFalse(compare(self.base, self.variant | {"frame_p95_ms": 24}, self.rules))
        self.assertFalse(compare(self.base, self.variant | {"telegraph_ms": 120}, self.rules))

    def test_noncombat_interaction_same_pattern(self):
        base = self.base | {"arena": "sorting-table", "inputs": ("move", "place", "reject")}
        variant = base | {"response_ms": 45}
        self.assertTrue(compare(base, variant, self.rules))

if __name__ == "__main__":
    unittest.main()
