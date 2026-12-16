import math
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

        expression = simulate_exam_system("central_dogma_expression_sim", duration_s=20000.0,
                                          steps=400, sample_count=5, translation_rate_per_s=0.2)
        self.assertAlmostEqual(expression["mrna_count"], 25.0, delta=1e-6)
        self.assertAlmostEqual(expression["protein_count"], 10000.0, delta=10.0)
        for row in expression["samples"]:
            self.assertAlmostEqual(row["mrna_count"] + row["decayed_mrna"], 0.05 * row["time_s"])
        self.assertLess(expression["max_invariant_error"], 1e-8)

        ren = simulate_exam_system("renal_glucose_titration_sweep", sample_count=5)
        self.assertEqual(len(ren["samples"]), 5)
        self.assertLess(ren["max_mass_balance_error"], 1e-12)

        bv = simulate_exam_system("brunt_vaisala_oscillation_sim", sample_count=5)
        self.assertEqual(len(bv["samples"]), 5)
        self.assertLess(bv["max_invariant_error"], 1e-6)

        rey = simulate_exam_system("reynolds_velocity_sweep", sample_count=5)
        self.assertEqual(len(rey["samples"]), 5)
        self.assertLess(rey["max_laminar_linearity_error"], 1e-12)

    def test_near_equilibrium_sweep_and_pipe_transition(self):
        low = math.nextafter(300.0, math.inf)
        high = math.nextafter(low, math.inf)
        heat = simulate_exam_system("curzon_ahlborn_temp_sweep", duration_s=high,
                                    t_hot_min_k=low, steps=1, sample_count=2)
        first, last = heat["samples"]
        self.assertGreater(heat["min_carnot_margin"], 0.0)
        self.assertGreater(first["max_power_w"], 0.0)
        self.assertAlmostEqual(last["max_power_w"] / first["max_power_w"], 4.0)
        pipe = simulate_exam_system("reynolds_velocity_sweep", duration_s=0.25,
                                    v_min_mps=0.05, steps=1, sample_count=2)
        slow, fast = pipe["samples"]
        self.assertLess(slow["reynolds_number"], 2300.0)
        self.assertAlmostEqual(fast["reynolds_number"], 5000.0)
        self.assertAlmostEqual(fast["pressure_gradient_pa_m"],
                               0.3164 * 5000.0 ** -0.25 * 1000 * 0.25 ** 2 / 0.04)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("curzon_ahlborn_temp_sweep", {"t_hot_min_k": 250.0, "t_cold_k": 300.0}),
            ("betatron_orbit_sim", {"orbit_radius_m": 0.0}),
            ("central_dogma_expression_sim", {"mrna_decay_per_s": 0.0}),
            ("renal_glucose_titration_sweep", {"pg_min_mg_ml": 10.0, "duration_s": 5.0}),
            ("brunt_vaisala_oscillation_sim", {"lapse_rate_dt_dz_k_m": -0.02}),
            ("reynolds_velocity_sweep", {"v_min_mps": 0.5, "duration_s": 0.1}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
