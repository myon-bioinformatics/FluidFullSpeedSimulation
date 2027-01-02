"""Unit tests for fluidlib.magsafe_gap_cycle_sim (#1103)."""

import unittest

from fluidlib.magsafe_gap_cycle_sim import simulate_magsafe_gap_cycle


class MagsafeGapCycleTests(unittest.TestCase):
    def test_default_cycle_captures_and_releases_at_thresholds(self) -> None:
        # Approach 8 -> 0 mm over 1.6 s (5 mm/s): capture at gap 2 mm
        # is t = 1.2 s.  Retreat 0 -> 8 mm over the last 1.6 s starts
        # at 2.4 s; release just past gap 4 mm is t ~= 3.2 s.
        result = simulate_magsafe_gap_cycle()
        self.assertAlmostEqual(result["capture_time_s"], 1.2, delta=0.01)
        self.assertAlmostEqual(result["release_time_s"], 3.2, delta=0.01)
        self.assertAlmostEqual(result["snapped_duration_s"], 2.0, delta=0.02)
        self.assertFalse(result["final_snapped"])
        self.assertAlmostEqual(result["final_gap_mm"], 8.0, places=12)
        self.assertAlmostEqual(result["max_attenuation"], 1.0, places=12)
        self.assertEqual(result["hysteresis_band_mm"], 2.0)

    def test_same_band_gap_is_free_inbound_and_snapped_outbound(self) -> None:
        result = simulate_magsafe_gap_cycle()
        # The 2..4 mm band is crossed at 5 mm/s both ways: 0.4 s free
        # on approach, 0.4 s snapped on retreat.
        self.assertAlmostEqual(result["band_free_duration_s"], 0.4, delta=0.02)
        self.assertAlmostEqual(
            result["band_snapped_duration_s"], 0.4, delta=0.02)
        band_rows = [
            row for row in result["observations"]
            if row["in_hysteresis_band"] == 1
        ]
        self.assertTrue(any(row["snapped"] == 0 for row in band_rows))
        self.assertTrue(any(row["snapped"] == 1 for row in band_rows))

    def test_attenuation_work_cancels_over_the_cycle(self) -> None:
        # A(g) is single-valued, so approach and retreat work of the
        # model force cancel; hysteresis is in the thresholds only.
        result = simulate_magsafe_gap_cycle()
        self.assertGreater(result["approach_work_j"], 0.0)
        self.assertLess(result["retreat_work_j"], 0.0)
        self.assertAlmostEqual(result["net_work_j"], 0.0, delta=1e-6)
        # Closed form: integral_0^8 10*(2/(2+g))^3 dg / 1000 J
        # = 10 * [1 - (2/10)^2] / 1000 * ... evaluated directly:
        expected = 10.0 * (1.0 - (2.0 / 10.0) ** 2) / 2.0 / 1000.0 * 2.0
        self.assertAlmostEqual(
            result["approach_work_j"], expected, delta=1e-5)

    def test_shallow_cycle_never_captures(self) -> None:
        result = simulate_magsafe_gap_cycle(gap_min_mm=3.0)
        self.assertIsNone(result["capture_time_s"])
        self.assertIsNone(result["release_time_s"])
        self.assertEqual(result["snapped_duration_s"], 0.0)
        self.assertFalse(result["final_snapped"])

    def test_capture_without_release_when_retreat_stays_in_band(self) -> None:
        result = simulate_magsafe_gap_cycle(gap_start_mm=3.5)
        self.assertIsNotNone(result["capture_time_s"])
        self.assertIsNone(result["release_time_s"])
        self.assertTrue(result["final_snapped"])

    def test_capture_time_is_stable_when_steps_double(self) -> None:
        coarse = simulate_magsafe_gap_cycle(steps=1000)
        fine = simulate_magsafe_gap_cycle(steps=16000)
        self.assertAlmostEqual(
            coarse["capture_time_s"], fine["capture_time_s"], delta=0.01)
        self.assertAlmostEqual(
            coarse["release_time_s"], fine["release_time_s"], delta=0.01)

    def test_invalid_inputs_raise(self) -> None:
        for kwargs in (
            {"duration_s": 0.0},
            {"steps": 0},
            {"gap_min_mm": 9.0},
            {"approach_fraction": 0.9, "hold_fraction": 0.2},
            {"capture_gap_mm": 4.0, "release_gap_mm": 2.0},
            {"reference_gap_mm": 0.0},
            {"exponent": 0.0},
            {"peak_force_n": -1.0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_magsafe_gap_cycle(**kwargs)


if __name__ == "__main__":
    unittest.main()
