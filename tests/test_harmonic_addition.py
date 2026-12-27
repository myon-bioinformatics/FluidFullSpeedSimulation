"""Acceptance and still-projection checks for harmonic addition."""

from __future__ import annotations

import math
import unittest

from fluidlib.harmonic_addition_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.harmonic_addition_sim import simulate_harmonic_addition
from scripts.harmonic_addition import DOC, observations, report


class HarmonicAdditionSimTests(unittest.TestCase):
    def test_peaks_and_cancellation(self) -> None:
        result = simulate_harmonic_addition()
        self.assertEqual(result["schema"], "harmonic-addition/v1")
        self.assertTrue(result["peak_is_root_two"])
        self.assertTrue(result["peak_below_two"])
        self.assertAlmostEqual(result["peak_angle_deg"], 45.0, places=9)
        self.assertTrue(result["weighted_is_five"])
        self.assertTrue(result["mixed_differs"])
        self.assertTrue(result["cancellation_ok"])
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_harmonic_addition(), result)

    def test_weighted_peak_angle_is_its_own_sample(self) -> None:
        analytic_angle = math.degrees(math.atan2(3.0, 4.0))
        for count in (36, 37, 360, 720):
            with self.subTest(samples=count):
                result = simulate_harmonic_addition(samples=count)
                angle = result["weighted_peak_angle_deg"]
                self.assertLessEqual(abs(angle - analytic_angle), 180.0 / count + 1e-12)
                self.assertAlmostEqual(result["weighted_peak"],
                                       3 * math.sin(math.radians(angle)) + 4 * math.cos(math.radians(angle)))
        result = simulate_harmonic_addition()
        self.assertEqual(result["weighted_peak_angle_deg"], 37.0)
        frames = numeric_frames(result)[0]["frames"]["frames"]
        self.assertEqual(frames[1]["checklist"]["sections"][0]["items"][1]["label"], "角 / 度  37.0")

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_harmonic_addition(samples=12)
        with self.assertRaises(ValueError):
            simulate_harmonic_addition(tone_samples=4)

    def test_still_records_and_document(self) -> None:
        result = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(numeric_frames(result)[0]), ["frames"])
        self.assertTrue(compare(result))
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, result), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
