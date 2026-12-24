"""Acceptance and still-projection checks for the circle of Apollonius."""

from __future__ import annotations

import unittest

from fluidlib.apollonius_guide import compare, lesson_records, numeric_frames
from fluidlib.apollonius_sim import sample_apollonius


class ApolloniusSimTests(unittest.TestCase):
    def test_default_samples_keep_the_ratio(self) -> None:
        result = sample_apollonius()
        self.assertEqual(result["schema"], "apollonius-sample/v1")
        self.assertTrue(result["ratio_ok"])
        self.assertTrue(result["orthogonal_ok"])
        self.assertAlmostEqual(result["centre_m"], 5.0 / 3.0, places=12)
        self.assertAlmostEqual(result["radius_m"], 4.0 / 3.0, places=12)
        self.assertEqual(sample_apollonius(), result)

    def test_other_ratio_moves_the_circle(self) -> None:
        wider = sample_apollonius(ratio=1.5)
        tighter = sample_apollonius(ratio=3.0)
        self.assertTrue(wider["ratio_ok"])
        self.assertTrue(tighter["ratio_ok"])
        self.assertGreater(wider["radius_m"], tighter["radius_m"])
        self.assertGreater(wider["centre_m"], tighter["centre_m"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            sample_apollonius(ratio=1.0)
        with self.assertRaises(ValueError):
            sample_apollonius(ratio=0.0)
        with self.assertRaises(ValueError):
            sample_apollonius(samples=3)
        with self.assertRaises(ValueError):
            sample_apollonius(half_separation_m=0.0)

    def test_still_projection_builds(self) -> None:
        result = sample_apollonius()
        self.assertTrue(lesson_records())
        self.assertTrue(numeric_frames(result))
        self.assertTrue(compare(result))


if __name__ == "__main__":
    unittest.main()
