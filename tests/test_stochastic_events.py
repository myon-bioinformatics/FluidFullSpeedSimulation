"""Independent waiting-time, channel and bounded-termination checks."""
import math
import random
import statistics
import unittest
from collections import Counter

from fluidlib.stochastic_events import jump_events


class JumpEventTests(unittest.TestCase):
    def test_single_channel_preserves_random_stream(self):
        def rates(k):
            return {"merge": math.comb(k, 2) / 200} if k > 1 else {}

        def transition(k, event, rng, time):
            return k - 1, sorted(rng.sample(range(k), 2))

        result = list(jump_events(4, rates, transition, seed=17, max_events=3))
        rng = random.Random(17)
        time = 0
        for k, row in zip((4, 3, 2), result, strict=True):
            waiting = rng.expovariate(math.comb(k, 2) / 200)
            time += waiting
            self.assertEqual(row, {"event": "merge", "waiting": waiting, "time": time,
                                   "payload": sorted(rng.sample(range(k), 2))})

    def test_competing_hazards(self):
        def rates(state):
            return {"b": 3, "a": 1, "disabled": 0} if state else {}

        def transition(state, event, rng, time):
            return False, None

        rows = [next(jump_events(True, rates, transition, seed=i, max_events=1))
                for i in range(1024)]
        counts = Counter(row["event"] for row in rows)
        self.assertEqual(set(counts), {"a", "b"})
        self.assertLess(abs(counts["a"] - 256), 5 * math.sqrt(1024 * .25 * .75))
        self.assertLess(abs(statistics.mean(row["waiting"] for row in rows) - .25),
                        5 * .25 / math.sqrt(1024))
        reverse = lambda state: dict(reversed(list(rates(state).items())))
        self.assertEqual(list(jump_events(True, rates, transition, seed=7, max_events=1)),
                         list(jump_events(True, reverse, transition, seed=7, max_events=1)))

    def test_absorption_and_event_budget(self):
        transition = lambda state, event, rng, time: (state - 1, state)
        rates = lambda state: {"decay": state}
        self.assertEqual(list(jump_events(0, rates, transition, seed=0, max_events=0)), [])
        self.assertEqual(len(list(jump_events(3, rates, transition, seed=0, max_events=3))), 3)
        with self.assertRaisesRegex(ValueError, "budget"):
            list(jump_events(3, rates, transition, seed=0, max_events=2))

    def test_invalid_rates_and_controls(self):
        transition = lambda state, event, rng, time: (False, None)
        for hazards in ([], {"": 1}, {"a": True}, {"a": -1}, {"a": math.nan},
                        {"a": math.inf}, {"a": 10**1000}, {"a": 1e308, "b": 1e308},
                        {"a": 5e-324}):
            with self.subTest(hazards=hazards), self.assertRaises(ValueError):
                list(jump_events(True, lambda state: hazards, transition, seed=0, max_events=1))
        for seed, bound in ((True, 1), (0, True), (0, -1), (0, 1000001)):
            with self.subTest(seed=seed, bound=bound), self.assertRaises(ValueError):
                list(jump_events(False, lambda state: {}, transition, seed=seed, max_events=bound))


if __name__ == "__main__":
    unittest.main()
