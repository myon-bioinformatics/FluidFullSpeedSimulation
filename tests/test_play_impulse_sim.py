"""Unit tests for fluidlib.play_impulse_sim (github.io #1175)."""

import unittest

from fluidlib.play_impulse_sim import simulate_play_impulse


class PlayImpulseSimTests(unittest.TestCase):
    def test_weak_contact_is_not_registered_and_does_not_move(self):
        result = simulate_play_impulse(impulse_n_s=0.5)
        self.assertFalse(result["registered"])
        self.assertEqual(result["applied_impulse_n_s"], 0.0)
        self.assertEqual(result["peak_angle_deg"], 0.0)
        self.assertEqual(result["score"], 0.0)

    def test_peak_and_score_are_monotone_in_impulse(self):
        peaks = []
        scores = []
        for impulse in (2.0, 6.0, 12.0):
            result = simulate_play_impulse(impulse_n_s=impulse)
            self.assertTrue(result["registered"])
            peaks.append(result["peak_angle_deg"])
            scores.append(result["score"])
        self.assertEqual(peaks, sorted(peaks))
        self.assertEqual(scores, sorted(scores))
        self.assertGreater(peaks[0], 0.0)

    def test_impulse_is_capped_before_the_pendulum(self):
        at_cap = simulate_play_impulse(impulse_n_s=20.0)
        over_cap = simulate_play_impulse(impulse_n_s=80.0)
        self.assertFalse(at_cap["capped"])
        self.assertTrue(over_cap["capped"])
        self.assertEqual(over_cap["applied_impulse_n_s"], 20.0)
        self.assertAlmostEqual(
            over_cap["peak_angle_deg"], at_cap["peak_angle_deg"], places=12)
        self.assertEqual(over_cap["score"], 100.0)

    def test_reduced_motion_and_damping_shrink_the_swing(self):
        normal = simulate_play_impulse(impulse_n_s=12.0)
        reduced = simulate_play_impulse(
            impulse_n_s=12.0, reduced_motion=True)
        self.assertLess(reduced["peak_angle_deg"], normal["peak_angle_deg"])
        # Damped swing: the last second stays well below the first peak.
        late = [abs(row["angle_deg"]) for row in normal["samples"]
                if row["time_s"] >= 3.0]
        self.assertLess(max(late), normal["peak_angle_deg"])
        undamped = simulate_play_impulse(
            impulse_n_s=12.0, damping_ratio=0.0)
        self.assertGreater(
            undamped["peak_angle_deg"], normal["peak_angle_deg"])

    def test_samples_are_time_ordered(self):
        result = simulate_play_impulse()
        times = [row["time_s"] for row in result["samples"]]
        self.assertEqual(times, sorted(times))
        self.assertEqual(times[0], 0.0)
        self.assertAlmostEqual(times[-1], 4.0, places=9)

    def test_invalid_inputs_raise(self):
        for kwargs in (
            {"impulse_n_s": -1.0},
            {"mass_kg": 0.0},
            {"min_impulse_n_s": 30.0},  # above the default cap
            {"reduced_motion_factor": 1.5},
            {"duration_s": 0.0},
            {"steps": 0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_play_impulse(**kwargs)


if __name__ == "__main__":
    unittest.main()
