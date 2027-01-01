"""Unit tests for fluidlib.central_force_error_sim (github.io #1114, FFS layer)."""

import math
import unittest

from fluidlib.central_force_error_sim import simulate_central_force_error


class CentralForceErrorSimTests(unittest.TestCase):
    def test_n3_hyperbolic_spiral_matches_closed_form(self) -> None:
        # h = 0.5, k = 1: u(theta) = cosh(sqrt(3) theta), r falls 1 -> 0.5.
        out = simulate_central_force_error()
        self.assertEqual(out["outcome"], "completed")
        self.assertEqual(out["regime"], "inverse_cube_hyperbolic_spiral")
        self.assertEqual(out["compared_sample_count"], 25)
        self.assertEqual(out["exact_undefined_sample_count"], 0)
        self.assertLess(out["max_radius_error_m"], 1e-5)
        first, last = out["samples"][0], out["samples"][-1]
        self.assertAlmostEqual(first["exact_radius_m"], 1.0, places=12)
        self.assertAlmostEqual(last["exact_radius_m"], 0.5, places=6)
        theta = math.radians(last["theta_deg"])
        self.assertAlmostEqual(
            last["exact_radius_m"], 1.0 / math.cosh(math.sqrt(3.0) * theta),
            places=12,
        )
        # Overlay coordinates sit on the exact radius.
        self.assertAlmostEqual(
            math.hypot(last["exact_x_m"], last["exact_y_m"]),
            last["exact_radius_m"], places=12,
        )

    def test_step_doubling_converges_second_order(self) -> None:
        out = simulate_central_force_error()
        # Velocity Verlet: doubling steps cuts the max error roughly 4x.
        self.assertGreater(out["convergence_ratio"], 3.0)
        self.assertLess(out["convergence_ratio"], 5.0)
        self.assertLess(
            out["max_radius_error_doubled_steps_m"], out["max_radius_error_m"]
        )
        self.assertLess(out["max_angular_momentum_error_m2_s"], 1e-9)

    def test_n2_same_initial_conditions_stays_on_ellipse(self) -> None:
        # Same h = 0.5 start: n = 2 is a bound Kepler ellipse, r in
        # [1/7, 1] (u = 4 - 3 cos theta), unlike the n = 3 spiral.
        out = simulate_central_force_error(6.0, 6000, exponent=2.0)
        self.assertEqual(out["regime"], "kepler_conic")
        self.assertEqual(out["outcome"], "completed")
        self.assertLess(out["max_radius_error_m"], 1e-3)
        for row in out["samples"]:
            self.assertGreaterEqual(row["exact_radius_m"], 1.0 / 7.0 - 1e-9)
            self.assertLessEqual(row["exact_radius_m"], 1.0 + 1e-9)

    def test_n3_trigonometric_and_linear_regimes(self) -> None:
        # k < h**2 (h = 1.2): trigonometric Binet solution, no fall.
        trig = simulate_central_force_error(2.0, 2000, v_perp0_mps=1.2)
        self.assertEqual(trig["regime"], "inverse_cube_trigonometric")
        self.assertLess(trig["max_radius_error_m"], 1e-4)
        # k == h**2 with vr0 = 0: u constant, the (unstable) circle r = 1.
        linear = simulate_central_force_error(2.0, 2000, v_perp0_mps=1.0)
        self.assertEqual(linear["regime"], "inverse_cube_linear")
        for row in linear["samples"]:
            self.assertAlmostEqual(row["exact_radius_m"], 1.0, places=12)

    def test_radial_velocity_enters_exact_solution(self) -> None:
        # du/dtheta(0) = -vr0 / h: outward vr0 first grows r for n = 2.
        out = simulate_central_force_error(
            2.0, 4000, exponent=2.0, vr0_mps=0.3, v_perp0_mps=0.9
        )
        self.assertLess(out["max_radius_error_m"], 1e-4)
        self.assertGreater(out["samples"][1]["exact_radius_m"], 1.0)

    def test_initial_energy_is_the_existing_coarse_run_value(self) -> None:
        from unittest.mock import patch

        from fluidlib import central_force_error_sim as overlay
        from fluidlib.central_force_sim import simulate_central_force

        for kwargs in (
            {"exponent": 2.0},
            {"exponent": 3.0},
            {"exponent": 2.0, "r0_m": 1.4, "k": 0.7,
             "vr0_mps": 0.2, "v_perp0_mps": -0.9},
            {"exponent": 3.0, "r0_m": 1.4, "k": 0.7,
             "vr0_mps": -0.2, "v_perp0_mps": 0.9},
        ):
            with self.subTest(kwargs=kwargs):
                expected = simulate_central_force(0.25, 100, sample_count=9, **kwargs)
                with patch.object(overlay, "simulate_central_force", wraps=simulate_central_force) as run:
                    out = simulate_central_force_error(0.25, 100, sample_count=9, **kwargs)
                self.assertEqual([call.args for call in run.call_args_list], [(0.25, 100), (0.25, 200)])
                self.assertEqual(out["initial_energy_j_per_kg"], expected["initial_energy_j_per_kg"])
                self.assertEqual(out["initial_energy_j_per_kg"], expected["samples"][0]["specific_energy_j_per_kg"])
                self.assertEqual(out["specific_angular_momentum_m2_s"], expected["initial_angular_momentum_m2_s"])
                self.assertEqual(out["max_energy_error_j_per_kg"], expected["max_energy_error_j_per_kg"])
                self.assertEqual([row["numeric_radius_m"] for row in out["samples"]],
                                 [row["radius_m"] for row in expected["samples"]])

    def test_invalid_inputs(self) -> None:
        for kwargs in (
            {"exponent": 2.5},
            {"exponent": 1.0},
            {"v_perp0_mps": 0.0},
            {"k": 0.0},
            {"sample_count": 0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_central_force_error(**kwargs)


if __name__ == "__main__":
    unittest.main()
