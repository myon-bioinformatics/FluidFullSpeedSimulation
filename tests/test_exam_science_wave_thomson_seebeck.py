import math
import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class ThomsonSeebeckWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        th = simulate_exam_system("thomson_em_trajectory_sim", duration_s=2.0e-8, steps=200, sample_count=5)
        self.assertEqual(len(th["samples"]), 5)
        self.assertLess(th["max_invariant_error"] / (2.0e7 ** 2), 1e-6)
        speed = 2.0e7
        omega = 1.602176634e-19 * 1.0e-3 / 9.1093837015e-31
        radius = speed / omega
        for i, row in enumerate(th["samples"]):
            time_s = i * 5.0e-9
            angle = omega * time_s
            self.assertAlmostEqual(row["time_s"], time_s, delta=1e-20)
            self.assertAlmostEqual(row["x_m"], radius * math.sin(angle), delta=radius * 1e-7)
            self.assertAlmostEqual(row["y_m"], radius * (math.cos(angle) - 1), delta=radius * 1e-7)
            self.assertAlmostEqual(row["vx_mps"], speed * math.cos(angle), delta=speed * 1e-7)
            self.assertAlmostEqual(row["vy_mps"], -speed * math.sin(angle), delta=speed * 1e-7)

        ra = simulate_exam_system("raoult_composition_sweep", sample_count=5)
        self.assertEqual(len(ra["samples"]), 5)
        self.assertLess(ra["max_volatility_identity_error"], 1e-10)
        for x in (math.nextafter(1.0, 0.0), 1.0):
            edge = simulate_exam_system("raoult_composition_sweep", duration_s=x, steps=1, sample_count=2)
            self.assertEqual(len(edge["samples"]), 2)
            self.assertEqual(edge["samples"][-1]["liquid_x_a"], x)
            self.assertEqual(edge["samples"][-1]["vapor_y_a"], 1.0)
            self.assertAlmostEqual(edge["samples"][-1]["total_pressure_kpa"], 80.0)
            self.assertLess(edge["max_volatility_identity_error"], 1e-15)

        ch = simulate_exam_system("chevron_denaturant_sweep", sample_count=5)
        self.assertEqual(len(ch["samples"]), 5)
        self.assertLess(ch["max_linear_free_energy_error"], 1e-9)

        hh = simulate_exam_system("hodgkin_potassium_gate_sim", sample_count=5)
        self.assertEqual(len(hh["samples"]), 5)
        self.assertLess(abs(hh["gate_n"] - hh["analytic_n_steady"]), 1e-3)
        self.assertAlmostEqual(hh["samples"][-1]["time_s"], 0.020, places=12)

        gw = simulate_exam_system("gravity_wave_wavelength_sweep", sample_count=4)
        self.assertEqual(len(gw["samples"]), 4)
        self.assertLess(gw["max_group_phase_ratio_error"], 1e-12)

        sb = simulate_exam_system("seebeck_load_sweep", sample_count=5)
        self.assertEqual(len(sb["samples"]), 5)
        self.assertAlmostEqual(sb["observed_max_power_w"], sb["analytic_max_power_w"], places=9)

    def test_hodgkin_gate_seconds_match_rate_units_at_every_sample(self):
        result = simulate_exam_system(
            "hodgkin_potassium_gate_sim", duration_s=0.010, steps=200,
            sample_count=5, alpha_n_per_ms=0.3, beta_n_per_ms=0.1, n0=0.05,
        )
        self.assertEqual(len(result["samples"]), 5)
        for index, row in enumerate(result["samples"]):
            time_s = index * 0.0025
            expected_n = 0.75 - 0.70 * math.exp(-400.0 * time_s)
            with self.subTest(time_s=time_s):
                self.assertAlmostEqual(row["time_s"], time_s, places=12)
                self.assertAlmostEqual(row["gate_n"], expected_n, places=8)
                self.assertGreaterEqual(row["gate_n"], 0.0)
                self.assertLessEqual(row["gate_n"], 1.0)
        self.assertEqual(result["gate_n"], result["samples"][-1]["gate_n"])
        self.assertAlmostEqual(result["open_probability"], result["gate_n"] ** 4, places=12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("thomson_em_trajectory_sim", {"b_field_t": 0.0}),
            ("raoult_composition_sweep", {"duration_s": 1.2}),
            ("chevron_denaturant_sweep", {"temperature_k": 0.0}),
            ("hodgkin_potassium_gate_sim", {"n0": 1.5}),
            ("gravity_wave_wavelength_sweep", {"lam_min_m": 300.0, "duration_s": 200.0}),
            ("seebeck_load_sweep", {"internal_resistance_ohm": 0.0}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
