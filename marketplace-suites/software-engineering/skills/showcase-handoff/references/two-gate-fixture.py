"""Offline, synthetic acceptance cases. Never calls a provider or authorizes a real action."""
from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class Decision:
    ref: str
    kind: str
    state: str
    head: str = ""
    issue: str = ""
    pr: str = ""
    base: str = ""


@dataclass(frozen=True)
class Showcase:
    issue: str
    pr: str
    head: str
    base: str
    verified_access: bool
    qa: bool
    delivered: bool
    review_ref: str = "example-review-H1"


def exact_scope(candidate, decision):
    return ((decision.ref, decision.head, decision.issue, decision.pr, decision.base) ==
            (candidate.review_ref, candidate.head, candidate.issue, candidate.pr, candidate.base))


def pending_owner_questions(decisions, candidate=None):
    """Only active gates; PM Testing requires an actual usable delivered Showcase."""
    return tuple(d.ref for d in decisions if d.state == "pending" and
                 (d.kind == "issue-draft" or
                  (d.kind == "pm-testing" and candidate and showcase_ready(candidate)
                   and exact_scope(candidate, d))))


def showcase_ready(candidate):
    return bool(candidate.issue and candidate.pr and candidate.head and candidate.base
                and candidate.verified_access and candidate.qa and candidate.delivered)


def may_merge(candidate, decision, current_head, current_base, checks, protection,
              mandatory_confirmation):
    """Simulated result only; real providers must check provenance, authority and state."""
    return (showcase_ready(candidate) and decision.kind == "pm-testing"
            and decision.state == "accepted" and exact_scope(candidate, decision)
            and candidate.head == current_head
            and candidate.base == current_base and checks and protection and mandatory_confirmation)


class TwoGateFixture(unittest.TestCase):
    def setUp(self):
        self.draft = Decision("example-draft-A", "issue-draft", "accepted")
        self.legacy = Decision("example-old-C", "canary-preparation", "superseded")
        self.review = Decision("example-review-H1", "pm-testing", "pending", "H1", "17", "42", "B1")
        self.showcase = Showcase("17", "42", "H1", "B1", True, True, True)
        self.accepted = Decision("example-review-H1", "pm-testing", "accepted", "H1", "17", "42", "B1")

    def test_only_two_routine_gates_not_legacy_ping(self):
        history = (self.draft, self.legacy, self.review)
        self.assertEqual(pending_owner_questions(history), ())
        self.assertEqual(pending_owner_questions(history, self.showcase), (self.review.ref,))
        self.assertEqual(history[1], self.legacy)
        self.assertEqual(pending_owner_questions((Decision("draft", "issue-draft", "pending"),)), ("draft",))
        self.assertEqual(pending_owner_questions((self.draft, self.legacy)), ())

    def test_build_or_pr_is_not_usable_delivered_showcase(self):
        for candidate in (
            Showcase("17", "42", "H1", "B1", True, True, False),
            Showcase("17", "42", "H1", "B1", False, True, True),
            Showcase("17", "42", "H1", "B1", True, False, True),
            Showcase("17", "", "H1", "B1", True, True, True),
        ):
            self.assertFalse(showcase_ready(candidate))
            self.assertEqual(pending_owner_questions((self.review,), candidate), ())

    def test_legacy_or_response_is_not_pm_acceptance(self):
        for decision in (self.draft, self.legacy,
                         Decision("legacy-A", "canary-preparation", "accepted", "H1"),
                         Decision("response-X", "response", "accepted", "H1"), self.review,
                         Decision("different-gate", "pm-testing", "accepted", "H1", "17", "42", "B1"),
                         Decision("example-review-H1", "pm-testing", "accepted", "H1", "17", "999", "B1")):
            self.assertFalse(may_merge(self.showcase, decision, "H1", "B1", True, True, True))

    def test_exact_pm_gate_normal_guarded_merge_and_no_production_scope(self):
        self.assertTrue(may_merge(self.showcase, self.accepted, "H1", "B1", True, True, True))
        self.assertFalse(may_merge(self.showcase, self.accepted, "H2", "B1", True, True, True))
        self.assertFalse(may_merge(self.showcase, self.accepted, "H1", "B2", True, True, True))
        for missing in ((False, True, True), (True, False, True), (True, True, False)):
            self.assertFalse(may_merge(self.showcase, self.accepted, "H1", "B1", *missing))
        # This illustrative model has no deployment/production ability or provider side effects.


if __name__ == "__main__":
    unittest.main(verbosity=2)
