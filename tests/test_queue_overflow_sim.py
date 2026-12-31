"""Unit tests for fluidlib.queue_overflow_sim (github.io #1119, FFS layer)."""

import unittest

from fluidlib.queue_overflow_sim import simulate_queue_overflow, sweep_queue_overflow


class QueueOverflowSimTests(unittest.TestCase):
    def test_fits_overflow_only_and_control_reached(self) -> None:
        fits = simulate_queue_overflow(63, frame_loads_bytes=[10, 63, 40])
        self.assertEqual(fits["outcome"], "fits")
        self.assertIsNone(fits["first_overflow_frame"])

        # 86 bytes into a 63-byte queue spills 23 cells; a control cell 16
        # bytes past the queue is reached, one 23 bytes past is not.
        reached = simulate_queue_overflow(
            63, frame_loads_bytes=[10, 86, 40], control_offset_bytes=16,
            input_bytes=[0xAA] * 32,
        )
        self.assertEqual(reached["outcome"], "control_reached")
        self.assertEqual(reached["first_overflow_frame"], 1)
        self.assertEqual(reached["first_control_frame"], 1)
        self.assertEqual(reached["control_byte"], 0xAA)
        self.assertEqual(reached["max_overflow_bytes"], 23)
        self.assertEqual(reached["corrupted_cell_count"], 23)

        spared = simulate_queue_overflow(
            63, frame_loads_bytes=[86], control_offset_bytes=23
        )
        self.assertEqual(spared["outcome"], "overflow_only")
        self.assertIsNone(spared["control_byte"])

    def test_control_byte_comes_from_input_stream_position(self) -> None:
        stream = list(range(64))
        out = simulate_queue_overflow(
            10, frame_loads_bytes=[30], control_offset_bytes=5,
            input_bytes=stream,
        )
        self.assertEqual(out["control_byte"], stream[5])

    def test_sweep_is_monotone_with_exact_thresholds(self) -> None:
        loads = [10, 86, 40]
        sweep = sweep_queue_overflow([40, 69, 70, 86], loads, control_offset_bytes=16)
        self.assertEqual(sweep["peak_load_bytes"], 86)
        outcomes = [row["outcome"] for row in sweep["rows"]]
        # capacity+16 < 86 -> control; 70..85 -> overflow only; >=86 fits.
        self.assertEqual(
            outcomes,
            ["control_reached", "control_reached", "overflow_only", "fits"],
        )

    def test_invalid_inputs(self) -> None:
        for call in (
            lambda: simulate_queue_overflow(0),
            lambda: simulate_queue_overflow(10, frame_loads_bytes=[-1]),
            lambda: simulate_queue_overflow(10, control_offset_bytes=-1),
            lambda: simulate_queue_overflow(10, input_bytes=[256]),
        ):
            with self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
