"""Regression for the phase and relaxation conventions of unit-spin precession."""

import math
import unittest

from fluidlib.spin_precession_sim import simulate_spin_precession


class SpinPrecessionConventionTest(unittest.TestCase):
    def test_positive_damping_relaxes_towards_field(self) -> None:
        time_s = math.pi / 4
        initial = simulate_spin_precession(0.0, 1000)
        undamped = simulate_spin_precession(time_s, 1000, damping_alpha=0.0)
        damped = simulate_spin_precession(time_s, 1000)
        self.assertAlmostEqual(undamped["mz"], initial["mz"], places=10)
        self.assertGreater(damped["mz"], initial["mz"])
        self.assertAlmostEqual(damped["mx"], 0.0, places=9)
        self.assertGreater(damped["my"], 0.0)
