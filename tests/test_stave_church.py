"""Acceptance checks for the stave-church assembly walk."""

import unittest
from pathlib import Path

from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference
from fluidlib.stave_church_sim import BUILD_ORDER, simulate_stave_church


class StaveChurchSimTests(unittest.TestCase):
    def test_roof_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_ssis_reference("stave_roof")
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_stave_roof_reference.py",
        )
        self.assertFalse(ref.stave_roof_display_facts()["video_prints_pitch"])

    def test_walk_uses_steps_and_the_snow_closed_form(self) -> None:
        result = simulate_stave_church()
        self.assertEqual(result["states"], list(BUILD_ORDER))
        self.assertEqual(result["axis"], "step")
        self.assertFalse(result["timeline_printed"])
        self.assertEqual([frame["step"] for frame in result["frames"]], list(range(len(BUILD_ORDER))))
        self.assertEqual(result["final_progress"], 1.0)
        self.assertTrue(all(frame["rate"] is None for frame in result["frames"]))
        self.assertEqual(result["frame_corners"], 4)
        self.assertEqual(result["board_seams"], 7)
        self.assertEqual(result["uncovered_seams"], 0)
        self.assertEqual(result["roof_tiers"], 3)
        self.assertEqual(result["materials"], ("stone", "wood", "tar"))
        self.assertTrue(result["shallow_snow_holds"])
        self.assertTrue(result["steep_snow_slides"])
        self.assertEqual(result["last_state"], "standing")
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_stave_church(), result)


if __name__ == "__main__":
    unittest.main()
