"""Registration and original assertions for the six-system FFSS #153 wave."""
import unittest

from fluidlib.generalized_exam_suite import EXAM_SIM_CATALOG, simulate_exam_system
from fluidlib.generalized_exam_wave_induced_loop_jeans import EXAM_SIMS


class InducedLoopJeansWaveTests(unittest.TestCase):
    def test_wave_registration(self):
        self.assertEqual(len(EXAM_SIMS), 6)
        self.assertGreaterEqual(len(EXAM_SIM_CATALOG), 111)
        for key, model in EXAM_SIMS.items():
            with self.subTest(key=key):
                self.assertIs(EXAM_SIM_CATALOG[key], model)

    def test_wave_models(self):
        loop = simulate_exam_system("induced_loop_entry_sim", sample_count=4)
        self.assertLess(float(loop["max_invariant_error"]), 1e-10)
        self.assertGreater(float(loop["joule_heat_j"]), 0.0)
        gwp = simulate_exam_system("gaussian_wavepacket_sweep", sample_count=4)
        self.assertGreater(float(gwp["final_position_width_m"]), 1.0e-9)
        diff = simulate_exam_system("brownian_msd_diffusion_sim", sample_count=4)
        self.assertLess(float(diff["max_invariant_error"]), 1e-18)
        self.assertGreater(float(diff["msd_m2"]), 0.0)
        ic50 = simulate_exam_system("competitive_ic50_titration_sweep", sample_count=4)
        self.assertAlmostEqual(float(ic50["ic50_nm"]), 30.0, places=9)
        self.assertLess(float(ic50["final_relative_activity"]), 0.3)
        guy = simulate_exam_system("guyton_venous_return_sweep", sample_count=4)
        self.assertLess(float(guy["min_curve_gap_l_min"]), 0.2)
        jeans = simulate_exam_system("jeans_escape_temp_sweep", sample_count=4)
        self.assertGreater(float(jeans["final_rms_speed_mps"]), 4000.0)

        with self.assertRaises(ValueError):
            simulate_exam_system("induced_loop_entry_sim", resistance_ohm=0.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("jeans_escape_temp_sweep", duration_s=100.0)



if __name__ == "__main__":
    unittest.main()
