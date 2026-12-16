import math
import unittest
from decimal import Decimal, localcontext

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

    def test_shockley_reverse_bias_all_samples_against_decimal(self):
        result = simulate_exam_system(
            "shockley_diode_voltage_sweep", v_min_v=-2.0, duration_s=0.5,
            steps=10, sample_count=11,
        )
        self.assertEqual(len(result["samples"]), 11)
        with localcontext() as ctx:
            ctx.prec = 60
            vt = Decimal("1.380649e-23") * Decimal(300) / Decimal("1.602176634e-19")
            for index, row in enumerate(result["samples"]):
                with self.subTest(index=index):
                    v = row["bias_voltage_v"]
                    self.assertAlmostEqual(v, -2.0 + 0.25 * index)
                    e = (Decimal(str(v)) / vt).exp()
                    expected = float(Decimal("1e-12") * e / vt)
                    self.assertGreater(row["dynamic_conductance_s"], 0.0)
                    self.assertTrue(math.isclose(row["dynamic_conductance_s"], expected, rel_tol=1e-12))
                    expected_current = float(Decimal("1e-12") * (e - 1))
                    self.assertTrue(math.isclose(row["diode_current_a"], expected_current, rel_tol=1e-12))
        self.assertLess(result["max_conductance_rel_error"], 1e-12)

    def test_shockley_unrepresentable_conductance_rejected(self):
        with self.assertRaisesRegex(ValueError, "representable range"):
            simulate_exam_system("shockley_diode_voltage_sweep", v_min_v=-100.0)
        with self.assertRaisesRegex(ValueError, "thermal voltage"):
            simulate_exam_system("shockley_diode_voltage_sweep", temperature_k=1e-320)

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
