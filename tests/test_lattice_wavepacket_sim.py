"""Tests for fluidlib.lattice_wavepacket_sim (stdlib unittest only)."""

from __future__ import annotations

import math
import unittest

from fluidlib.lattice_wavepacket_sim import simulate_2d_lattice_walk


class LatticeWavepacketSimTests(unittest.TestCase):
    def test_square_and_triangular_conservation_symmetry_and_bandwidth(self) -> None:
        for lattice, coord, rot_order, expected_bw in (
            ("square", 4, 4, 8.0),
            ("triangular", 6, 6, 9.0),
        ):
            with self.subTest(lattice=lattice):
                res = simulate_2d_lattice_walk(
                    lattice=lattice,
                    size=6,
                    duration_s=1.5,
                    steps=240,
                    hopping_rate=1.0,
                    sample_count=9,
                )
                self.assertEqual(res["model"], "lattice_2d_walk")
                self.assertEqual(res["coordination"], coord)
                self.assertEqual(res["rotational_order"], rot_order)
                self.assertEqual(len(res["observations"]), 9)
                self.assertLess(float(res["max_norm_error"]), 1e-6)
                self.assertLess(float(res["max_energy_error"]), 1e-6)
                self.assertLess(float(res["max_symmetry_error"]), 1e-12)
                self.assertTrue(math.isclose(float(res["bandwidth"]), expected_bw, abs_tol=1e-12))

    def test_negative_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(lattice="pentagonal")
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(size=2)
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(size=17)
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(duration_s=0.0)
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(hopping_rate=-1.0)
        with self.assertRaises(ValueError):
            simulate_2d_lattice_walk(sample_count=1)


if __name__ == "__main__":
    unittest.main()
