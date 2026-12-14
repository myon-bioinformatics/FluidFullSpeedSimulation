"""Tests for generalized exam-science wave modules (auto-discovered catalog).

Each wave adds its own module + tests like these instead of appending to
``generalized_exam_suite.py`` / ``test_exam_science_sims.py``, so parallel
waves touch disjoint files and do not conflict. The shared catalog test
still smoke-runs every catalog entry, including wave systems.
"""

import unittest

from fluidlib import generalized_exam_wave_crossed_eb as wave_crossed_eb
from fluidlib import generalized_exam_wave_gauss as wave_gauss
from fluidlib import generalized_exam_wave_helmholtz as wave_helmholtz
from fluidlib import generalized_exam_wave_viscoelastic as wave_viscoelastic
from fluidlib.generalized_exam_suite import (
    BASE_EXAM_SIM_CATALOG,
    EXAM_SIM_CATALOG,
    _discover_exam_waves,
    simulate_exam_system,
)

WAVES = (wave_helmholtz, wave_viscoelastic, wave_gauss, wave_crossed_eb)


class WaveDiscoveryTests(unittest.TestCase):
    def test_waves_are_discovered_without_shadowing(self) -> None:
        seen = set(BASE_EXAM_SIM_CATALOG)
        for wave in WAVES:
            self.assertEqual(len(wave.EXAM_SIMS), 6)
            self.assertTrue(set(wave.EXAM_SIMS).isdisjoint(seen))
            self.assertTrue(set(wave.EXAM_SIMS) <= set(EXAM_SIM_CATALOG))
            seen |= set(wave.EXAM_SIMS)
        self.assertGreaterEqual(len(EXAM_SIM_CATALOG), 105)

    def test_duplicate_system_id_fails_loudly(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate exam system_id"):
            _discover_exam_waves({"helmholtz_axial_field_profile": lambda **_: {}})


class WaveSystemTests(unittest.TestCase):
    def test_helmholtz_wave_systems(self) -> None:
        helm = simulate_exam_system("helmholtz_axial_field_profile", sample_count=4)
        self.assertGreater(float(helm["center_field_t"]), 1.0e-3)
        self.assertLess(float(helm["max_relative_deviation"]), 0.5)
        cori = simulate_exam_system("coriolis_deflection_sim", sample_count=4)
        self.assertLess(float(cori["max_invariant_error"]), 1e-10)
        self.assertGreater(float(cori["east_x_m"]), 0.0)
        auto = simulate_exam_system("autocatalytic_reaction_sim", sample_count=4)
        self.assertLess(float(auto["max_invariant_error"]), 1e-12)
        self.assertGreater(float(auto["conc_b_m"]), 0.5)
        luria = simulate_exam_system("luria_delbruck_growth_sim", sample_count=4)
        self.assertLess(float(luria["max_invariant_error"]) / 1000.0, 1e-6)
        self.assertGreater(float(luria["mutant_cells"]), 0.0)
        wind = simulate_exam_system("windkessel_cardiac_cycle_sim", sample_count=4)
        self.assertLess(float(wind["max_invariant_error"]), 1e-8)
        self.assertGreater(float(wind["pressure_mmhg"]), 50.0)
        wave = simulate_exam_system("water_wave_packet_sweep", sample_count=4)
        self.assertGreater(float(wave["final_group_velocity_mps"]), float(wave["final_phase_velocity_mps"]))

    def test_viscoelastic_wave_systems(self) -> None:
        visc = simulate_exam_system("viscoelastic_maxwell_sim", sample_count=4)
        self.assertLess(float(visc["max_invariant_error"]), 1e-9)
        self.assertGreater(float(visc["dissipated_energy_j_m3"]), 0.0)
        diel = simulate_exam_system("dielectric_capacitor_sweep", sample_count=4)
        self.assertLess(float(diel["max_conservation_error"]), 1e-12)
        self.assertGreater(float(diel["pull_force_n"]), 0.0)
        beer = simulate_exam_system("beer_lambert_depth_profile", sample_count=4)
        self.assertLess(float(beer["max_invariant_error"]), 1e-10)
        self.assertGreater(float(beer["absorbed_flux_w_m2"]), 90.0)
        berg = simulate_exam_system("bergman_glucose_insulin_sim", sample_count=4)
        self.assertLess(float(berg["max_invariant_error"]), 1e-8)
        self.assertLess(float(berg["glucose_mg_dl"]), 220.0)
        seir = simulate_exam_system("seir_epidemic_sim", sample_count=4)
        self.assertLess(float(seir["max_invariant_error"]), 1e-9)
        self.assertGreater(float(seir["recovered"]), 1.0)
        edd = simulate_exam_system("eddington_radiation_sweep", sample_count=4)
        self.assertGreater(float(edd["final_net_outward_accel_mps2"]), 0.0)

    def test_gauss_wave_systems(self) -> None:
        gauss = simulate_exam_system("gauss_sphere_radial_profile", sample_count=4)
        self.assertLess(float(gauss["max_relative_profile_error"]), 1e-6)
        self.assertGreater(float(gauss["potential_v"]), 0.0)
        beats = simulate_exam_system("coupled_pendulum_verlet", sample_count=4)
        self.assertLess(float(beats["max_energy_error"]), 1e-4)
        marc = simulate_exam_system("marcus_driving_force_sweep", sample_count=4)
        self.assertGreater(float(marc["peak_rate_constant_per_s"]), float(marc["final_rate_constant_per_s"]))
        fold = simulate_exam_system("protein_folding_chevron_sweep", sample_count=4)
        self.assertLess(float(fold["final_folded_fraction"]), 0.1)
        self.assertGreater(float(fold["min_observed_rate_per_s"]), 0.0)
        renal = simulate_exam_system("renal_clearance_washout_sim", sample_count=4)
        self.assertLess(float(renal["max_invariant_error"]), 1e-9)
        self.assertLess(float(renal["plasma_conc_mg_ml"]), 0.1)
        mantle = simulate_exam_system("mantle_rayleigh_sweep", sample_count=4)
        self.assertGreater(float(mantle["final_nusselt_number"]), 10.0)

    def test_crossed_eb_wave_systems(self) -> None:
        eb = simulate_exam_system("crossed_eb_cycloid_sim", sample_count=4)
        self.assertLess(float(eb["max_invariant_error"]) / 1e-16, 1e-3)
        self.assertGreater(float(eb["x_m"]), 0.0)
        rdop = simulate_exam_system("relativistic_doppler_angle_sweep", sample_count=4)
        self.assertLess(float(rdop["final_observed_freq_hz"]), 5.0e14)
        self.assertGreater(float(rdop["final_redshift_z"]), 0.0)
        dh = simulate_exam_system("debye_huckel_ionic_sweep", sample_count=4)
        self.assertLess(float(dh["final_mean_activity_coeff"]), 1.0)
        chan = simulate_exam_system("ion_channel_voltage_sweep", sample_count=4)
        self.assertGreater(float(chan["final_open_probability"]), 0.99)
        self.assertAlmostEqual(float(chan["final_channel_current_pa"]), 0.0, delta=0.1)
        dav = simulate_exam_system("davenport_co2_titration_sweep", sample_count=4)
        self.assertLess(float(dav["final_ph"]), 7.4)
        self.assertGreater(float(dav["final_hco3_meq_l"]), 24.0)
        lith = simulate_exam_system("lithosphere_age_cooling_sweep", sample_count=4)
        self.assertGreater(float(lith["final_seafloor_depth_m"]), 5000.0)

    def test_wave_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_exam_system("coriolis_deflection_sim", latitude_deg=95.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("luria_delbruck_growth_sim", mutation_rate_per_div=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("dielectric_capacitor_sweep", dielectric_kappa=0.5)
        with self.assertRaises(ValueError):
            simulate_exam_system("seir_epidemic_sim", i0=1500.0, population=1000.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("gauss_sphere_radial_profile", sphere_radius_m=0.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("renal_clearance_washout_sim", distribution_volume_ml=0.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("relativistic_doppler_angle_sweep", beta=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("davenport_co2_titration_sweep", buffer_slope_meq_l_ph=5.0)


if __name__ == "__main__":
    unittest.main()
