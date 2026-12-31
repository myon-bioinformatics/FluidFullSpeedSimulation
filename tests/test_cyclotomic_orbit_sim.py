"""Unit tests for fluidlib.cyclotomic_orbit_sim."""

from __future__ import annotations

import math
import unittest

from fluidlib.cyclotomic_orbit_sim import (
    simulate_complex_monomial_orbit,
    simulate_cyclic_quantum_walk,
)


class CyclotomicOrbitSimTests(unittest.TestCase):
    def test_c6_and_c4_quantum_walk_match_bloch_exact(self) -> None:
        c6 = simulate_cyclic_quantum_walk(sites=6, duration_s=3.0, steps=600, hopping_rate=1.0, initial_site=0)
        self.assertLess(c6["max_norm_error"], 1e-6)
        self.assertLess(c6["max_bloch_error"], 1e-5)
        self.assertAlmostEqual(c6["final_probabilities"][1], c6["final_probabilities"][5], places=8)
        self.assertAlmostEqual(c6["final_probabilities"][2], c6["final_probabilities"][4], places=8)

        c4 = simulate_cyclic_quantum_walk(sites=4, duration_s=2.0, steps=400, hopping_rate=1.0, initial_site=0)
        self.assertLess(c4["max_norm_error"], 1e-6)
        self.assertLess(c4["max_bloch_error"], 1e-5)
        self.assertAlmostEqual(c4["final_probabilities"][1], c4["final_probabilities"][3], places=8)

    def test_complex_monomial_orbits_and_return_periods(self) -> None:
        # 60° C_6 in C^1
        o6 = simulate_complex_monomial_orbit(m=6, dimension=1, steps=12, perm=(0,), phases=(1,), z0=((1.0, 0.0),))
        self.assertEqual(o6["return_step"], 6)
        self.assertLess(o6["max_norm_error"], 1e-12)

        # 90° C_4 in C^1
        o4 = simulate_complex_monomial_orbit(m=4, dimension=1, steps=8, perm=(0,), phases=(1,), z0=((1.0, 0.0),))
        self.assertEqual(o4["return_step"], 4)
        self.assertLess(o4["max_norm_error"], 1e-12)

        # C_6 ≀ S_2 in C^2: perm=(1,0), phases=(1,2) => U^2 = -I => period 4
        o2d = simulate_complex_monomial_orbit(
            m=6, dimension=2, steps=12, perm=(1, 0), phases=(1, 2), z0=((1.0, 0.0), (0.0, 0.5))
        )
        self.assertEqual(o2d["return_step"], 4)
        self.assertLess(o2d["max_norm_error"], 1e-12)

    def test_vector_period_is_coordinate_relative_and_not_operator_order(self) -> None:
        for scale in (5e-324, 1e-300, 1e-12, 1.0, 1e100):
            for fixed in (0.0, 1.0):
                with self.subTest(scale=scale, fixed=fixed):
                    result = simulate_complex_monomial_orbit(
                        m=4, dimension=2, steps=8, perm=(0, 1), phases=(1, 0),
                        z0=((scale, 0.0), (fixed, 0.0)),
                    )
                    self.assertEqual(result["return_step"], 4)
                    self.assertEqual(result["observations"][0]["z"], result["observations"][4]["z"])
        for z0, period in (
            (((0.0, 0.0), (1.0, 0.0)), 1),
            (((0.0, 0.0), (0.0, 0.0)), 1),
        ):
            result = simulate_complex_monomial_orbit(
                m=4, dimension=2, steps=8, perm=(0, 1), phases=(1, 0), z0=z0,
            )
            self.assertEqual(result["return_step"], period)
        for z0, period in (
            (((2.0, 0.0), (2.0, 0.0)), 1),
            (((2.0, 0.0), (2.0, 1e-4)), 2),
            (((0.0, 0.0), (1e-12, 0.0)), 2),
        ):
            result = simulate_complex_monomial_orbit(
                m=6, dimension=2, steps=4, perm=(1, 0), phases=(0, 0), z0=z0,
            )
            self.assertEqual(result["return_step"], period)
        result = simulate_complex_monomial_orbit(
            m=6, dimension=1, steps=5, perm=(0,), phases=(1,), z0=((1e-12, 0.0),),
        )
        self.assertIsNone(result["return_step"])
        result = simulate_complex_monomial_orbit(
            m=6, dimension=1, steps=12, perm=(0,), phases=(1,), z0=((1e-12, 0.0),),
        )
        self.assertEqual(result["return_step"], 6)

    def test_monomial_nonfinite_squared_norm_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_complex_monomial_orbit(
                dimension=1, perm=(0,), phases=(1,), z0=((1e308, 0.0),),
            )

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_cyclic_quantum_walk(sites=2)
        with self.assertRaises(ValueError):
            simulate_cyclic_quantum_walk(sites=4, initial_site=4)
        with self.assertRaises(ValueError):
            simulate_complex_monomial_orbit(m=0, dimension=1, perm=(0,), phases=(0,), z0=((1.0, 0.0),))
        with self.assertRaises(ValueError):
            simulate_complex_monomial_orbit(m=6, dimension=2, perm=(0, 0), phases=(1, 2))
        with self.assertRaises(ValueError):
            simulate_complex_monomial_orbit(m=6, dimension=2, z0=((math.nan, 0.0), (0.0, 1.0)))


if __name__ == "__main__":
    unittest.main()
