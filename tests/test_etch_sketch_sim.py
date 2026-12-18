"""Unit tests for fluidlib.etch_sketch_sim."""

import math
import unittest

from fluidlib.etch_sketch_sim import simulate_etch_sketch


class TestEtchSketchSim(unittest.TestCase):
    def test_simultaneous_dials_draw_diagonal_with_substeps(self) -> None:
        res = simulate_etch_sketch(
            [{"dtheta_x": 0.5, "dtheta_y": 0.5}],
            width=400.0,
            height=300.0,
            px_per_rad=48.0,
            backlash_rad=0.0,
            max_step_px=2.0,
        )
        self.assertAlmostEqual(res["final_x"], 224.0, places=5)
        self.assertAlmostEqual(res["final_y"], 174.0, places=5)
        self.assertAlmostEqual(res["total_path_length"], math.hypot(24.0, 24.0), places=5)
        self.assertGreater(res["total_substeps"], 1)
        self.assertEqual(res["clamped_steps"], 0)
        self.assertAlmostEqual(res["final_trace_visibility"], 1.0, places=6)

    def test_backlash_deadzone_absorbs_small_reversal(self) -> None:
        res = simulate_etch_sketch(
            [
                {"dtheta_x": 0.2},
                {"dtheta_x": -0.05},  # within backlash_rad=0.08 -> no move
                {"dtheta_x": -0.10},  # consumes remaining 0.03, moves -0.07
            ],
            width=400.0,
            height=300.0,
            px_per_rad=100.0,
            backlash_rad=0.08,
        )
        self.assertEqual(res["backlash_events"], 1)
        self.assertAlmostEqual(res["final_x"], 200.0 + (0.2 - 0.07) * 100.0, places=5)

    def test_boundary_clamp_limits_stylus_inside_canvas(self) -> None:
        res = simulate_etch_sketch(
            [{"dtheta_x": 100.0, "dtheta_y": -100.0}],
            width=100.0,
            height=80.0,
            px_per_rad=10.0,
        )
        self.assertEqual(res["final_x"], 100.0)
        self.assertEqual(res["final_y"], 0.0)
        self.assertEqual(res["clamped_steps"], 1)

    def test_progressive_shake_erase_monotonically_reduces_visibility(self) -> None:
        res = simulate_etch_sketch(
            [
                {"dtheta_x": 0.5},
                {"shake_delta": 20.0},
                {"shake_delta": 20.0},
                {"shake_delta": 20.0},
            ],
            shake_threshold=10.0,
            shake_gain=0.02,
            max_erase_per_step=0.35,
        )
        self.assertEqual(res["shake_erase_events"], 3)
        expected = (1.0 - 0.2) ** 3
        self.assertAlmostEqual(res["final_trace_visibility"], expected, places=5)
        self.assertGreater(res["final_trace_visibility"], 0.0)
        self.assertLess(res["final_trace_visibility"], 1.0)

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_etch_sketch([], width=0.0)
        with self.assertRaises(ValueError):
            simulate_etch_sketch([], max_erase_per_step=1.5)
        with self.assertRaises(ValueError):
            simulate_etch_sketch([{"dtheta_x": float("nan")}])
        with self.assertRaises(ValueError):
            simulate_etch_sketch([{"shake_delta": -1.0}])


if __name__ == "__main__":
    unittest.main()
