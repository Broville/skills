"""Fictional delivery-loop receipts, not a running game or device benchmark."""
import unittest

REQUIRED = {"cold_launch", "input", "interaction", "feedback", "outcome", "exit"}


def review(options, case, limit):
    if not options or len(options) > limit["attempts"]:
        return False
    if sum(o["minutes"] for o in options) > limit["minutes"]:
        return False
    if any(o["foreground_occupied"] or not o["isolated"] or
           (o["paid"] and not o["cost_approved"]) for o in options):
        return False
    if len({(o["seed"], o["input"], o["target"]) for o in options}) != 1:
        return False
    return (case["runtime"] in {"native", "browser"} and
            REQUIRED <= {k for k, result in case["observed"].items() if result == "passed"})


class Example(unittest.TestCase):
    def setUp(self):
        self.options = [
            dict(seed=4, input="key", target="desktop", minutes=15, isolated=True,
                 foreground_occupied=False, paid=False, cost_approved=False),
            dict(seed=4, input="key", target="desktop", minutes=20, isolated=True,
                 foreground_occupied=False, paid=False, cost_approved=False),
        ]
        self.case = {"runtime": "native", "observed": {k: "passed" for k in REQUIRED}}
        self.limit = {"attempts": 2, "minutes": 40}

    def test_fictional_delivery_loop_receipt(self):
        self.assertTrue(review(self.options, self.case, self.limit))

    def test_startup_input_and_transition_missing(self):
        for case in ("input", "outcome", "exit"):
            altered = {"runtime": "native", "observed": self.case["observed"] | {case: "failed"}}
            self.assertFalse(review(self.options, altered, self.limit))
        self.assertFalse(review(self.options, self.case | {"runtime": "synthetic"}, self.limit))

    def test_comparison_state_and_environment(self):
        self.options[1]["seed"] = 5
        self.assertFalse(review(self.options, self.case, self.limit))
        self.options[1]["seed"] = 4
        self.options[1]["foreground_occupied"] = True
        self.assertFalse(review(self.options, self.case, self.limit))

    def test_iteration_and_cost_boundaries(self):
        self.assertFalse(review(self.options, self.case, self.limit | {"minutes": 30}))
        self.assertFalse(review(self.options, self.case, self.limit | {"attempts": 1}))
        self.options[1]["paid"] = True
        self.assertFalse(review(self.options, self.case, self.limit))

if __name__ == "__main__":
    unittest.main()
