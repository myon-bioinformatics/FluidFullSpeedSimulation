"""Tests for fluidlib.spring_launch_verlet."""

import math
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

    def test_phase_times_and_ground_contact(self) -> None:
        result = simulate_spring_launch(39.3, gravity=9.8, dt=1e-4)
        for key, expected in (
            ("acceleration_time_s", 0.12112835950016423),
            ("flight_time_s", 0.3962327708397337),
            ("total_time_s", 0.517361130339898),
            ("range_m", 0.9399033800003241),
        ):
            self.assertAlmostEqual(result[key], expected, delta=2e-6)
        self.assertEqual(result["total_time_s"],
                         result["acceleration_time_s"] + result["flight_time_s"])
        self.assertEqual(result["trajectory"][-1], (result["range_m"], 0.0))

    def test_first_step_landing_and_sampling_do_not_change_physics(self) -> None:
        inputs = dict(gravity=9.8, dt=0.002)
        short = simulate_spring_launch(0.05, **inputs)
        self.assertGreater(short["flight_time_s"], 0.0)
        self.assertLess(short["flight_time_s"], inputs["dt"])
        self.assertEqual(len(short["trajectory"]), 2)
        self.assertEqual(short["trajectory"][-1], (short["range_m"], 0.0))
        sparse = simulate_spring_launch(39.3, sample_stride=500, **inputs)
        dense = simulate_spring_launch(39.3, sample_stride=1, **inputs)
        self.assertGreater(len(dense["trajectory"]), len(sparse["trajectory"]))
        self.assertEqual({k: v for k, v in sparse.items() if k != "trajectory"},
                         {k: v for k, v in dense.items() if k != "trajectory"})

    def test_insufficient_energy_and_zero_release_speed(self) -> None:
        angle, gravity, compression = 30.0, 8.0, 0.25
        threshold = 2.0 * gravity * math.sin(math.radians(angle)) / compression
        # Initially moves for 0.75*threshold but cannot leave the spring.
        for k in (threshold / 4, threshold * 0.75, threshold):
            with self.subTest(k=k), self.assertRaisesRegex(ValueError, "insufficient spring energy"):
                simulate_spring_launch(angle, gravity=gravity, compression_m=compression,
                                       spring_k=k)
        with self.assertRaisesRegex(ValueError, "stability interval"):
            simulate_spring_launch(39.3, dt=0.2)

    def test_stable_step_can_fail_to_resolve_release(self) -> None:
        # Stored energy is above the release threshold, but coarse steps
        # may predict a backward release or a premature stall.
        inputs = dict(gravity=8.0, spring_k=35.2)
        for dt in (0.27, 0.2):
            self.assertLess(dt * math.sqrt(inputs["spring_k"]), 2.0)
            with self.subTest(dt=dt), self.assertRaisesRegex(ValueError, "dt cannot resolve positive-speed release"):
                simulate_spring_launch(30.0, dt=dt, **inputs)
        coarse = simulate_spring_launch(30.0, dt=1e-3, **inputs)
        fine = simulate_spring_launch(30.0, dt=1e-4, **inputs)
        self.assertAlmostEqual(fine["v0_mps"], math.sqrt(0.2), delta=1e-6)
        self.assertGreater(fine["flight_time_s"], 0.0)
        self.assertLess(fine["max_rel_energy_err"], coarse["max_rel_energy_err"])
        self.assertLess(fine["max_rel_energy_err"], 1e-5)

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
