import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class DopplerEinsteinWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        dop = simulate_exam_system("relativistic_doppler_sweep", sample_count=5)
        self.assertEqual(len(dop["samples"]), 5)
        self.assertLess(dop["max_reciprocity_error"], 1e-18)

        tit = simulate_exam_system("acid_base_titration_sweep", sample_count=5)
        self.assertEqual(len(tit["samples"]), 5)
        self.assertLess(tit["max_charge_balance_error"], 1e-12)
        self.assertGreater(tit["final_ph"], 11.0)

        ld = simulate_exam_system("luria_delbruck_sweep", sample_count=4)
        self.assertEqual(len(ld["samples"]), 4)
        self.assertLess(ld["max_rate_recovery_error"], 1e-18)

        hill = simulate_exam_system("hill_muscle_force_velocity_sweep", steps=1000, sample_count=5)
        self.assertEqual(len(hill["samples"]), 5)
        self.assertLess(hill["max_hyperbolic_error"], 1e-12)
        self.assertAlmostEqual(hill["peak_power_w"], hill["analytic_max_power_w"], places=4)

        eyr = simulate_exam_system("eyring_temperature_sweep", sample_count=4)
        self.assertEqual(len(eyr["samples"]), 4)
        self.assertLess(eyr["max_eyring_linearity_error"], 1e-12)

        ein = simulate_exam_system("einstein_heat_capacity_sweep", sample_count=4)
        self.assertEqual(len(ein["samples"]), 4)
        self.assertEqual(ein["max_dulong_petit_overshoot"], 0.0)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("relativistic_doppler_sweep", {"duration_s": 1.0}),
            ("acid_base_titration_sweep", {"acid_conc_m": 0.0}),
            ("luria_delbruck_sweep", {"n_min": 2.0e8, "duration_s": 1.0e8}),
            ("hill_muscle_force_velocity_sweep", {"hill_a_n": 0.0}),
            ("eyring_temperature_sweep", {"t_min_k": 400.0, "duration_s": 380.0}),
            ("einstein_heat_capacity_sweep", {"t_min_k": 1500.0, "duration_s": 1200.0}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
