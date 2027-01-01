"""Offline conservative grouping guidance; no live queue operations or permits."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def decision(*, auto_batch, auto_implementation, auto_order, native_supported=True,
             active=False, manual=False, owner_priority=True, same_repo=True,
             approved=True, materialized=True, current=True, own_work=True,
             distinct=True, compatible=True, safe_dependencies=True,
             permission_sensitive_unrelated=False, preserves_order=True):
    if active:
        return "preserve_root", False
    if manual:
        return "manual_group", auto_implementation
    eligible = all((native_supported, owner_priority, same_repo, approved,
                    materialized, current, own_work, distinct, compatible,
                    safe_dependencies, preserves_order))
    if auto_batch and eligible and not permission_sensitive_unrelated:
        return "propose_native_group", auto_implementation
    return "standalone", auto_implementation


def choose(**overrides):
    fields = dict(auto_batch=True, auto_implementation=True, auto_order=False)
    fields.update(overrides)
    return decision(**fields)


def proof_compatible(queue_ids, members, excluded, fresh_receipts, revision, current_revision):
    if revision != current_revision or not 2 <= len(members) <= 5:
        return False
    ids = [x["id"] for x in members]
    if len(set(ids)) != len(ids) or ids[0] not in queue_ids:
        return False
    start = queue_ids.index(ids[0])
    if queue_ids[start:start+len(ids)] != ids or set(excluded) != set(queue_ids)-set(ids):
        return False
    if any(r not in fresh_receipts for r in ids):
        return False
    closure = {}
    for n,m in enumerate(members):
        if not set(m["depends"]) <= set(ids[:n]) or not m["paths"]:
            return False
        deps = set(m["depends"])
        for d in m["depends"]:
            deps |= closure[d]
        closure[m["id"]] = deps
        for b in members[:n]:
            overlap=any(x==y or x.startswith(y+"/") or y.startswith(x+"/") for x in m["paths"] for y in b["paths"])
            resource=bool(set(m["resources"]) & set(b["resources"]))
            if (overlap or resource) and b["id"] not in deps:
                return False
    return True


class AutoBatchExamples(unittest.TestCase):
    def test_three_toggles_independent(self):
        self.assertEqual(choose(), ("propose_native_group", True))
        self.assertEqual(choose(auto_batch=False, auto_order=True), ("standalone", True))
        self.assertEqual(choose(auto_implementation=False), ("propose_native_group", False))
        self.assertEqual(choose(auto_order=False, preserves_order=False), ("standalone", True))
        self.assertEqual(choose(auto_order=True, preserves_order=False), ("standalone", True))

    def test_manual_and_active_preserved(self):
        self.assertEqual(choose(auto_batch=False, manual=True), ("manual_group", True))
        self.assertEqual(choose(active=True, manual=True), ("preserve_root", False))
        self.assertEqual(choose(active=True), ("preserve_root", False))

    def test_ineligible_or_uncertain_keeps_standalone(self):
        for field in ("native_supported", "owner_priority", "same_repo", "approved",
                      "materialized", "current", "own_work", "distinct", "compatible",
                      "safe_dependencies"):
            self.assertEqual(choose(**{field: False}), ("standalone", True), field)
        self.assertEqual(choose(permission_sensitive_unrelated=True), ("standalone", True))

    def test_exact_member_change_stops_and_refreshes(self):
        self.assertEqual(choose(current=True)[0], "propose_native_group")
        self.assertEqual(choose(current=False)[0], "standalone")

    def test_exact_contiguous_members_fresh_receipt_and_overlap_dependency(self):
        members=[{"id":"a","paths":["src/world"],"resources":["device"],"depends":[]},
                 {"id":"b","paths":["src/world/dialog"],"resources":["device"],"depends":["a"]}]
        self.assertTrue(proof_compatible(["a","b","c"],members,["c"],{"a","b"},7,7))
        self.assertFalse(proof_compatible(["a","c","b"],members,["c"],{"a","b"},7,7))
        self.assertFalse(proof_compatible(["a","b","c"],members,[],{"a","b"},7,7))
        self.assertFalse(proof_compatible(["a","b","c"],members,["c"],{"a"},7,7))
        self.assertFalse(proof_compatible(["a","b","c"],members,["c"],{"a","b"},7,8))
        members[1]["depends"]=[]
        self.assertFalse(proof_compatible(["a","b","c"],members,["c"],{"a","b"},7,7))

    def test_actual_scoped_member_receipt_after_approval(self):
        # The product requires the actual scoped-provider-adapter receipt, URL,
        # valid approval time, and an observation after approval within 60s.
        def receipt_ok(source, evidence_url, observed_at, approved_at, now):
            return (source == "scoped-provider-adapter" and bool(evidence_url)
                    and approved_at is not None and observed_at >= approved_at
                    and abs(now - observed_at) <= 60)
        args = ("scoped-provider-adapter", "https://example.test/issues/1", 100, 90, 120)
        self.assertTrue(receipt_ok(*args))
        self.assertFalse(receipt_ok("unverified", *args[1:]))
        self.assertFalse(receipt_ok(args[0], "", *args[2:]))
        self.assertFalse(receipt_ok(args[0], args[1], 80, 90, 120))
        self.assertFalse(receipt_ok(args[0], args[1], 100, None, 120))
        self.assertFalse(receipt_ok(args[0], args[1], 100, 90, 161))

    def test_source_scope_and_future_plan_not_activation(self):
        def scope_ok(exact_repo, exact_source, supported, active_root, future_plan):
            if not (exact_repo and exact_source and supported):
                return "standalone", False
            if active_root:
                return ("future_queue_only" if future_plan else "preserve_root"), False
            return "propose_native_group", False
        self.assertEqual(scope_ok(True, True, True, True, True), ("future_queue_only", False))
        self.assertEqual(scope_ok(True, True, True, True, False), ("preserve_root", False))
        self.assertEqual(scope_ok(False, True, True, False, False), ("standalone", False))
        self.assertEqual(scope_ok(True, False, True, False, False), ("standalone", False))

    def test_guidance_covers_actual_workflow(self):
        s = (ROOT/"references/auto-batch.md").read_text()
        for term in ("Auto-Batch", "Auto-Implementation", "Auto-Order", "owner-approved",
                     "file/module ownership", "current revision", "owner edit/split",
                     "no automatic new active root", "one PR and exact combined PM",
                     "do not silently replace", "issue.auto_batch", "2–5 contiguous", "60-second", "executionPermit:false", "exclusive resource", "excluded", "scoped-provider-adapter", "after approval", "evidenceUrl", "future queue-only plan"):
            self.assertIn(term, s)
        self.assertIn("references/auto-batch.md", (ROOT/"SKILL.md").read_text())


if __name__ == "__main__":
    unittest.main()
