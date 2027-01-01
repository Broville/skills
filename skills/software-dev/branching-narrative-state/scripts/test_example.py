"""Original bounded graph and save/replay regression example."""
import unittest

INITIAL = ("gate", None, 0, False)
TERMINALS = {"safe", "wait", "detour"}
# Node, choice -> destination, route, one-time supplies increment, remembered aid.
GRAPH = {
    ("gate", "help"): ("cross", "aid", 1, True),
    ("gate", "skip"): ("cross", "alone", 0, False),
    ("gate", "timeout"): ("wait", "wait", 0, False),
    ("gate", "interrupt"): ("detour", "detour", 0, False),
    ("cross", "arrive"): ("safe", None, 0, None),
}


def step(state, choice):
    node, route, supplies, aided = state
    if (node, choice) not in GRAPH:
        return state
    dest, route_value, reward, remembered = GRAPH[node, choice]
    result = (dest, route_value if route_value is not None else route,
              supplies + reward, remembered if remembered is not None else aided)
    assert valid(result)
    return result


def valid(state):
    _, route, supplies, aided = state
    return 0 <= supplies <= 1 and (aided == (route == "aid")) and supplies == int(aided)


def reachable():
    seen = {INITIAL}
    frontier = [INITIAL]
    while frontier:
        state = frontier.pop()
        for node, choice in GRAPH:
            if node != state[0]:
                continue
            successor = step(state, choice)
            if successor not in seen:
                seen.add(successor)
                frontier.append(successor)
    return seen


class Example(unittest.TestCase):
    def test_terminal_and_distinct_consequences(self):
        states = reachable()
        self.assertEqual({s[0] for s in states if s[0] in TERMINALS}, TERMINALS)
        finals = {s for s in states if s[0] == "safe"}
        self.assertEqual(len(finals), 2)
        self.assertTrue(all(valid(s) for s in states))

    def test_timeout_and_interruption(self):
        self.assertEqual(step(INITIAL, "timeout")[0], "wait")
        self.assertEqual(step(INITIAL, "interrupt")[0], "detour")

    def test_save_replay_and_later_scene(self):
        helped = step(INITIAL, "help")
        loaded = tuple(helped)  # deterministic fixture round-trip, not real game serialization
        self.assertEqual(step(loaded, "help"), helped)
        arrived = step(loaded, "arrive")
        self.assertEqual(arrived, ("safe", "aid", 1, True))
        self.assertEqual(step(arrived, "arrive"), arrived)

    def test_contradiction_and_double_reward_rejected(self):
        self.assertFalse(valid(("safe", "aid", 0, False)))
        self.assertFalse(valid(("safe", "aid", 2, True)))

if __name__ == "__main__":
    unittest.main()
