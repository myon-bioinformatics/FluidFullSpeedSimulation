"""Tests for fluidlib.polyhedral_walk_sim (stdlib unittest only)."""

from __future__ import annotations

import unittest

from fluidlib.polyhedral_walk_sim import (
    simulate_polyhedral_cayley_walk,
    simulate_polyhedral_spinor_orbit,
)


class PolyhedralWalkSimTests(unittest.TestCase):
    def test_cayley_walk_orders_and_mixing(self) -> None:
        for grp, expected_order in (("T", 12), ("O", 24), ("I", 60), ("2T", 24), ("2O", 48)):
            with self.subTest(group=grp):
                res = simulate_polyhedral_cayley_walk(group=grp, steps=40, lazy_prob=0.5, sample_count=9)
                self.assertEqual(res["model"], "polyhedral_cayley_walk")
                self.assertEqual(res["group_order"], expected_order)
                self.assertLess(float(res["max_prob_sum_error"]), 1e-12)
                self.assertLess(float(res["final_tv"]), float(res["initial_tv"]))
                obs = res["observations"]
                self.assertEqual(len(obs), 9)
                for prev, cur in zip(obs, obs[1:], strict=False):
                    self.assertLessEqual(float(cur["total_variation"]), float(prev["total_variation"]) + 1e-12)
                    self.assertGreaterEqual(float(cur["entropy"]), float(prev["entropy"]) - 1e-12)

    def test_polyhedral_spinor_orbits(self) -> None:
        for grp, order in (("2T", 3), ("2O", 4), ("2I", 5)):
            with self.subTest(group=grp):
                res = simulate_polyhedral_spinor_orbit(group=grp)
                self.assertEqual(res["model"], "polyhedral_spinor_orbit")
                self.assertEqual(res["axis_order"], order)
                self.assertEqual(res["bloch_return_step"], order)
                self.assertEqual(res["spinor_flip_step"], order)
                self.assertEqual(res["spinor_return_step"], 2 * order)
                self.assertLess(float(res["max_norm_error"]), 1e-12)

    def test_negative_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_polyhedral_cayley_walk(group="2I")
        with self.assertRaises(ValueError):
            simulate_polyhedral_cayley_walk(steps=0)
        with self.assertRaises(ValueError):
            simulate_polyhedral_cayley_walk(lazy_prob=1.0)
        with self.assertRaises(ValueError):
            simulate_polyhedral_cayley_walk(sample_count=1)
        with self.assertRaises(ValueError):
            simulate_polyhedral_spinor_orbit(group="O")
        with self.assertRaises(ValueError):
            simulate_polyhedral_spinor_orbit(group="2T", axis_order=1)


if __name__ == "__main__":
    unittest.main()
