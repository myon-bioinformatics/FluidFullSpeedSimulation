"""Acceptance checks for the secret-observatory excavation walk."""

import unittest
from pathlib import Path

from fluidlib.observatory_sim import BUILD_ORDER, simulate_observatory
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference


class ObservatorySimTests(unittest.TestCase):
    def test_observatory_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_ssis_reference("observatory")
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_observatory_reference.py",
        )
        facts = ref.observatory_display_facts()
        self.assertFalse(facts["video_prints_pitch"])
        self.assertFalse(facts["video_prints_friction"])

    def test_walk_uses_steps_and_the_chute_closed_form(self) -> None:
        result = simulate_observatory()
        self.assertEqual(result["states"], list(BUILD_ORDER))
        self.assertEqual(result["axis"], "step")
        self.assertFalse(result["timeline_printed"])
        self.assertEqual([frame["step"] for frame in result["frames"]], list(range(len(BUILD_ORDER))))
        self.assertEqual(result["final_progress"], 1.0)
        self.assertTrue(all(frame["rate"] is None for frame in result["frames"]))
        self.assertEqual(result["printed_heights_m"], (1, 3, 8, 12, 16, 20))
        self.assertTrue(result["heights_increase"])
        self.assertEqual(result["landing_heights_m"], (4, 8, 12, 16, 20))
        self.assertEqual(result["landing_count"], 5)
        self.assertTrue(result["model_bolt_reaches"])
        self.assertFalse(result["model_short_bolt_reaches"])
        self.assertEqual(result["pillar_half_span_m"], 3.0)
        self.assertTrue(result["shallow_chute_holds"])
        self.assertTrue(result["steep_chute_slides"])
        self.assertGreater(result["conductor_resistance_ohm"], 0.0)
        self.assertGreater(result["model_conductor_current_a"], 0.0)
        self.assertEqual(result["last_state"], "observatory")
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_observatory(), result)


if __name__ == "__main__":
    unittest.main()
