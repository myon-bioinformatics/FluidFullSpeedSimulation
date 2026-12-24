"""Acceptance and still-projection checks for epicycle reconstruction."""

from __future__ import annotations

import unittest

from fluidlib.epicycle_fourier_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.epicycle_fourier_sim import simulate_epicycle_fourier
from scripts.epicycle_fourier import DOC, observations, report


class EpicycleFourierSimTests(unittest.TestCase):
    def test_star_error_falls_and_opposition_is_retrograde(self) -> None:
        result = simulate_epicycle_fourier()
        self.assertEqual(result["schema"], "epicycle-fourier/v1")
        self.assertTrue(result["error_falls"])
        self.assertLess(result["rms_thirty_two"], 0.002)
        self.assertTrue(result["opposition_retrograde"])
        self.assertTrue(result["retrograde_ok"])
        self.assertGreater(result["retrograde_samples"], 0)
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_epicycle_fourier(), result)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_epicycle_fourier(samples=4)
        with self.assertRaises(ValueError):
            simulate_epicycle_fourier(mars_samples=8)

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
