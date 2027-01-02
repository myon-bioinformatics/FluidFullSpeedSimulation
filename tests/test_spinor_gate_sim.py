"""Unit tests for fluidlib.spinor_gate_sim."""

from __future__ import annotations

import unittest

from fluidlib.spinor_gate_sim import simulate_spinor_cyclic_orbit


class SpinorGateSimTests(unittest.TestCase):
    def test_c6_and_c4_spinor_double_period(self) -> None:
        for n in (4, 6):
            res = simulate_spinor_cyclic_orbit(n=n, cycles=2, axis=(0.0, 0.0, 1.0), initial_spinor=((1.0, 0.0), (1.0, 0.0)))
            self.assertLess(res["max_norm_error"], 1e-12)
            self.assertEqual(res["bloch_return_step"], n)
            self.assertEqual(res["spinor_flip_step"], n)
            self.assertEqual(res["spinor_return_step"], 2 * n)
            self.assertEqual(len(res["observations"]), 2 * n + 1)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_spinor_cyclic_orbit(n=1)
        with self.assertRaises(ValueError):
            simulate_spinor_cyclic_orbit(cycles=0)
        with self.assertRaises(ValueError):
            simulate_spinor_cyclic_orbit(axis=(0.0, 0.0, 0.0))
        with self.assertRaises(ValueError):
            simulate_spinor_cyclic_orbit(initial_spinor=((0.0, 0.0), (0.0, 0.0)))


if __name__ == "__main__":
    unittest.main()
