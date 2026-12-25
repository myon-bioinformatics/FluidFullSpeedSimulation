"""Acceptance checks for the boot, LINE, and IC-card situation walks."""

import unittest
from pathlib import Path

from fluidlib.situation_transition_guide import (
    card_state_frames,
    situation_rate_records,
    situation_step_records,
)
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
        self.assertEqual(boot["axis"], "step")
        self.assertFalse(boot["timeline_printed"])
        self.assertEqual([frame["step"] for frame in boot["frames"]], list(range(len(boot["frames"]))))
        self.assertEqual(boot["frames"][-1]["progress"], 1.0)
        self.assertFalse(all(
            later["elapsed_delay_s"] > earlier["elapsed_delay_s"]
            for earlier, later in zip(boot["frames"], boot["frames"][1:])
        ))

        line = simulate_line_message()
        self.assertTrue(line["round_trip"])
        self.assertEqual(line["shown_text"], "おはよう")
        self.assertFalse(line["relay_sees_plaintext"])
        self.assertAlmostEqual(line["fiber_delay_s"], line["fiber_delay_closed_form_s"], places=15)
        self.assertAlmostEqual(line["fiber_rate_per_s"] * line["fiber_delay_s"], 1.0, places=12)
        steps = [frame["step"] for frame in line["frames"]]
        self.assertEqual(steps, list(range(len(steps))))
        self.assertEqual(line["frames"][0]["progress"], 0.0)
        self.assertEqual(line["frames"][-1]["progress"], 1.0)
        fiber_frame = next(frame for frame in line["frames"] if frame["state"] == "fiber")
        self.assertAlmostEqual(fiber_frame["rate_per_s"], line["fiber_rate_per_s"], places=12)
        self.assertIsNone(line["frames"][0]["rate_per_s"])
        self.assertGreater(line["arrival_s"], line["fiber_delay_s"])
        self.assertFalse(line["model_seal_is_letter_sealing"])

        card = simulate_ic_card()
        self.assertEqual(card["remaining"], 780)
        self.assertTrue(card["printed_remaining_matches"])
        self.assertGreaterEqual(card["peak_emf_v"], 0.001)
        self.assertEqual(card["powered_at_m"], 0.01)
        self.assertEqual(card["states"][-1], "settled")
        self.assertFalse(card["video_prints_coil_voltage"])
        self.assertEqual(card["axis"], "step")
        self.assertEqual([frame["step"] for frame in card["frames"]], list(range(len(card["frames"]))))
        self.assertEqual(card["frames"][-1]["progress"], 1.0)
        self.assertEqual(line["axis"], "step")

        again = simulate_situations()
        self.assertEqual(again["line"]["fiber_delay_s"], line["fiber_delay_s"])
        step_records = situation_step_records(again)
        self.assertEqual(step_records[0]["multi-series"]["axes"]["x"]["label"], "ステップ")
        rate_records = situation_rate_records(again)
        self.assertEqual(rate_records[0]["multi-series"]["axes"]["y"]["label"], "1/t")
        self.assertTrue(card_state_frames(again))

    def test_card_power_step_uses_first_threshold_crossing_not_last_sample(self) -> None:
        for threshold, step, distance in ((0.0001, 1, 0.04), (0.0004, 1, 0.04),
                                          (0.0007, 2, 0.02), (0.0008, 2, 0.02),
                                          (0.001, 3, 0.01), (0.0016, 3, 0.01)):
            with self.subTest(threshold=threshold):
                card = simulate_ic_card(threshold_v=threshold)
                crossing = next(sample for sample in card["samples"]
                                if abs(sample.get("emf_v", 0.0)) >= threshold)
                powered = next(frame for frame in card["frames"] if frame["state"] == "powered")
                self.assertEqual(crossing["step"], step)
                self.assertEqual(card["powered_at_m"], distance)
                self.assertEqual(card["powered_at_m"], crossing["distance_m"])
                self.assertEqual(powered["delay_s"], crossing["time_s"])
                self.assertEqual(powered["elapsed_delay_s"], crossing["time_s"])
                self.assertEqual(powered["rate_per_s"], 1.0 / crossing["time_s"])
                self.assertEqual(card["frames"][-1]["elapsed_delay_s"], crossing["time_s"])
                self.assertEqual(card["frames"][-1]["progress"], 1.0)
                self.assertFalse(card["timeline_printed"])
                self.assertFalse(card["video_prints_coil_voltage"])
        with self.assertRaisesRegex(ValueError, "did not induce enough emf"):
            simulate_ic_card(threshold_v=0.002)

    def test_unstable_voltage_and_short_balance_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_pc_boot(voltage_stable=False)
        with self.assertRaises(ValueError):
            simulate_ic_card(balance=100, fare=220)
        with self.assertRaises(ValueError):
            simulate_line_message(text="")


if __name__ == "__main__":
    unittest.main()
