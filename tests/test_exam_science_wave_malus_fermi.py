import unittest

from fluidlib.generalized_exam_suite import simulate_exam_system


class MalusFermiWaveSimTests(unittest.TestCase):
    def test_wave_sims_accuracy_and_samples(self):
        malus = simulate_exam_system("malus_polarizer_cascade_sweep", steps=40, sample_count=5)
        self.assertEqual(len(malus["samples"]), 5)
        self.assertGreater(malus["final_transmittance"], 0.9)

        diel = simulate_exam_system("dielectric_insertion_sweep", sample_count=5)
        self.assertEqual(len(diel["samples"]), 5)
        self.assertLess(diel["max_work_energy_error"], 1e-18)

        sc = simulate_exam_system("scatchard_titration_sweep", sample_count=4)
        self.assertEqual(len(sc["samples"]), 4)
        self.assertLess(sc["max_scatchard_residual"], 1e-12)

        hh = simulate_exam_system("bicarbonate_pco2_sweep", sample_count=5)
        self.assertEqual(len(hh["samples"]), 5)
        self.assertLess(hh["max_ph_consistency_error"], 1e-12)

        tw = simulate_exam_system("thermal_wind_altitude_sweep", sample_count=4)
        self.assertEqual(len(tw["samples"]), 4)
        self.assertLess(tw["max_invariant_error"], 1e-12)

        fd = simulate_exam_system("fermi_dirac_energy_sweep", sample_count=5)
        self.assertEqual(len(fd["samples"]), 5)
        self.assertLess(fd["max_particle_hole_symmetry_error"], 1e-12)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("malus_polarizer_cascade_sweep", {"steps": 0}),
            ("dielectric_insertion_sweep", {"dielectric_kappa": 0.5}),
            ("scatchard_titration_sweep", {"sites_n": 0}),
            ("bicarbonate_pco2_sweep", {"pco2_min_mmhg": 100.0, "duration_s": 80.0}),
            ("thermal_wind_altitude_sweep", {"latitude_deg": 0.0}),
            ("fermi_dirac_energy_sweep", {"temperature_k": 0.0}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
