"""Acceptance and still-projection checks for the square wave and heat modes."""
import math
import unittest
from pathlib import Path

from fluidlib.fourier_square_guide import LESSON_STEPS, fourier_lesson_records, fourier_state_frames
from fluidlib.fourier_square_sim import simulate_fourier_square
from fluidlib.ssis_fresnel_afir_bind import load_heat_diffusion_reference
from scripts.fourier_square import DOC, observations, report


class FourierSquareSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_heat_diffusion_reference()
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_heat_diffusion_1d_reference.py")
        self.assertTrue(hasattr(ref, "heat_diffusion_1d_series"))

    def test_partial_sums_and_heat_modes(self) -> None:
        res = simulate_fourier_square()
        self.assertAlmostEqual(res["partials"][0]["midpoint"], 4.0 / math.pi, places=12)
        self.assertLess(abs(res["forty_term_midpoint"] - 1.0), 0.02)
        self.assertLess(res["mode1_error"], 1.0e-3)
        self.assertLess(res["mode2_error"], 0.01)
        self.assertTrue(res["mode2_smaller"])
        self.assertFalse(res["animation_played"])

    def test_still_records_and_document(self) -> None:
        res = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(fourier_lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(fourier_state_frames(res)[0]), ["frames"])
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, res), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
