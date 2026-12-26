"""Time-domain checks for the 15-panel electromagnetic-induction simulations."""

import math
import unittest

from fluidlib.em_induction_panels_sim import (
    INDUCTION_PANELS,
    induction_panel_catalog,
    simulate_ideal_transformer,
    simulate_loaded_ac_generator,
    simulate_mutual_induction_drive,
    simulate_rotating_rod,
    simulate_solenoid_energy_cycle,
)
from fluidlib.faraday_induction_sim import simulate_faraday_induction


NAN = float("nan")
INF = float("inf")


class RotatingRodTests(unittest.TestCase):
    def test_constant_omega_matches_half_b_omega_l_squared(self) -> None:
        res = simulate_rotating_rod(b_tesla=0.5, length_m=0.2, omega_rad_s=20.0, resistance_ohm=2.0)
        self.assertAlmostEqual(res["closed_form_emf_v"], 0.5 * 0.5 * 20.0 * 0.04, places=15)
        for row in res["path"]:
            self.assertAlmostEqual(row["emf_v"], 0.2, places=12)
            self.assertAlmostEqual(row["current_a"], 0.1, places=12)
            self.assertLess(row["lenz_torque_nm"], 0.0)  # opposes positive rotation
        self.assertLess(res["max_swept_flux_emf_error_v"], 1e-12)
        self.assertLess(res["max_lenz_power_balance_w"], 1e-15)

    def test_linear_ramp_and_swept_flux(self) -> None:
        res = simulate_rotating_rod(duration_s=2.0, steps=400, omega_rad_s=5.0, alpha_rad_s2=3.0)
        last = res["path"][-1]
        self.assertAlmostEqual(last["omega_rad_s"], 11.0, places=12)
        self.assertAlmostEqual(last["theta_rad"], 5.0 * 2.0 + 0.5 * 3.0 * 4.0, places=12)
        self.assertAlmostEqual(last["emf_v"], 0.5 * 0.5 * 11.0 * 0.04, places=12)
        self.assertLess(res["max_swept_flux_emf_error_v"], 1e-12)

    def test_zero_and_reversed_rotation(self) -> None:
        still = simulate_rotating_rod(omega_rad_s=0.0)
        self.assertEqual(still["final_emf_v"], 0.0)
        self.assertEqual(still["final_current_a"], 0.0)
        rev = simulate_rotating_rod(omega_rad_s=-20.0)
        self.assertAlmostEqual(rev["final_emf_v"], -0.2, places=12)
        self.assertGreater(rev["path"][-1]["lenz_torque_nm"], 0.0)

    def test_zero_duration_and_samples(self) -> None:
        res = simulate_rotating_rod(0.0, 4, sample_count=3)
        self.assertEqual(len(res["path"]), 5)
        self.assertEqual(len(res["samples"]), 3)
        self.assertEqual(simulate_rotating_rod(duration_s=0.0), simulate_rotating_rod(duration_s=0.0))

    def test_reproducible(self) -> None:
        self.assertEqual(simulate_rotating_rod(sample_count=5), simulate_rotating_rod(sample_count=5))

    def test_rejects_invalid_inputs(self) -> None:
        bad = [
            {"length_m": 0.0}, {"length_m": -0.1}, {"resistance_ohm": 0.0},
            {"resistance_ohm": -1.0}, {"b_tesla": NAN}, {"omega_rad_s": INF},
            {"alpha_rad_s2": NAN}, {"omega_rad_s": True}, {"steps": 0}, {"steps": -3},
            {"steps": 2.5}, {"duration_s": -1.0}, {"sample_count": -1},
        ]
        for kwargs in bad:
            steps = kwargs.pop("steps", 10)
            duration = kwargs.pop("duration_s", 0.1)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_rotating_rod(duration, steps, **kwargs)


class LoadedAcGeneratorTests(unittest.TestCase):
    def test_flux_and_emf_waveforms(self) -> None:
        res = simulate_loaded_ac_generator(steps=2000)
        n, b, a, w = res["n_turns"], res["b_tesla"], res["area_m2"], res["omega_rad_s"]
        for row in res["path"][::50]:
            t = row["time_s"]
            self.assertAlmostEqual(row["flux_wb"], b * a * math.cos(w * t), places=14)
            self.assertAlmostEqual(row["emf_v"], n * b * a * w * math.sin(w * t), places=14)
        self.assertLess(res["max_fd_emf_error_v"], 5e-5)

    def test_resistive_load_current_in_phase(self) -> None:
        res = simulate_loaded_ac_generator(inductance_h=0.0, resistance_ohm=4.0)
        self.assertEqual(res["reactance_ohm"], 0.0)
        self.assertEqual(res["phase_lag_rad"], 0.0)
        self.assertEqual(res["max_resistive_ohm_law_error_a"], 0.0)
        for row in res["path"]:
            self.assertAlmostEqual(row["current_a"], row["emf_v"] / 4.0, places=15)

    def test_inductive_reactance_and_phase_lag(self) -> None:
        res = simulate_loaded_ac_generator(resistance_ohm=10.0, inductance_h=1.0)
        f = res["frequency_hz"]
        self.assertAlmostEqual(f, 1.0, places=12)
        self.assertAlmostEqual(res["reactance_ohm"], 2.0 * math.pi * f * 1.0, places=12)
        z = math.hypot(10.0, res["reactance_ohm"])
        self.assertAlmostEqual(res["impedance_ohm"], z, places=12)
        self.assertAlmostEqual(res["phase_lag_rad"], math.atan2(res["reactance_ohm"], 10.0), places=12)
        self.assertGreater(res["phase_lag_rad"], 0.0)
        self.assertAlmostEqual(res["steady_current_amplitude_a"], res["emf_peak_v"] / z, places=12)
        self.assertLess(res["max_current_error_a"], 1e-10)
        self.assertLess(res["max_energy_balance_error_j"], 1e-10)

    def test_pure_inductive_load_lags_quarter_period(self) -> None:
        res = simulate_loaded_ac_generator(resistance_ohm=0.0, inductance_h=0.5, i0_a=0.0)
        self.assertAlmostEqual(res["phase_lag_rad"], math.pi / 2.0, places=12)
        e0 = res["n_turns"] * res["b_tesla"] * res["area_m2"] * res["omega_rad_s"]
        xl = res["reactance_ohm"]
        for row in res["path"][::40]:
            expected = (e0 / xl) * (1.0 - math.cos(res["omega_rad_s"] * row["time_s"]))
            self.assertAlmostEqual(row["current_a"], expected, places=9)

    def test_negative_omega_reverses_lag_sign(self) -> None:
        res = simulate_loaded_ac_generator(omega_rad_s=-DEFAULT_W)
        self.assertLess(res["phase_lag_rad"], 0.0)
        self.assertAlmostEqual(res["reactance_ohm"], DEFAULT_W * 1.0, places=12)
        self.assertLess(res["max_current_error_a"], 1e-10)

    def test_zero_frequency_decays(self) -> None:
        res = simulate_loaded_ac_generator(omega_rad_s=0.0, i0_a=2.0, resistance_ohm=10.0, inductance_h=1.0)
        self.assertEqual(res["reactance_ohm"], 0.0)
        self.assertAlmostEqual(res["path"][-1]["current_a"], 2.0 * math.exp(-10.0), places=9)
        zero_r = simulate_loaded_ac_generator(omega_rad_s=0.0, inductance_h=0.0)
        self.assertTrue(all(row["current_a"] == 0.0 for row in zero_r["path"]))

    def test_zero_field_gives_no_emf(self) -> None:
        res = simulate_loaded_ac_generator(b_tesla=0.0)
        self.assertTrue(all(row["emf_v"] == 0.0 and row["current_a"] == 0.0 for row in res["path"]))

    def test_step_refinement_reduces_error(self) -> None:
        coarse = simulate_loaded_ac_generator(steps=200)["max_current_error_a"]
        fine = simulate_loaded_ac_generator(steps=1600)["max_current_error_a"]
        self.assertLess(fine, coarse / 100.0)

    def test_reproducible_and_samples(self) -> None:
        a = simulate_loaded_ac_generator(steps=500, sample_count=6)
        self.assertEqual(a, simulate_loaded_ac_generator(steps=500, sample_count=6))
        self.assertEqual(len(a["samples"]), 6)

    def test_rejects_invalid_inputs(self) -> None:
        bad = [
            {"n_turns": 0.0}, {"n_turns": -8.0}, {"area_m2": 0.0}, {"area_m2": -1.0},
            {"resistance_ohm": -1.0}, {"inductance_h": -0.1},
            {"resistance_ohm": 0.0, "inductance_h": 0.0},
            {"b_tesla": NAN}, {"omega_rad_s": INF}, {"i0_a": NAN}, {"inductance_h": INF},
            {"steps": 0}, {"steps": True}, {"duration_s": -0.5}, {"sample_count": -2},
        ]
        for kwargs in bad:
            steps = kwargs.pop("steps", 20)
            duration = kwargs.pop("duration_s", 0.1)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_loaded_ac_generator(duration, steps, **kwargs)


DEFAULT_W = 2.0 * math.pi


class SolenoidEnergyCycleTests(unittest.TestCase):
    def test_geometry_inductance_matches_faraday_acceptance(self) -> None:
        res = simulate_solenoid_energy_cycle()
        mu0 = simulate_faraday_induction(sample_count=0)["mu0"]
        self.assertAlmostEqual(res["inductance_h"], mu0 * 2000.0 ** 2 * 1e-4 / 0.10, places=15)
        small = simulate_solenoid_energy_cycle(n_turns=8.0, steps=20000, charge_duration_s=1e-4,
                                               discharge_duration_s=1e-4)
        self.assertAlmostEqual(small["inductance_h"], simulate_faraday_induction(sample_count=0)["inductance_h"], places=15)

    def test_charge_discharge_energy(self) -> None:
        res = simulate_solenoid_energy_cycle()
        l = res["inductance_h"]
        tau = res["time_constant_s"]
        self.assertAlmostEqual(res["switch_current_a"], 1.2 * (1.0 - math.exp(-0.005 / tau)), places=9)
        self.assertAlmostEqual(res["switch_energy_j"], 0.5 * l * res["switch_current_a"] ** 2, places=15)
        self.assertLess(res["final_energy_j"], 1e-6 * res["switch_energy_j"])
        self.assertLess(res["max_current_error_a"], 1e-9)
        self.assertLess(res["max_energy_error_vs_closed_form_j"], 1e-12)
        self.assertEqual(res["max_stored_energy_mismatch_j"], 0.0)
        self.assertLess(res["discharge_heat_vs_released_energy_j"], 1e-9)
        self.assertLess(res["charge_energy_balance_error_j"], 1e-9)
        phases = [row["phase"] for row in res["path"]]
        self.assertEqual(phases[0], "charge")
        self.assertEqual(phases[-1], "discharge")
        energies = [row["magnetic_energy_j"] for row in res["path"] if row["phase"] == "charge"]
        self.assertEqual(energies, sorted(energies))

    def test_lenz_self_emf_signs(self) -> None:
        res = simulate_solenoid_energy_cycle()
        self.assertTrue(res["charge_self_emf_opposes"])
        self.assertTrue(res["discharge_self_emf_sustains"])
        charge = [row for row in res["path"] if row["phase"] == "charge"]
        self.assertLess(charge[0]["self_emf_v"], 0.0)
        discharge = [row for row in res["path"] if row["phase"] == "discharge"]
        self.assertGreater(discharge[0]["self_emf_v"], 0.0)
        neg = simulate_solenoid_energy_cycle(emf_v=-12.0)
        self.assertTrue(neg["charge_self_emf_opposes"])
        self.assertTrue(neg["discharge_self_emf_sustains"])

    def test_zero_source_stays_empty(self) -> None:
        res = simulate_solenoid_energy_cycle(emf_v=0.0)
        self.assertTrue(all(row["current_a"] == 0.0 and row["magnetic_energy_j"] == 0.0 for row in res["path"]))

    def test_zero_duration_phases(self) -> None:
        res = simulate_solenoid_energy_cycle(charge_duration_s=0.0, discharge_duration_s=0.0)
        self.assertEqual(res["switch_current_a"], 0.0)

    def test_rejects_invalid_inputs(self) -> None:
        bad = [
            {"n_turns": 0.0}, {"n_turns": -1.0}, {"area_m2": 0.0}, {"length_m": 0.0},
            {"length_m": -0.1}, {"resistance_ohm": 0.0}, {"emf_v": NAN}, {"area_m2": INF},
            {"charge_duration_s": -0.1}, {"discharge_duration_s": NAN}, {"steps": 0},
            {"steps": -1}, {"sample_count": -1},
            {"n_turns": 10.0},  # L too small: RL relaxation-step bound rejects it
        ]
        for kwargs in bad:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_solenoid_energy_cycle(**kwargs)


class MutualInductionDriveTests(unittest.TestCase):
    def test_secondary_emf_is_minus_m_di1_dt(self) -> None:
        res = simulate_mutual_induction_drive()
        self.assertAlmostEqual(res["initial_secondary_emf_v"], -0.2 * 12.0 / 0.5, places=12)
        self.assertLess(res["initial_secondary_emf_v"], 0.0)  # opposes the rising primary current
        self.assertLess(res["max_primary_current_error_a"], 1e-10)
        self.assertLess(res["max_secondary_emf_error_v"], 1e-10)
        for row in res["path"]:
            self.assertAlmostEqual(row["secondary_emf_v"], -0.2 * row["primary_di_dt_a_s"], places=15)

    def test_zero_coupling_and_steady_primary(self) -> None:
        res = simulate_mutual_induction_drive(mutual_m_h=0.0)
        self.assertTrue(all(row["secondary_emf_v"] == 0.0 for row in res["path"]))
        steady = simulate_mutual_induction_drive(i1_0_a=1.2)
        self.assertTrue(all(abs(row["secondary_emf_v"]) < 1e-15 for row in steady["path"]))

    def test_switch_off_reverses_secondary_emf(self) -> None:
        res = simulate_mutual_induction_drive(emf_v=0.0, i1_0_a=1.0)
        self.assertGreater(res["initial_secondary_emf_v"], 0.0)
        self.assertLess(res["max_secondary_emf_error_v"], 1e-10)

    def test_rejects_invalid_inputs(self) -> None:
        bad = [
            {"primary_resistance_ohm": 0.0}, {"primary_inductance_h": 0.0},
            {"primary_inductance_h": -0.5}, {"mutual_m_h": -0.1}, {"mutual_m_h": 0.6},
            {"emf_v": INF}, {"i1_0_a": NAN}, {"steps": 0}, {"duration_s": -1.0},
        ]
        for kwargs in bad:
            steps = kwargs.pop("steps", 10)
            duration = kwargs.pop("duration_s", 0.01)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_mutual_induction_drive(duration, steps, **kwargs)


class IdealTransformerTests(unittest.TestCase):
    def test_step_up_ratios_and_power(self) -> None:
        res = simulate_ideal_transformer()
        self.assertEqual(res["turns_ratio"], 2.0)
        self.assertAlmostEqual(res["secondary_peak_v"], 20.0, places=12)
        self.assertAlmostEqual(res["reflected_resistance_ohm"], 5.0, places=12)
        self.assertEqual(res["max_voltage_ratio_error"], 0.0)
        self.assertEqual(res["max_current_ratio_error"], 0.0)
        self.assertEqual(res["max_power_balance_error_w"], 0.0)
        self.assertEqual(res["mean_primary_power_w"], res["mean_secondary_power_w"])
        peak_s = max(row["secondary_voltage_v"] for row in res["path"])
        self.assertAlmostEqual(peak_s, 20.0, places=3)
        for row in res["path"]:
            self.assertAlmostEqual(row["secondary_voltage_v"], 2.0 * row["primary_voltage_v"], places=12)
            self.assertAlmostEqual(row["primary_current_a"], 2.0 * row["secondary_current_a"], places=12)

    def test_step_down(self) -> None:
        res = simulate_ideal_transformer(primary_turns=400.0, secondary_turns=100.0)
        self.assertAlmostEqual(res["turns_ratio"], 0.25, places=15)
        self.assertAlmostEqual(res["secondary_peak_v"], 2.5, places=12)
        self.assertAlmostEqual(res["reflected_resistance_ohm"], 320.0, places=12)
        self.assertLess(res["max_reflected_load_error_ohm"], 1e-12)

    def test_average_power_matches_rms(self) -> None:
        res = simulate_ideal_transformer(cycles=4.0, steps_per_cycle=3600)
        v_rms = 20.0 / math.sqrt(2.0)
        # Endpoint-inclusive mean over whole cycles differs from the RMS value by O(1/steps).
        self.assertAlmostEqual(res["mean_secondary_power_w"], v_rms * v_rms / 20.0, delta=1e-3)

    def test_zero_frequency_or_zero_drive(self) -> None:
        for kwargs in ({"frequency_hz": 0.0}, {"primary_peak_v": 0.0}):
            res = simulate_ideal_transformer(**kwargs)
            self.assertTrue(all(row["secondary_voltage_v"] == 0.0 and row["primary_current_a"] == 0.0
                                for row in res["path"]))

    def test_rejects_invalid_inputs(self) -> None:
        bad = [
            {"primary_turns": 0.0}, {"secondary_turns": -1.0}, {"load_resistance_ohm": 0.0},
            {"load_resistance_ohm": -5.0}, {"frequency_hz": -50.0}, {"cycles": 0.0},
            {"primary_peak_v": NAN}, {"frequency_hz": INF}, {"steps_per_cycle": 3},
            {"steps_per_cycle": 0}, {"sample_count": -1},
        ]
        for kwargs in bad:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_ideal_transformer(**kwargs)


class PanelCatalogTests(unittest.TestCase):
    def test_catalog_covers_all_fifteen_panels(self) -> None:
        catalog = induction_panel_catalog()
        self.assertEqual([row["panel"] for row in catalog], list(range(1, 16)))
        self.assertEqual(len(INDUCTION_PANELS), 15)
        import importlib
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        for row in catalog:
            self.assertIn(row["status"], {"existing", "existing+extended", "new"})
            self.assertTrue(row["where"])
            for ref in row["where"]:
                file_part, symbol = ref.split(":")
                self.assertTrue((root / file_part).is_file(), ref)
                module = importlib.import_module(file_part[:-3].replace("/", "."))
                self.assertTrue(hasattr(module, symbol.split(" ")[0]), ref)

    def test_new_panels_are_the_missing_ones(self) -> None:
        new = {row["panel"] for row in induction_panel_catalog() if row["status"] == "new"}
        self.assertEqual(new, {5, 8, 10, 13, 15})


if __name__ == "__main__":
    unittest.main()
