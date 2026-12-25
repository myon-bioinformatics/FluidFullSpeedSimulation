"""Acceptance and still-projection checks for epicycle reconstruction."""

from __future__ import annotations

import cmath, math, unittest

from fluidlib.epicycle_fourier_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.epicycle_fourier_sim import (fourier_coefficients, reconstruction_rms,
                                            simulate_epicycle_fourier, star_samples)
from scripts.epicycle_fourier import DOC, document, observations, report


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

    def test_even_and_odd_samples_preserve_all_harmonics(self) -> None:
        for count in (8, 9, 31, 32, 33):
            with self.subTest(count=count):
                half = count // 2
                # The positive highest harmonic is lost by the former odd-count range.
                edge = [cmath.exp(2j * math.pi * half * k / count) for k in range(count)]
                for samples in (edge, star_samples(count)):
                    coefficients = fourier_coefficients(samples)
                    self.assertEqual(len(coefficients), count)
                    self.assertEqual(len({k % count for k, _ in coefficients}), count)
                    self.assertAlmostEqual(sum(abs(c)**2 for _, c in coefficients),
                                           sum(abs(v)**2 for v in samples) / count, places=12)
                    self.assertLess(reconstruction_rms(samples, count), 1e-12)
                self.assertLess(reconstruction_rms(edge, 1), 1e-12)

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
        self.assertEqual(document(result), source)
        self.assertIn("二乗平均平方根誤差（RMS）", source)
        self.assertIn("二乗平均平方根誤差（RMS）", numeric_frames(result)[0]["frames"]["title"])
        self.assertIn("二乗平均平方根誤差（RMS）", compare(result)[0]["compare"]["caption"])
        self.assertIn(f"| 円 32 のRMS誤差 | {result['rms_thirty_two']:.12g} |", source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
