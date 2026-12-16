import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class CurzonReynoldsWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        ca = simulate_exam_system("curzon_ahlborn_temp_sweep", sample_count=5)
        self.assertEqual(len(ca["samples"]), 5)
        self.assertGreater(ca["min_carnot_margin"], 0.0)

        bet = simulate_exam_system("betatron_orbit_sim", sample_count=5)
        self.assertEqual(len(bet["samples"]), 5)
        self.assertLess(bet["max_invariant_error"], 1e-24)

        mrna = simulate_exam_system("mrna_transcription_sim", duration_s=20000.0, steps=400, sample_count=5)
        self.assertEqual(len(mrna["samples"]), 5)
        self.assertLess(abs(mrna["mrna_count"] - mrna["steady_mrna"]), 1e-6)
        self.assertLess(abs(mrna["protein_count"] - mrna["steady_protein"]) / mrna["steady_protein"], 1e-3)

        ren = simulate_exam_system("renal_glucose_titration_sweep", sample_count=5)
        self.assertEqual(len(ren["samples"]), 5)
        self.assertLess(ren["max_mass_balance_error"], 1e-12)

        bv = simulate_exam_system("brunt_vaisala_oscillation_sim", sample_count=5)
        self.assertEqual(len(bv["samples"]), 5)
        self.assertLess(bv["max_invariant_error"], 1e-6)

        rey = simulate_exam_system("reynolds_velocity_sweep", sample_count=5)
        self.assertEqual(len(rey["samples"]), 5)
        self.assertLess(rey["max_laminar_linearity_error"], 1e-12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("curzon_ahlborn_temp_sweep", {"t_hot_min_k": 250.0, "t_cold_k": 300.0}),
            ("betatron_orbit_sim", {"orbit_radius_m": 0.0}),
            ("mrna_transcription_sim", {"mrna_decay_per_s": 0.0}),
            ("renal_glucose_titration_sweep", {"pg_min_mg_ml": 10.0, "duration_s": 5.0}),
            ("brunt_vaisala_oscillation_sim", {"lapse_rate_dt_dz_k_m": -0.02}),
            ("reynolds_velocity_sweep", {"v_min_mps": 0.5, "duration_s": 0.1}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
