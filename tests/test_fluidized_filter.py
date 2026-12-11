"""Tests for fluidlib.fluidized_filter."""

import math
import unittest

from fluidlib.fluidized_filter import simulate_filter_media


class FluidizedFilterTests(unittest.TestCase):
    def test_fluidized_avoids_clogging_and_conserves_mass(self) -> None:
        fluidized = simulate_filter_media(mode="fluidized", days=14, aeration_l_per_min=12.0)
        roll = simulate_filter_media(mode="roll", days=14)

        self.assertTrue(fluidized["mass_conserved"])
        self.assertTrue(roll["mass_conserved"])
        self.assertEqual(fluidized["trapped_solids_g"], 0.0)
        self.assertEqual(fluidized["final_clog_ratio"], 0.0)
        self.assertGreater(roll["trapped_solids_g"], 0.0)
        self.assertGreater(fluidized["nitrified_g"], roll["nitrified_g"])

        total_roll = (
            roll["nitrified_g"]
            + roll["trapped_solids_g"]
            + roll["effluent_unconverted_g"]
            + roll["cleaned_removed_g"]
        )
        self.assertTrue(math.isclose(total_roll, roll["total_in_g"], rel_tol=1e-12))

    def test_weekly_cleaning_resets_roll_trapped_solids(self) -> None:
        cleaned = simulate_filter_media(mode="roll", days=14, clean_interval_days=7)
        self.assertTrue(cleaned["mass_conserved"])
        self.assertEqual(cleaned["trapped_solids_g"], 0.0)
        self.assertGreater(cleaned["cleaned_removed_g"], 0.0)

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_filter_media(mode="sponge")
        with self.assertRaises(ValueError):
            simulate_filter_media(days=0)
        with self.assertRaises(ValueError):
            simulate_filter_media(waste_load_g_per_day=float("nan"))
        with self.assertRaises(ValueError):
            simulate_filter_media(clog_capacity_g=0.0)


if __name__ == "__main__":
    unittest.main()
