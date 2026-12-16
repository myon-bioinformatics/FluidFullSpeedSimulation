import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class RayleighShockleyWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        ray = simulate_exam_system("rayleigh_wavelength_sweep", sample_count=5)
        self.assertEqual(len(ray["samples"]), 5)
        self.assertLess(ray["max_scaling_rel_error"], 1e-12)

        pend = simulate_exam_system("physical_pendulum_pivot_sweep", sample_count=5)
        self.assertEqual(len(pend["samples"]), 5)
        self.assertAlmostEqual(pend["observed_min_period_s"], pend["analytic_min_period_s"], places=4)

        lh = simulate_exam_system("langmuir_hinshelwood_pressure_sweep", sample_count=5)
        self.assertEqual(len(lh["samples"]), 5)
        self.assertLess(lh["max_site_conservation_error"], 1e-12)
        self.assertAlmostEqual(lh["observed_peak_rate"], lh["analytic_peak_rate"], places=9)

        st = simulate_exam_system("starling_capillary_length_sweep", sample_count=4)
        self.assertEqual(len(st["samples"]), 4)
        self.assertLess(st["max_quadrature_error"], 1e-12)

        dup = simulate_exam_system("dupuit_aquifer_profile_sweep", sample_count=4)
        self.assertEqual(len(dup["samples"]), 4)
        self.assertLess(dup["max_flux_error"], 1e-12)

        sh = simulate_exam_system("shockley_diode_voltage_sweep", sample_count=5)
        self.assertEqual(len(sh["samples"]), 5)
        self.assertLess(sh["max_conductance_rel_error"], 1e-12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("rayleigh_wavelength_sweep", {"lam_min_m": 9.0e-7, "duration_s": 7.0e-7}),
            ("physical_pendulum_pivot_sweep", {"d_min_m": 1.0, "duration_s": 0.8}),
            ("langmuir_hinshelwood_pressure_sweep", {"k_ads_a_per_pa": 0.0}),
            ("starling_capillary_length_sweep", {"duration_s": 1.2}),
            ("dupuit_aquifer_profile_sweep", {"head_left_m": 0.0}),
            ("shockley_diode_voltage_sweep", {"v_min_v": 1.0, "duration_s": 0.7}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
