"""Fictional report qualification; not real player/device evidence."""
import unittest

REQUIRED = {"cold_launch", "input", "scene_transition", "progression", "save_reload",
            "crowd_collision", "completion"}


def validate(report):
    if not report["tester"] or report["tester"] == report["implementation_owner"] or report["tester_writes"]:
        return False
    if not all(report[k] for k in ("build", "environment", "seed", "input")):
        return False
    scenarios = report["scenarios"]
    if len(set(s["id"] for s in scenarios)) != len(scenarios) or not REQUIRED <= {s["id"] for s in scenarios}:
        return False
    for s in scenarios:
        if s["status"] == "pass" and (s["kind"] not in ("native", "browser") or not s["evidence"]):
            return False
        if s["status"] == "fail" and not all(s.get(k) for k in ("steps", "expected", "actual", "severity", "impact", "evidence")):
            return False
        if s["status"] in ("blocked", "not-run") and not s.get("reason"):
            return False
        if s["status"] not in ("pass", "fail", "blocked", "not-run"):
            return False
    return True


def ready(report):
    return validate(report) and all(s["status"] == "pass" for s in report["scenarios"])


class Example(unittest.TestCase):
    def setUp(self):
        self.report = dict(tester="reader", implementation_owner="builder", tester_writes=[],
                           build="fixture-01", environment="disposable-native-profile", seed="8", input="keys",
                           scenarios=[dict(id=x, status="pass", kind="native", evidence="fictional-receipt") for x in sorted(REQUIRED)])
    def alter(self, scenario, **values):
        for s in self.report["scenarios"]:
            if s["id"] == scenario:
                s.update(values)
    def test_complete_fictional_coverage(self):
        self.assertTrue(ready(self.report))
    def test_startup_scene_collision_failures_not_pass(self):
        for scenario in ("input", "scene_transition", "crowd_collision", "progression"):
            self.alter(scenario, status="fail", steps=["step"], expected="continues", actual="blocked",
                       severity="functional", impact="cannot progress", evidence="fixture-failure")
        self.assertTrue(validate(self.report))
        self.assertFalse(ready(self.report))
    def test_tester_cannot_modify_implementation(self):
        self.report["tester_writes"] = ["logic/game"]
        self.assertFalse(validate(self.report))
    def test_unrun_or_synthetic_not_claimed_pass(self):
        self.alter("save_reload", kind="synthetic")
        self.assertFalse(validate(self.report))
        self.alter("save_reload", status="not-run", reason="device unavailable")
        self.assertTrue(validate(self.report))
        self.assertFalse(ready(self.report))

if __name__ == "__main__":
    unittest.main()
