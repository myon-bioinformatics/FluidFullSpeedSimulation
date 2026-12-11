"""Unit tests for fluidlib.falling_chain_sim."""

import unittest

from fluidlib.falling_chain_sim import simulate_falling_chain


class FallingChainSimTests(unittest.TestCase):
    def test_peak_is_3x_mass_and_time_average_is_1x_mass(self) -> None:
        res = simulate_falling_chain(mass_kg=1.0, length_m=1.0, steps=4000, sample_count=8)
        self.assertAlmostEqual(res["peak_scale_mass_kg"], 3.0, delta=1e-2)
        self.assertAlmostEqual(res["mean_scale_mass_kg"], 1.0, delta=1e-4)
        self.assertLess(res["rel_impulse_err"], 1e-4)
        self.assertLess(res["rel_mass_err"], 1e-12)
        self.assertGreaterEqual(len(res["samples"]), 8)
        mid = res["samples"][len(res["samples"]) // 2 - 1]
        self.assertAlmostEqual(mid["effective_coeff"], 3.0, delta=1e-3)
        self.assertAlmostEqual(mid["impulse_mass_kg"], 2.0 * mid["static_mass_kg"], delta=1e-3)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_falling_chain(mass_kg=0.0)
        with self.assertRaises(ValueError):
            simulate_falling_chain(length_m=-1.0)
        with self.assertRaises(ValueError):
            simulate_falling_chain(steps=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            simulate_falling_chain(sample_count=-1)


if __name__ == "__main__":
    unittest.main()
