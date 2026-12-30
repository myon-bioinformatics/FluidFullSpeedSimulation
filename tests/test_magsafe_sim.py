"""Unit tests for fluidlib.magsafe_sim."""

import math
import unittest

from fluidlib.magsafe_sim import simulate_magsafe_snap


class MagSafeSimTests(unittest.TestCase):
    def test_capture_zone_converges_to_snapped_with_energy_balance(self) -> None:
        res = simulate_magsafe_snap(duration_s=12.0, steps=4000, x0_mm=10.0, y0_mm=4.0, theta0_deg=35.0)
        self.assertTrue(res["snapped"])
        self.assertEqual(res["final_state"], "snapped")
        self.assertIsNotNone(res["snap_time_s"])
        self.assertLess(res["final_r_mm"], 0.5)
        self.assertLess(abs(res["final_theta_deg"]), 1.5)
        self.assertLess(res["max_energy_error"], 1e-4)
        self.assertGreater(res["dissipated_energy"], 0.0)
        self.assertTrue(res["observations"])

    def test_undamped_conserves_total_energy(self) -> None:
        res = simulate_magsafe_snap(
            duration_s=3.0,
            steps=2000,
            x0_mm=6.0,
            y0_mm=2.0,
            theta0_deg=20.0,
            radial_damping=0.0,
            angular_damping=0.0,
        )
        self.assertEqual(res["dissipated_energy"], 0.0)
        self.assertLess(res["max_energy_error"], 1e-5)

    def test_far_outside_stays_outside(self) -> None:
        res = simulate_magsafe_snap(duration_s=2.0, steps=500, x0_mm=34.0, y0_mm=0.0, theta0_deg=45.0)
        self.assertFalse(res["snapped"])
        self.assertEqual(res["final_state"], "outside")
        self.assertIsNone(res["snap_time_s"])
        self.assertGreater(res["final_r_mm"], 18.0)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_magsafe_snap(duration_s=-1.0)
        with self.assertRaises(ValueError):
            simulate_magsafe_snap(steps=0)
        with self.assertRaises(ValueError):
            simulate_magsafe_snap(mass_kg=0.0)
        with self.assertRaises(ValueError):
            simulate_magsafe_snap(radial_scale_mm=-2.0)
        with self.assertRaises(ValueError):
            simulate_magsafe_snap(x0_mm=math.nan)


if __name__ == "__main__":
    unittest.main()
