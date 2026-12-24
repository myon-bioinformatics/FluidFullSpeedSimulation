"""Acceptance and still-projection checks for lattice random walks."""

from __future__ import annotations

import unittest

from pathlib import Path

from fluidlib.lattice_walk_guide import compare, lesson_records, numeric_frames
from fluidlib.lattice_walk_sim import compare_dimensions, simulate_lattice_walk


class LatticeWalkSimTests(unittest.TestCase):
    def test_default_walk_conserves_walkers(self) -> None:
        result = simulate_lattice_walk()
        self.assertEqual(result["schema"], "lattice-walk/v1")
        self.assertTrue(result["conservation_ok"])
        self.assertEqual(result["remaining"] + result["returned"], 100)
        self.assertEqual(result["frames"][0]["remaining"], 100)
        self.assertEqual(len(result["frames"]), 21)
        self.assertEqual(simulate_lattice_walk(), result)

    def test_two_dimensions_return_more_than_three(self) -> None:
        compared = compare_dimensions()
        self.assertTrue(compared["conservation_ok"])
        self.assertTrue(compared["plane_returns_more"])
        self.assertGreater(compared["plane"]["returned"], compared["space"]["returned"])

    def test_uncensored_mean_square_stays_near_the_step_count(self) -> None:
        result = simulate_lattice_walk(walkers=400, steps=20, seed=11)
        self.assertGreater(result["mean_square_m2"], 10.0)
        self.assertLess(result["mean_square_m2"], 30.0)

    def test_odd_first_steps_do_not_return(self) -> None:
        result = simulate_lattice_walk(steps=1)
        self.assertEqual(result["returned"], 0)
        self.assertEqual(result["remaining"], 100)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_lattice_walk(dimension=4)
        with self.assertRaises(ValueError):
            simulate_lattice_walk(walkers=0)
        with self.assertRaises(ValueError):
            simulate_lattice_walk(steps=-1)
        with self.assertRaises(ValueError):
            simulate_lattice_walk(seed=-1)

    def test_still_projection_builds(self) -> None:
        compared = compare_dimensions()
        self.assertTrue(lesson_records())
        self.assertTrue(numeric_frames(compared))
        self.assertTrue(compare(compared))
        doc = (Path(__file__).resolve().parents[1] / "docs/lattice-walk.md").read_text(encoding="utf-8")
        self.assertIn("| 20 歩後の残数 | 50 | 64 |", doc)
        self.assertIn("| 20 歩後の回帰 | 50 | 36 |", doc)


if __name__ == "__main__":
    unittest.main()
