"""Fictional production-board checks; not a work dispatcher."""
from pathlib import PurePosixPath
import unittest


def validate(tasks, waves, lead, tester):
    if not lead or not tester or lead == tester:
        return False
    by_id = {t["id"]: t for t in tasks}
    if len(by_id) != len(tasks) or sorted(sum(waves, [])) != sorted(by_id):
        return False
    done = set()
    for wave in waves:
        writes = []
        for task_id in wave:
            t = by_id[task_id]
            if not set(t["deps"]) <= done or t["owner"] == tester:
                return False
            for raw in t["writes"]:
                path = PurePosixPath(raw)
                if path.is_absolute() or ".." in path.parts:
                    return False
                for other, owner in writes:
                    if owner != t["owner"] and (path == other or path in other.parents or other in path.parents):
                        return False
                writes.append((path, t["owner"]))
        done.update(wave)
    return True


class Example(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            {"id": "dock", "owner": "environment", "writes": ["scenes/dock"], "deps": []},
            {"id": "switch", "owner": "systems", "writes": ["logic/switch"], "deps": []},
            {"id": "join", "owner": "lead", "writes": ["scenes/dock/entry"], "deps": ["dock", "switch"]},
        ]
    def test_fictional_lantern_dock_project(self):
        self.assertTrue(validate(self.tasks, [["dock", "switch"], ["join"]], "lead", "tester"))
    def test_overlapping_scene_writes(self):
        self.tasks[1]["writes"] = ["scenes/dock/trigger"]
        self.assertFalse(validate(self.tasks, [["dock", "switch"], ["join"]], "lead", "tester"))
        self.assertTrue(validate(self.tasks, [["dock"], ["switch"], ["join"]], "lead", "tester"))
    def test_dependency_and_report_only_role(self):
        self.assertFalse(validate(self.tasks, [["join"], ["dock", "switch"]], "lead", "tester"))
        self.tasks[1]["owner"] = "tester"
        self.assertFalse(validate(self.tasks, [["dock", "switch"], ["join"]], "lead", "tester"))
    def test_unassigned_and_duplicate(self):
        self.assertFalse(validate(self.tasks, [["dock"], ["join"]], "lead", "tester"))
        self.assertFalse(validate(self.tasks, [["dock", "dock", "switch"], ["join"]], "lead", "tester"))
if __name__ == "__main__":
    unittest.main()
