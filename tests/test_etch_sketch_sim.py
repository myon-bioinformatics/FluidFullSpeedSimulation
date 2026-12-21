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

    def test_shake_threshold_boundary_and_cap(self) -> None:
        def shake(delta, **kwargs):
            return simulate_etch_sketch([{"dtheta_x": 0.5}, {"shake_delta": delta}],
                                        shake_threshold=10.0, shake_gain=0.02, **kwargs)

        at = shake(10.0)  # 🫨 exactly at the threshold: no erase
        self.assertEqual((at["shake_erase_events"], at["final_trace_visibility"]), (0, 1.0))
        above = shake(11.0)
        self.assertEqual(above["shake_erase_events"], 1)
        self.assertAlmostEqual(above["samples"][-1]["erase_amount"], 0.02, places=12)
        self.assertAlmostEqual(above["final_trace_visibility"], 0.98, places=12)
        capped = shake(1e9, max_erase_per_step=0.35)
        self.assertEqual(capped["samples"][-1]["erase_amount"], 0.35)
        self.assertAlmostEqual(capped["final_trace_visibility"], 0.65, places=12)
        no_gain = simulate_etch_sketch([{"dtheta_x": 0.5}, {"shake_delta": 99.0}], shake_gain=0.0)
        self.assertEqual((no_gain["shake_erase_events"], no_gain["final_trace_visibility"]), (0, 1.0))

    def test_first_motion_has_authoritative_origin(self) -> None:
        res = simulate_etch_sketch([{"dtheta_x": 0.25}], width=80.0, height=60.0, sample_limit=1)
        self.assertEqual(res["initial_sample"], {
            "step": -1.0, "x": 40.0, "y": 30.0, "trace_visibility": 0.0, "erase_amount": 0.0,
        })
        self.assertEqual(res["samples"], [{
            "step": 0.0, "x": 52.0, "y": 30.0, "trace_visibility": 1.0, "erase_amount": 0.0,
        }])
        self.assertEqual(res["total_path_length"], 12.0)
        self.assertFalse(res["samples_truncated"])

    def test_empty_timeline_is_complete(self) -> None:
        res = simulate_etch_sketch([])
        self.assertEqual((res["initial_sample"]["x"], res["initial_sample"]["y"]), (200.0, 150.0))
        self.assertEqual(res["samples"], [])
        self.assertFalse(res["samples_truncated"])

    def test_truncation_distinguishes_event_prefix_from_final_visibility(self) -> None:
        commands = [{"dtheta_x": 0.25}, {"shake_delta": 23}]
        full = simulate_etch_sketch(commands, sample_limit=2)
        prefix = simulate_etch_sketch(commands, sample_limit=1)
        self.assertFalse(full["samples_truncated"])
        self.assertTrue(prefix["samples_truncated"])
        self.assertEqual(prefix["samples"], full["samples"][:1])
        self.assertEqual(prefix["final_trace_visibility"], full["final_trace_visibility"])
        self.assertEqual(prefix["final_trace_visibility"], 0.88)
        self.assertEqual(full["samples"][1]["erase_amount"], 0.12)

    def test_wall_position_alone_does_not_capture_reversal_state(self) -> None:
        wall = {"dtheta_x": 10.0}
        slack = {"dtheta_x": -0.03}
        next_turn = {"dtheta_x": -0.04}
        self.assertEqual(simulate_etch_sketch([wall])["final_x"], 400.0)
        self.assertEqual(simulate_etch_sketch([wall, slack])["final_x"], 400.0)
        self.assertEqual(simulate_etch_sketch([wall, next_turn])["final_x"], 400.0)
        self.assertEqual(simulate_etch_sketch([wall, slack, next_turn])["final_x"], 399.52)

    def test_fine_substeps_preserve_same_command_draw_then_shake(self) -> None:
        command = {"dtheta_x": 0.25, "shake_delta": 23.0}
        full = simulate_etch_sketch([command], max_step_px=1e-6, sample_limit=2)
        prefix = simulate_etch_sketch([command], max_step_px=1e-6, sample_limit=1)
        self.assertEqual(full["total_substeps"], 12_000_000)
        self.assertEqual([event["step"] for event in full["samples"]], [0.0, 0.0])
        self.assertEqual([event["x"] for event in full["samples"]], [212.0, 212.0])
        self.assertEqual([event["erase_amount"] for event in full["samples"]], [0.0, 0.12])
        self.assertEqual(prefix["samples"], full["samples"][:1])
        self.assertEqual(prefix["samples"][0]["trace_visibility"], 1.0)
        self.assertEqual(prefix["final_trace_visibility"], 0.88)
        self.assertFalse(full["samples_truncated"])
        self.assertTrue(prefix["samples_truncated"])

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
