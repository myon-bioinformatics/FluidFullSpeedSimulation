import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class ZeemanKleiberWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        ze = simulate_exam_system("zeeman_magnetic_field_sweep", sample_count=5)
        self.assertEqual(len(ze["samples"]), 5)
        self.assertLess(ze["max_linearity_error"], 1e-30)

        qd = simulate_exam_system("quadratic_drag_fall_sim", sample_count=5)
        self.assertEqual(len(qd["samples"]), 5)
        self.assertLess(qd["max_invariant_error"], 1e-6)

        gk = simulate_exam_system("goldbeter_koshland_sim", duration_s=40.0, steps=400, sample_count=5)
        self.assertEqual(len(gk["samples"]), 5)
        self.assertLess(abs(gk["modified_fraction"] - gk["analytic_steady_state_w"]), 1e-4)

        alv = simulate_exam_system("alveolar_ventilation_sweep", sample_count=4)
        self.assertEqual(len(alv["samples"]), 4)
        self.assertLess(alv["max_ventilation_product_error"], 1e-12)

        rbsr = simulate_exam_system("rb_sr_isochron_sweep", sample_count=4)
        self.assertEqual(len(rbsr["samples"]), 4)
        self.assertLess(rbsr["max_age_recovery_error_yr"], 1e-3)

        kl = simulate_exam_system("kleiber_mass_scaling_sweep", sample_count=5)
        self.assertEqual(len(kl["samples"]), 5)
        self.assertLess(kl["max_heartbeat_rel_error"], 1e-12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("zeeman_magnetic_field_sweep", {"magnetic_quantum_ml": True}),
            ("quadratic_drag_fall_sim", {"mass_kg": 0.0}),
            ("goldbeter_koshland_sim", {"w0": 1.5}),
            ("alveolar_ventilation_sweep", {"va_min_l_min": 20.0, "duration_s": 10.0}),
            ("rb_sr_isochron_sweep", {"initial_sr87_sr86": 0.0}),
            ("kleiber_mass_scaling_sweep", {"m_min_kg": 20000.0, "duration_s": 10000.0}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
