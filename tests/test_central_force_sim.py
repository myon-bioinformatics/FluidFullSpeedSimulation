"""Unit tests for fluidlib.central_force_sim."""

import math
import unittest

from fluidlib.central_force_sim import simulate_central_force
from fluidlib.kepler_orbit_sim import simulate_kepler_orbit


class CentralForceSimTests(unittest.TestCase):
    def test_n2_matches_frozen_kepler_sim(self) -> None:
        ours = simulate_central_force(6.0, 6000, exponent=2.0, v_perp0_mps=1.2)
        ref = simulate_kepler_orbit(6.0, 6000, mu_m3_s2=1.0, r0_m=1.0, v_perp0_mps=1.2)
        self.assertEqual(ours["outcome"], "completed")
        self.assertAlmostEqual(ours["x_m"], ref["x_m"], places=3)
        self.assertAlmostEqual(ours["y_m"], ref["y_m"], places=3)
        self.assertLess(ours["max_energy_error_j_per_kg"], 1e-4)
        self.assertLess(ours["max_angular_momentum_error_m2_s"], 1e-9)

    def test_n3_same_initial_conditions_spirals_in(self) -> None:
        # h = 0.5, k = 1: SSIS closed form says hyperbolic spiral fall.
        out = simulate_central_force(6.0, 3000, exponent=3.0, v_perp0_mps=0.5)
        self.assertEqual(out["outcome"], "fallen")
        self.assertLessEqual(out["radius_m"], 0.01 + 1e-9)
        self.assertLess(out["time_s"], 6.0)
        self.assertLess(out["max_angular_momentum_error_m2_s"], 1e-6)

    def test_n2_bound_orbit_does_not_fall(self) -> None:
        out = simulate_central_force(20.0, 20000, exponent=2.0, v_perp0_mps=0.8)
        self.assertEqual(out["outcome"], "completed")
        self.assertGreater(out["radius_m"], 0.1)

    def test_escape(self) -> None:
        out = simulate_central_force(
            30.0, 3000, exponent=2.0, v_perp0_mps=2.0, escape_radius_m=10.0
        )
        self.assertEqual(out["outcome"], "escaped")
        self.assertGreaterEqual(out["radius_m"], 10.0)

    def test_step_halving_converges(self) -> None:
        coarse = simulate_central_force(3.0, 1500, exponent=2.5, v_perp0_mps=0.9)
        fine = simulate_central_force(3.0, 6000, exponent=2.5, v_perp0_mps=0.9)
        self.assertAlmostEqual(coarse["radius_m"], fine["radius_m"], places=3)
        self.assertLess(fine["max_energy_error_j_per_kg"],
                        coarse["max_energy_error_j_per_kg"] + 1e-12)

    def test_samples_and_energy_formula_n1(self) -> None:
        out = simulate_central_force(
            2.0, 2000, exponent=1.0, v_perp0_mps=1.0, sample_count=5
        )
        self.assertEqual(len(out["samples"]), 5)
        self.assertAlmostEqual(out["initial_energy_j_per_kg"], 0.5, places=12)

    def test_invalid_inputs(self) -> None:
        for kwargs in (
            {"exponent": 0.0},
            {"k": -1.0},
            {"r0_m": 0.0},
            {"fall_radius_m": 2.0},
            {"escape_radius_m": 0.5},
            {"exponent": math.inf},
        ):
            with self.assertRaises(ValueError):
                simulate_central_force(**kwargs)


if __name__ == "__main__":
    unittest.main()
