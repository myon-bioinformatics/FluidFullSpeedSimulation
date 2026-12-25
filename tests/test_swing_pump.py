"""Acceptance and still-projection checks for swing pumping."""

import unittest
from pathlib import Path

from fluidlib.swing_pump_guide import swing_pump_state_frames
from fluidlib.swing_pump_sim import _ssis, simulate_swing_pump


class SwingPumpSimTests(unittest.TestCase):
    def test_vendor_is_the_pinned_copy(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_swing_pump_reference.py")

    def test_bottom_stands_grow_the_amplitude_and_a_top_stand_does_not(self) -> None:
        res = simulate_swing_pump()
        self.assertLess(res["max_speed_error"], 1e-12)
        self.assertLess(res["max_angle_error"], 1e-12)
        self.assertTrue(res["top_stand_unchanged"])
        self.assertTrue(res["doubled"])
        self.assertEqual(res["cycles_to_exceed_double"], 5)
        four = simulate_swing_pump(cycles=4)
        self.assertFalse(four["doubled"])

    def test_still_frames_name_the_start_and_the_fifth_cycle(self) -> None:
        records = swing_pump_state_frames()
        text = str(records)
        self.assertIn("開始", text)
        self.assertIn("5 回目", text)
