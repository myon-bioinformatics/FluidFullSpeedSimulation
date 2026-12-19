"""Guard the full-order contract of FFSS's replay checkpoints."""

from collections import Counter
import unittest

from pyramid_sort_wave_ffss import make_shuffled, merge_sort, patience_sort, run_experiment, selection_sort, tim_sort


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

    def test_default_replay_preserves_all_280_bars_for_nine_algorithms(self):
        source = make_shuffled()
        traces = run_experiment()
        self.assertEqual(len(traces), 9)
        self.assertEqual(sum(trace.status == "sorted" for trace in traces), 8)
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


if __name__ == "__main__":
    unittest.main()
