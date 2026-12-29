"""Offline inventory/coverage examples only; no provider or Guide writes."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def complete_inventory(previous, rows):
    """Illustrative guard: all prior names remain and all current builds have proof."""
    names = [row["name"] for row in rows]
    if not 1 <= len(names) <= 8 or len({name.lower() for name in names}) != len(names):
        return False
    if not set(previous).issubset(names):
        return False
    return all(row.get("reason") and row.get("evidence") and (
        row["status"] == "observed" and row.get("build")
        or row["status"] == "unavailable" and not row.get("build")) for row in rows)


def coverage(rows, manifests):
    return all(row["status"] == "observed"
               and manifests.get(row["name"], {}).get("complete") is True
               and manifests[row["name"]].get("build") == row.get("build")
               for row in rows)


def observed(name, build):
    return dict(name=name, status="observed", build=build, reason="verified source",
                evidence="fixture evidence")


class GuideInventoryExamples(unittest.TestCase):
    def test_production_only_and_add_designated_canary(self):
        prod = observed("Production", "build-p")
        canary = observed("Canary", "build-c")
        self.assertTrue(complete_inventory([], [prod]))
        self.assertTrue(complete_inventory(["Production"], [prod, canary]))
        self.assertFalse(complete_inventory(["Production", "Canary"], [prod]))

    def test_unavailable_retains_prior_environment(self):
        prod = observed("Production", "build-p")
        offline = dict(name="Canary", status="unavailable", reason="not reachable",
                       evidence="fixture evidence")
        self.assertTrue(complete_inventory(["Production", "Canary"], [prod, offline]))
        self.assertFalse(complete_inventory(["Production", "Canary"], [prod, dict(offline, build="guessed")]))
        archive = {"Production": {"build": "build-p", "complete": True},
                   "Canary": {"build": "old-c", "complete": True}}
        self.assertFalse(coverage([prod, offline], archive))
        self.assertEqual(archive["Canary"]["build"], "old-c")

    def test_matching_complete_current_not_observation_or_preview(self):
        current = [observed("Production", "new-p"), observed("Canary", "new-c")]
        archive = {"Production": {"build": "old-p", "complete": True},
                   "Canary": {"build": "new-c", "complete": False}}
        self.assertFalse(coverage(current, archive))
        self.assertFalse(coverage(current, {}))
        self.assertTrue(coverage(current, {"Production": {"build": "new-p", "complete": True},
                                          "Canary": {"build": "new-c", "complete": True}}))

    def test_contract_routes_and_authority(self):
        entry=(ROOT/"SKILL.md").read_text(encoding="utf-8")
        ref=(ROOT/"references/guide-inventory.md").read_text(encoding="utf-8")
        self.assertIn("(references/guide-inventory.md)", entry)
        for term in ("one Development Field Guide", "guide.inventory", "expectedRevision",
                     "guide.configure", "guide.catalog", "guide.capture", "guide.release",
                     "guide.unavailable", "buildId", "actual topology", "current/legacy",
                     "all existing designated", "not coverage verification or release authority",
                     "does not replace complete Current"):
            self.assertIn(term.lower(), ref.lower())


if __name__ == "__main__":
    unittest.main()
