"""Tests for fluidlib.spring_launch_verlet."""

import unittest

from fluidlib.spring_launch_verlet import simulate_spring_launch


class SpringLaunchVerletTests(unittest.TestCase):
    def test_energy_conservation_and_self_refinement(self) -> None:
        theta = 39.3
        coarse = simulate_spring_launch(theta, gravity=9.8, dt=2e-3)
        fine = simulate_spring_launch(theta, gravity=9.8, dt=1e-4)
        self.assertLess(float(fine["max_rel_energy_err"]), 1e-5)
        self.assertLess(abs(float(coarse["range_m"]) - float(fine["range_m"])), 1e-3)
        self.assertGreater(len(list(fine["trajectory"])), 2)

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
