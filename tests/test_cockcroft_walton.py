"""Discrete acceptance for the Cockcroft-Walton ladder."""
import unittest

from fluidlib.cockcroft_walton_sim import first_cycle_part1, simulate_cockcroft_walton


class CockcroftWaltonSimTests(unittest.TestCase):
    def test_part1_first_cycle(self) -> None:
        row = first_cycle_part1()
        self.assertEqual(row["immediate_positive_v1"], 0.0)
        self.assertEqual(row["immediate_positive_v2"], 1.0)
        self.assertAlmostEqual(row["settled_positive_v1"], 1.0, places=12)
        self.assertAlmostEqual(row["settled_positive_v2"], 1.0, places=12)
        self.assertAlmostEqual(row["immediate_negative_v1"], 1.0, places=12)
        self.assertAlmostEqual(row["immediate_negative_v2"], -1.0, places=12)
        self.assertAlmostEqual(row["settled_negative_v1"], 0.0, places=12)
        self.assertAlmostEqual(row["settled_negative_v2"], 0.0, places=12)

    def test_three_stage_ladder_approaches_the_closed_form(self) -> None:
        res = simulate_cockcroft_walton(stages=3, cycles=220)
        self.assertLess(res["odd_error_v"], 1e-3)
        self.assertLess(res["even_error_v"], 1e-3)
        self.assertEqual(res["expected_odd_v"], 5.0)
        self.assertEqual(res["expected_even_v"], 7.0)
        self.assertEqual(res["printed_source_v"], 1.0)
        self.assertEqual(res["preview_diode_ends_v"], 1.0)
        self.assertFalse(res["frame_printed_two_volt"])
        self.assertFalse(res["animation_played"])


if __name__ == "__main__":
    unittest.main()
