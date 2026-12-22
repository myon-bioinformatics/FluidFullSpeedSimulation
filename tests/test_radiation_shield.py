"""Acceptance and still-projection checks for the radiation shield."""
import unittest
from pathlib import Path

from fluidlib.radiation_shield_guide import LESSON_STEPS, radiation_lesson_records, radiation_state_frames
from fluidlib.radiation_shield_sim import simulate_radiation_shield
from fluidlib.ssis_fresnel_afir_bind import load_radiation_shield_reference
from scripts.radiation_shield import DOC, observations, report


class RadiationShieldSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_radiation_shield_reference()
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_radiation_shield_reference.py")
        self.assertFalse(ref.radiation_shield_facts()["reactor_model"])

    def test_half_layers_and_hydrogen_scatter(self) -> None:
        res = simulate_radiation_shield()
        self.assertAlmostEqual(res["five_layer_transmission"], 0.03125, places=12)
        self.assertEqual(res["printed_lead_transmission"], 0.033)
        self.assertFalse(res["printed_label_is_exact_fraction"])
        self.assertTrue(res["hydrogen_halves_each_hit"])
        self.assertEqual(res["alpha_daughter_mass"], 237)
        self.assertEqual(res["alpha_daughter_charge"], 93)
        self.assertFalse(res["reactor_model"])
        self.assertFalse(res["animation_played"])

    def test_still_records_and_document(self) -> None:
        res = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(radiation_lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(radiation_state_frames(res)[0]), ["frames"])
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, res), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
