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

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_loop(0.0, 1.0)
        with self.assertRaises(ValueError):
            simulate_loop(5.0, -1.0)
        with self.assertRaises(ValueError):
            simulate_loop(True, 1.0)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
