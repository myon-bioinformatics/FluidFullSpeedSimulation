import math
import unittest
from unittest.mock import patch

from fluidlib.inverted_pendulum import simulate_inverted_pendulum


class InvertedPendulumDiscretizationTests(unittest.TestCase):
    def test_half_tilt_stops_both_rod_and_cart_and_refines_with_dt(self):
        coarse = simulate_inverted_pendulum(0.2, 1.0, steps_per_phase=40)
        fine = simulate_inverted_pendulum(0.2, 1.0, steps_per_phase=400)

        self.assertLess(abs(fine["final_theta"]), 1e-4)
        self.assertLess(abs(fine["final_cart_vel"]), 1e-6)
        self.assertLess(abs(fine["final_theta"]), abs(coarse["final_theta"]))

    def test_mismatched_tilt_leaves_residual_cart_velocity(self):
        sym = simulate_inverted_pendulum(0.2, 1.0, theta1=0.2, steps_per_phase=200)
        self.assertLess(abs(sym["final_theta"]), 1e-3)
        self.assertLess(sym["final_cart_vel"], -0.4)

    def test_each_midpoint_reuses_one_cosine_and_preserves_signed_area(self):
        for steps in (4, 40, 400):
            for theta1 in (0.05, 0.1, 0.2):
                with self.subTest(steps=steps, theta1=theta1):
                    with patch("fluidlib.inverted_pendulum.math.cos", wraps=math.cos) as cosine:
                        result = simulate_inverted_pendulum(0.2, 0.7, theta1=theta1,
                                                            g=9.81, half_period=0.3, steps_per_phase=steps)
                    self.assertEqual(cosine.call_count, 2 * steps)
                    expected = 9.81 * 0.3 * (0.2 - 2 * theta1) / 2
                    self.assertAlmostEqual(result["final_cart_vel"], expected, places=12)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_inverted_pendulum(0.0, 1.0)
        with self.assertRaises(ValueError):
            simulate_inverted_pendulum(0.2, 1.0, steps_per_phase=2)


if __name__ == "__main__":
    unittest.main()
