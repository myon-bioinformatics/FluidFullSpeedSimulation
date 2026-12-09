import unittest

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

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_inverted_pendulum(0.0, 1.0)
        with self.assertRaises(ValueError):
            simulate_inverted_pendulum(0.2, 1.0, steps_per_phase=2)


if __name__ == "__main__":
    unittest.main()
