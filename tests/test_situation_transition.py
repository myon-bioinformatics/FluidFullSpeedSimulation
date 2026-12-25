"""Acceptance checks for the boot, LINE, and IC-card situation walks."""

import unittest
from pathlib import Path

from fluidlib.situation_transition_sim import (
    simulate_ic_card,
    simulate_line_message,
    simulate_pc_boot,
    simulate_situations,
)
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference


class SituationTransitionSimTests(unittest.TestCase):
    def test_fiber_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_ssis_reference("fiber_propagation")
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_fiber_propagation_reference.py",
        )
        self.assertFalse(ref.fiber_propagation_display_facts()["video_prints_fiber_length"])

    def test_three_walks_keep_order_delay_and_fare(self) -> None:
        boot = simulate_pc_boot()
        self.assertTrue(boot["logo_before_copy"])
        self.assertTrue(boot["desktop_after_sign_in"])
        self.assertAlmostEqual(boot["copy_s"], 4.0, places=12)
        self.assertEqual(boot["states"][0], "off")
        self.assertEqual(boot["states"][-1], "desktop")
        self.assertFalse(boot["animation_played"])

        line = simulate_line_message()
        self.assertTrue(line["round_trip"])
        self.assertEqual(line["shown_text"], "おはよう")
        self.assertFalse(line["relay_sees_plaintext"])
        self.assertAlmostEqual(line["fiber_delay_s"], line["fiber_delay_closed_form_s"], places=15)
        self.assertGreater(line["arrival_s"], line["fiber_delay_s"])
        self.assertFalse(line["model_seal_is_letter_sealing"])

        card = simulate_ic_card()
        self.assertEqual(card["remaining"], 780)
        self.assertTrue(card["printed_remaining_matches"])
        self.assertGreaterEqual(card["peak_emf_v"], 0.001)
        self.assertEqual(card["powered_at_m"], 0.01)
        self.assertEqual(card["states"][-1], "settled")
        self.assertFalse(card["video_prints_coil_voltage"])

        again = simulate_situations()
        self.assertEqual(again["line"]["fiber_delay_s"], line["fiber_delay_s"])

    def test_unstable_voltage_and_short_balance_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_pc_boot(voltage_stable=False)
        with self.assertRaises(ValueError):
            simulate_ic_card(balance=100, fare=220)
        with self.assertRaises(ValueError):
            simulate_line_message(text="")


if __name__ == "__main__":
    unittest.main()
