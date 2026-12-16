import math
import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class WienCantileverWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        wb = simulate_exam_system("wien_bridge_frequency_sweep", sample_count=5)
        self.assertEqual(len(wb["samples"]), 5)
        self.assertAlmostEqual(wb["observed_peak_gain"], 1.0 / 3.0, places=4)
        self.assertLess(wb["max_reciprocity_error"], 1e-12)

        dg = simulate_exam_system("davisson_germer_voltage_sweep", sample_count=5)
        self.assertEqual(len(dg["samples"]), 5)
        self.assertLess(dg["max_de_broglie_rel_error"], 1e-12)

        fhn = simulate_exam_system("fitzhugh_nagumo_sim", duration_s=50.0, steps=500, sample_count=10)
        self.assertEqual(len(fhn["samples"]), 10)
        self.assertIsNone(fhn["max_invariant_error"])
        self.assertTrue(all(math.isfinite(row["membrane_v"]) for row in fhn["samples"]))

        chem = simulate_exam_system("chemiosmotic_ph_gradient_sweep", sample_count=5)
        self.assertEqual(len(chem["samples"]), 5)
        self.assertLess(chem["max_additivity_error_mv"], 1e-12)

        gr = simulate_exam_system("gutenberg_richter_magnitude_sweep", sample_count=4)
        self.assertEqual(len(gr["samples"]), 4)
        self.assertLess(gr["max_gr_identity_error"], 1e-12)

        beam = simulate_exam_system("cantilever_beam_profile_sweep", sample_count=5)
        self.assertEqual(len(beam["samples"]), 5)
        self.assertLess(beam["max_curvature_moment_error"], 1e-12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("wien_bridge_frequency_sweep", {"omega_min_rad_s": 20000.0, "duration_s": 10000.0}),
            ("davisson_germer_voltage_sweep", {"v_min_v": 300.0, "duration_s": 200.0}),
            ("fitzhugh_nagumo_sim", {"epsilon": 0.0}),
            ("chemiosmotic_ph_gradient_sweep", {"temperature_k": 0.0}),
            ("gutenberg_richter_magnitude_sweep", {"m_min": 10.0, "duration_s": 8.0}),
            ("cantilever_beam_profile_sweep", {"flexural_rigidity_nm2": 0.0}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
