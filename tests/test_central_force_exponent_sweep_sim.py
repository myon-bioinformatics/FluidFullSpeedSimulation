"""Unit tests for fluidlib.central_force_exponent_sweep_sim (#1114)."""

import unittest

from fluidlib.central_force_exponent_sweep_sim import (
    simulate_central_force_exponent_sweep,
)
from fluidlib.central_force_sim import simulate_central_force


class CentralForceExponentSweepTests(unittest.TestCase):
    def test_default_sweep_separates_ellipse_from_spiral_fall(self) -> None:
        result = simulate_central_force_exponent_sweep()
        rows = result["samples"]
        self.assertEqual(len(rows), 21)
        self.assertEqual(rows[0]["exponent"], 2.0)
        self.assertEqual(rows[-1]["exponent"], 3.0)
        # Inverse square: bound ellipse, periapsis 1/7 m at this condition.
        self.assertEqual(rows[0]["outcome"], "completed")
        self.assertAlmostEqual(rows[0]["sampled_min_radius_m"], 1 / 7, delta=0.01)
        self.assertAlmostEqual(rows[0]["sampled_max_radius_m"], 1.0, delta=0.01)
        # Inverse cube: spiral fall well inside the 6 s window.
        self.assertEqual(rows[-1]["outcome"], "fallen")
        self.assertEqual(rows[-1]["fallen"], 1)
        self.assertAlmostEqual(rows[-1]["time_s"], 1.1546, delta=0.01)
        self.assertEqual(
            result["fallen_count"] + result["completed_count"]
            + result["escaped_count"], 21)
        bracket = result["transition_bracket"]
        self.assertIsNotNone(bracket)
        self.assertLess(bracket["last_not_fallen_exponent"],
                        bracket["first_fallen_exponent"])
        self.assertEqual(result["first_fallen_exponent"],
                         bracket["first_fallen_exponent"])
        # The bracket endpoints really have the outcomes it claims.
        by_exponent = {row["exponent"]: row for row in rows}
        self.assertEqual(
            by_exponent[bracket["last_not_fallen_exponent"]]["fallen"], 0)
        self.assertEqual(
            by_exponent[bracket["first_fallen_exponent"]]["fallen"], 1)

    def test_sweep_rows_match_the_frozen_integrator(self) -> None:
        result = simulate_central_force_exponent_sweep(
            6.0, 6000, exponent_min=2.5, exponent_max=2.5, exponent_count=1)
        row = result["samples"][0]
        direct = simulate_central_force(6.0, 6000, exponent=2.5)
        self.assertEqual(row["outcome"], direct["outcome"])
        self.assertAlmostEqual(row["final_radius_m"], direct["radius_m"], places=12)
        self.assertAlmostEqual(
            row["initial_energy_j_per_kg"],
            direct["initial_energy_j_per_kg"], places=12)
        self.assertIsNone(result["transition_bracket"])

    def test_conservation_drift_is_small_on_the_ellipse_endpoint(self) -> None:
        result = simulate_central_force_exponent_sweep(
            6.0, 6000, exponent_min=2.0, exponent_max=2.0, exponent_count=1)
        row = result["samples"][0]
        self.assertLess(row["max_energy_error_j_per_kg"], 1e-3)
        self.assertLess(row["max_angular_momentum_error_m2_s"], 1e-9)

    def test_fall_time_is_stable_when_steps_double(self) -> None:
        coarse = simulate_central_force_exponent_sweep(
            6.0, 3000, exponent_min=3.0, exponent_max=3.0, exponent_count=1)
        fine = simulate_central_force_exponent_sweep(
            6.0, 12000, exponent_min=3.0, exponent_max=3.0, exponent_count=1)
        self.assertAlmostEqual(
            coarse["samples"][0]["time_s"],
            fine["samples"][0]["time_s"], delta=0.01)

    def test_invalid_sweep_inputs_raise(self) -> None:
        for kwargs in (
            {"exponent_min": 3.0, "exponent_max": 2.0},
            {"exponent_count": 0},
            {"exponent_count": 202},
            {"exponent_count": 1},  # default range is not a single exponent
            {"exponent_min": 0.0},
            {"duration_s": 0.0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_central_force_exponent_sweep(**kwargs)


if __name__ == "__main__":
    unittest.main()
