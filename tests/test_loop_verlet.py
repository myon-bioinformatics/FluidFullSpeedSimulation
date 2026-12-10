"""Tests for fluidlib.loop_verlet."""

import math
import unittest

from fluidlib.loop_verlet import simulate_loop


class LoopVerletTests(unittest.TestCase):
    def test_clears_loop_above_critical_speed_with_energy_conservation(self) -> None:
        r = 2.0
        g = 9.80665
        v_above = math.sqrt(5.2 * g * r)
        res = simulate_loop(v_above, r, gravity=g, dt=1e-4)
        self.assertTrue(res["clears_loop"])
        self.assertIsNone(res["detach_angle_deg"])
        self.assertLess(float(res["max_rel_energy_err"]), 1e-6)

    def test_detaches_or_turns_around_below_critical_speed(self) -> None:
        r = 2.0
        g = 9.80665
        res_mid = simulate_loop(math.sqrt(3.5 * g * r), r, gravity=g, dt=1e-4)
        self.assertFalse(res_mid["clears_loop"])
        self.assertIsNotNone(res_mid["detach_angle_deg"])
        self.assertGreater(float(res_mid["detach_angle_deg"]), 90.0)
        self.assertLess(float(res_mid["detach_angle_deg"]), 180.0)

        res_low = simulate_loop(math.sqrt(1.5 * g * r), r, gravity=g, dt=1e-4)
        self.assertFalse(res_low["clears_loop"])
        self.assertIsNotNone(res_low["turnaround_angle_deg"])
        self.assertLess(float(res_low["turnaround_angle_deg"]), 90.0)

    def test_coarse_step_and_unbounded_budget_rejected(self) -> None:
        # The old first step at dt=1 incorrectly reported success below critical speed.
        v = math.sqrt(3.5 * 9.80665 * 2.0)
        with self.assertRaisesRegex(ValueError, "too coarse"):
            simulate_loop(v, 2.0, dt=1.0)
        with self.assertRaisesRegex(ValueError, "step budget"):
            simulate_loop(v, 2.0, dt=1e-12)

    def test_horizon_and_event_sampling(self) -> None:
        result = simulate_loop(1.0, 2.0, dt=1e-3, max_time_s=5e-4)
        self.assertEqual(result["flight_time_s"], 5e-4)
        self.assertFalse(result["clears_loop"])
        self.assertEqual(len(result["trajectory"]), 2)
        self.assertGreater(result["trajectory"][-1][0], 0.0)
        result = simulate_loop(1.0, 2.0, dt=1e-3, max_time_s=0.0035)
        self.assertEqual(result["flight_time_s"], 0.0035)

    def test_near_critical_classification_and_event_convergence(self) -> None:
        g, r = 9.80665, 2.0
        for ratio, clears in ((4.99, False), (5.01, True)):
            v = math.sqrt(ratio * g * r)
            with self.subTest(ratio=ratio):
                coarse = simulate_loop(v, r, dt=0.002)
                fine = simulate_loop(v, r, dt=0.001)
                self.assertEqual(coarse["clears_loop"], clears)
                self.assertEqual(fine["clears_loop"], clears)
                self.assertLess(fine["max_rel_energy_err"], coarse["max_rel_energy_err"])
                self.assertAlmostEqual(fine["flight_time_s"], coarse["flight_time_s"], places=3)
                if not clears:
                    self.assertLess(fine["detach_angle_deg"], 180.0)
                    self.assertAlmostEqual(fine["detach_angle_deg"], coarse["detach_angle_deg"], places=1)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_loop(0.0, 1.0)
        with self.assertRaises(ValueError):
            simulate_loop(5.0, -1.0)
        with self.assertRaises(ValueError):
            simulate_loop(True, 1.0)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
