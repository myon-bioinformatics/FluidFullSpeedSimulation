"""Guard the full-order contract of FFSS's replay checkpoints."""

from collections import Counter
import unittest

from pyramid_sort_wave_ffss import (ALGORITHMS, counting_sort, make_shuffled, merge_sort, patience_sort,
                                    radix_sort, run_experiment, selection_sort, tim_sort)


class PyramidSortWaveCheckpointTests(unittest.TestCase):
    def assert_replay(self, source, checkpoints, ops, status):
        self.assertEqual(checkpoints[0], {"op": 0, "order": source})
        self.assertEqual(checkpoints[-1]["op"], ops)
        counts = Counter(source)
        previous = -1
        for checkpoint in checkpoints:
            self.assertGreaterEqual(checkpoint["op"], previous)
            previous = checkpoint["op"]
            self.assertEqual(Counter(checkpoint["order"]), counts)
        if status == "sorted":
            self.assertEqual(checkpoints[-1]["order"], sorted(source))

    def test_partial_merge_and_patience_preserve_both_bars(self):
        for algorithm, total, first_write in ((merge_sort, 3, 2), (patience_sort, 4, 3)):
            with self.subTest(algorithm=algorithm.__name__):
                ops, status, checkpoints = algorithm([1, 0], checkpoint_every=1)
                self.assertEqual(ops, total)
                self.assertIn({"op": first_write, "order": [0, 1]}, checkpoints)
                self.assert_replay([1, 0], checkpoints, ops, status)

    def test_tim_sort_records_partial_merge_without_losing_bars(self):
        source = list(range(1, 33)) + [0]
        ops, status, checkpoints = tim_sort(source, checkpoint_every=1)
        self.assertEqual(ops, 65)
        self.assertIn({"op": 33, "order": sorted(source)}, checkpoints)
        self.assert_replay(source, checkpoints, ops, status)

    def test_duplicate_values_keep_their_multiplicity(self):
        source = [2, 0, 2, 1, 2, 0]
        for algorithm in (merge_sort, patience_sort, tim_sort):
            with self.subTest(algorithm=algorithm.__name__):
                ops, status, checkpoints = algorithm(source, checkpoint_every=1)
                self.assert_replay(source, checkpoints, ops, status)

    def test_selection_records_a_swap_that_crosses_the_interval(self):
        ops, status, checkpoints = selection_sort([2, 1, 0], checkpoint_every=2)
        self.assertEqual(ops, 4)
        self.assertIn({"op": 3, "order": [0, 1, 2]}, checkpoints)
        self.assert_replay([2, 1, 0], checkpoints, ops, status)

    def test_default_replay_preserves_all_280_bars_for_eighteen_algorithms(self):
        source = make_shuffled()
        traces = run_experiment()
        self.assertEqual(len(traces), 18)
        self.assertEqual(sum(trace.status == "sorted" for trace in traces), 17)
        for trace in traces:
            with self.subTest(algorithm=trace.algorithm):
                self.assert_replay(source, trace.checkpoints, trace.operations, trace.status)
                if trace.status == "sorted":
                    self.assertTrue(any(
                        0 < cp["op"] < trace.operations and cp["order"] != source
                        and cp["order"] != trace.checkpoints[-1]["order"]
                        for cp in trace.checkpoints
                    ), "expected a real intermediate order")
                if trace.status == "capped":
                    self.assertEqual(trace.operations, 1000)

    def test_all_algorithms_retain_boundaries_and_signed_duplicate_values(self):
        for name, algorithm in ALGORITHMS.items():
            for source in ([], [0], [0, 0], [3, 2, 1, 0, -1], [-3, 2, -3, 0, 2],
                           list(range(-12, 12)), list(range(12, -12, -1))):
                with self.subTest(algorithm=name, source=source):
                    ops, status, checkpoints = algorithm(source, checkpoint_every=1)
                    self.assert_replay(source, checkpoints, ops, status)
                    if name != "bogo_sort":
                        self.assertEqual(status, "sorted")
                    else:
                        self.assertLessEqual(ops, 1000)

    def test_stable_algorithms_keep_equal_items_in_input_order(self):
        class TaggedInt(int):
            def __new__(cls, value, tag):
                item = int.__new__(cls, value)
                item.tag = tag
                return item

        source = [TaggedInt(v, i) for i, v in enumerate([-2, 1, -2, 0, 1, -2])]
        expected = [item.tag for item in sorted(source)]
        for name in ("bubble_sort", "insertion_sort", "cocktail_sort", "gnome_sort",
                     "counting_sort", "radix_sort", "merge_sort", "tim_sort", "odd_even_sort"):
            with self.subTest(algorithm=name):
                ops, status, checkpoints = ALGORITHMS[name](source, checkpoint_every=1)
                self.assert_replay(source, checkpoints, ops, status)
                self.assertEqual([item.tag for item in checkpoints[-1]["order"]], expected)
                for frame in checkpoints:
                    self.assertEqual(sorted(item.tag for item in frame["order"]), list(range(len(source))))

    def test_counting_range_and_radix_signed_integer_boundary(self):
        with self.assertRaisesRegex(ValueError, "range"):
            counting_sort([-1_000_000, 1_000_000])
        source = [2 ** 63 - 1, -(2 ** 63), 0, -1, -(2 ** 63)]
        ops, status, checkpoints = radix_sort(source, checkpoint_every=1)
        self.assert_replay(source, checkpoints, ops, status)
        for algorithm in (counting_sort, radix_sort):
            with self.subTest(algorithm=algorithm.__name__), self.assertRaisesRegex(ValueError, "integers"):
                algorithm([1, 1.5])

    def test_smaller_common_replay_can_request_real_checkpoint_density(self):
        source = make_shuffled(n=48, seed=42)
        traces = run_experiment(n=48, checkpoint_every=12)
        self.assertEqual(len(traces), 18)
        for trace in traces:
            with self.subTest(algorithm=trace.algorithm):
                self.assert_replay(source, trace.checkpoints, trace.operations, trace.status)
                self.assertGreater(len(trace.checkpoints), 2)
        for invalid in (0, -1, True):
            with self.subTest(checkpoint_every=invalid), self.assertRaises(ValueError):
                run_experiment(n=48, checkpoint_every=invalid)


if __name__ == "__main__":
    unittest.main()
