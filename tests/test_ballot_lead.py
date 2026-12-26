"""Acceptance and still-projection checks for ballot counting."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib.ballot_lead_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.ballot_lead_sim import (
    always_leads,
    enumerate_ballot,
    lead_path,
    reflect_prefix,
    simulate_ballot_lead,
)


class BallotLeadSimTests(unittest.TestCase):
    def test_small_election_matches_the_ballot_fraction(self) -> None:
        exact = enumerate_ballot(3, 1)
        self.assertEqual(exact["orders"], 4)
        self.assertEqual(exact["always_lead_orders"], 2)
        self.assertAlmostEqual(exact["always_lead_fraction"], 0.5)
        self.assertTrue(exact["reflection_ok"])
        self.assertTrue(exact["conservation_ok"])
        tied = enumerate_ballot(4, 2)
        self.assertEqual(tied["always_lead_orders"], 5)
        self.assertEqual(tied["orders"], 15)

    def test_default_sample_conserves_votes(self) -> None:
        result = simulate_ballot_lead()
        self.assertEqual(result["schema"], "ballot-lead/v1")
        self.assertEqual(result["method"], "sample")
        self.assertTrue(result["conservation_ok"])
        self.assertEqual(result["frames"][-1]["red_counted"], 51)
        self.assertEqual(result["frames"][-1]["blue_counted"], 49)
        self.assertEqual(result["sample_final_lead"], 2)
        self.assertEqual(result["always_lead_count"], 88)
        self.assertAlmostEqual(result["always_lead_fraction"], 0.022)
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_ballot_lead(), result)

    def test_reflection_swaps_a_red_start_tie_into_a_blue_start(self) -> None:
        order = (1, 0, 1, 1)
        path = lead_path(order)
        self.assertEqual(path, (1, 0, 1, 2))
        self.assertFalse(always_leads(path))
        reflected = reflect_prefix(order, 1)
        self.assertEqual(reflected[0], 0)
        self.assertEqual(lead_path(reflected)[-1], 2)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_ballot_lead(red_votes=0)
        with self.assertRaises(ValueError):
            simulate_ballot_lead(trials=0)
        with self.assertRaises(ValueError):
            simulate_ballot_lead(seed=-1)
        with self.assertRaises(ValueError):
            enumerate_ballot(51, 49)
        with self.assertRaises(ValueError):
            lead_path((1, 2))

    def test_still_projection_builds(self) -> None:
        result = simulate_ballot_lead()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(lesson_records())
        self.assertTrue(numeric_frames(result))
        self.assertTrue(compare(result))
        doc = (Path(__file__).resolve().parents[1] / "docs/ballot-lead.md").read_text(encoding="utf-8")
        self.assertIn("| 常時リードの標本 | 88 |", doc)
        self.assertIn("| 標本の割合 | 0.022 |", doc)


if __name__ == "__main__":
    unittest.main()
