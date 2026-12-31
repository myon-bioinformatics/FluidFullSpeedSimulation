"""Unit tests for fluidlib.dome_membrane_error_sim (github.io #1118, FFS layer)."""

import math
import unittest

from fluidlib.dome_membrane_error_sim import simulate_dome_membrane_error


class DomeMembraneErrorSimTests(unittest.TestCase):
    def test_exact_total_and_small_discrete_error(self) -> None:
        out = simulate_dome_membrane_error(24, radius_m=10.0)
        # Hemisphere: exact normalised cap weight is R * (1 - cos 90 deg) = R.
        self.assertAlmostEqual(out["exact_total_weight_normalised"], 10.0, places=12)
        self.assertLess(abs(out["total_weight_relative_error"]), 0.01)
        self.assertEqual(out["outcome"], "hoop_tensile_zone_present")
        self.assertEqual(len(out["samples"]), 25)
        # Crown joint carries no cap weight on either side.
        self.assertEqual(out["samples"][0]["cap_weight_error"], 0.0)

    def test_midpoint_convergence_is_second_order(self) -> None:
        out = simulate_dome_membrane_error(24)
        # Midpoint rule: doubling courses cuts the max error roughly 4x.
        self.assertGreater(out["convergence_ratio"], 3.0)
        self.assertLess(out["convergence_ratio"], 5.0)
        fine = simulate_dome_membrane_error(192)
        self.assertLess(fine["max_cap_weight_error"], out["max_cap_weight_error"])

    def test_hoop_bracket_contains_exact_zero(self) -> None:
        out = simulate_dome_membrane_error(24)
        self.assertAlmostEqual(out["hoop_zero_angle_deg"], 51.827, places=3)
        self.assertTrue(out["hoop_bracket_contains_exact"])
        lo, hi = out["hoop_bracket_deg"]
        self.assertLessEqual(lo, out["hoop_zero_angle_deg"])
        self.assertLessEqual(out["hoop_zero_angle_deg"], hi)
        self.assertAlmostEqual(out["hoop_bracket_width_deg"], 90.0 / 24, places=12)
        # Refining courses narrows the bracket around the same angle.
        fine = simulate_dome_membrane_error(360)
        self.assertTrue(fine["hoop_bracket_contains_exact"])
        self.assertAlmostEqual(fine["hoop_bracket_width_deg"], 0.25, places=12)

    def test_shallow_dome_has_no_tensile_hoop(self) -> None:
        out = simulate_dome_membrane_error(24, springing_angle_deg=40.0)
        self.assertEqual(out["outcome"], "hoop_compressive_throughout")
        self.assertIsNone(out["first_tensile_course"])
        self.assertIsNone(out["hoop_bracket_deg"])
        self.assertAlmostEqual(
            out["exact_total_weight_normalised"],
            10.0 * (1.0 - math.cos(math.radians(40.0))),
            places=12,
        )

    def test_samples_and_invalid_inputs(self) -> None:
        out = simulate_dome_membrane_error(24, sample_count=5)
        self.assertEqual(len(out["samples"]), 5)
        for kwargs in (
            {"radius_m": 0.0},
            {"springing_angle_deg": 120.0},
            {"springing_angle_deg": 0.0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_dome_membrane_error(24, **kwargs)
        with self.assertRaises(ValueError):
            simulate_dome_membrane_error(0)


if __name__ == "__main__":
    unittest.main()
