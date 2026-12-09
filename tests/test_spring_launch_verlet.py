"""Tests for fluidlib.spring_launch_verlet."""

import math
import unittest

from fluidlib.spring_launch_verlet import simulate_spring_launch, verify_convergence


def _analytic_range(theta_deg: float, *, mass_kg: float = 1.0, spring_k: float = 200.0, compression_m: float = 0.25, gravity: float = 9.8) -> float:
    theta = math.radians(theta_deg)
    v0_sq = (spring_k * compression_m ** 2) / mass_kg - 2.0 * gravity * compression_m * math.sin(theta)
    return (v0_sq * math.sin(2.0 * theta)) / gravity


class SpringLaunchVerletTests(unittest.TestCase):
    def test_energy_conservation_and_range_agreement(self) -> None:
        theta = 39.3
        ref = _analytic_range(theta)
        res = simulate_spring_launch(
            theta,
            mass_kg=1.0,
            spring_k=200.0,
            compression_m=0.25,
            natural_length_m=0.0,
            gravity=9.8,
            dt=1e-4,
        )
        self.assertLess(float(res["max_rel_energy_err"]), 1e-5)
        self.assertLess(abs(float(res["range_m"]) - ref), 1e-5)

    def test_second_order_time_step_convergence(self) -> None:
        theta = 39.3
        ref = _analytic_range(theta)
        conv = verify_convergence(
            theta,
            ref,
            dt_coarse=2e-3,
            mass_kg=1.0,
            spring_k=200.0,
            compression_m=0.25,
            natural_length_m=0.0,
            gravity=9.8,
        )
        self.assertGreater(conv["ratio"], 3.5)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_spring_launch(0.0)
        with self.assertRaises(ValueError):
            simulate_spring_launch(45.0, dt=0.0)
        with self.assertRaises(ValueError):
            simulate_spring_launch(45.0, dt=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            simulate_spring_launch(60.0, mass_kg=10.0, spring_k=5.0, compression_m=0.1, gravity=9.8)


if __name__ == "__main__":
    unittest.main()
