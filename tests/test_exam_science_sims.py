"""Unit tests for University of Tokyo / Kyoto University science discrete simulations."""

import math, unittest
from pathlib import Path
from unittest.mock import patch

from fluidlib import load_cli_args
from fluidlib.adiabatic_piston_sim import simulate_adiabatic_piston
from fluidlib.allele_selection_sim import simulate_allele_selection
from fluidlib.atmospheric_profile_sim import simulate_atmospheric_profile
from fluidlib.autocatalytic_reaction_sim import simulate_autocatalytic_reaction
from fluidlib.bouncing_ball_sim import simulate_bouncing_ball
from fluidlib.bragg_diffraction_sim import simulate_bragg_pattern
from fluidlib.cart_pendulum_sim import simulate_cart_pendulum
from fluidlib.charged_particle_em_sim import simulate_charged_particle_em
from fluidlib.chemostat_sim import simulate_chemostat
from fluidlib.competitive_inhibition_sim import simulate_competitive_inhibition
from fluidlib.competitive_lotka_volterra_sim import simulate_competitive_lotka_volterra
from fluidlib.conductor_rail_sim import simulate_conductor_rail_capacitor
from fluidlib.consecutive_reaction_sim import simulate_consecutive_reaction
from fluidlib.coriolis_deflection_sim import simulate_coriolis_inertial
from fluidlib.coupled_modes_sim import simulate_coupled_modes
from fluidlib.damped_driven_oscillator_sim import simulate_damped_driven_oscillator
from fluidlib.dielectric_capacitor_sim import simulate_dielectric_slab_motion
from fluidlib.doppler_shift_sim import simulate_doppler_wavefronts
from fluidlib.double_pendulum_sim import simulate_double_pendulum
from fluidlib.double_slit_sim import simulate_double_slit_profile
from fluidlib.eddy_brake_sim import simulate_eddy_brake
from fluidlib.elastic_wall_collisions_sim import simulate_elastic_wall_collisions
from fluidlib.facilitated_transport_sim import simulate_facilitated_transport
from fluidlib.fermat_refraction_sim import simulate_fermat_ray_descent
from fluidlib.foucault_pendulum_sim import simulate_foucault_pendulum
from fluidlib.gene_expression_sim import simulate_gene_expression
from fluidlib.genetic_toggle_sim import simulate_genetic_toggle
from fluidlib.hall_effect_sim import simulate_hall_charge_buildup
from fluidlib.heat_diffusion_1d_sim import simulate_heat_diffusion_1d
from fluidlib.henry_partition_sim import simulate_henry_partition
from fluidlib.hill_kinetics_sim import simulate_hill_kinetics
from fluidlib.kepler_orbit_sim import simulate_kepler_orbit
from fluidlib.leaky_integrate_fire_sim import simulate_lif_neuron
from fluidlib.logistic_growth_sim import simulate_logistic_growth
from fluidlib.logistic_harvesting_sim import simulate_logistic_harvesting
from fluidlib.magnetic_mirror_sim import simulate_magnetic_mirror
from fluidlib.michaelis_menten_sim import simulate_michaelis_menten
from fluidlib.mutual_inductance_sim import simulate_mutual_inductance_lc
from fluidlib.nernst_cell_sim import simulate_nernst_cell_discharge
from fluidlib.osmotic_pressure_sim import simulate_osmotic_rise
from fluidlib.photoelectric_effect_sim import simulate_photoelectric_retarding_flight
from fluidlib.planetary_energy_balance_sim import simulate_planetary_energy_balance
from fluidlib.poiseuille_flow_sim import simulate_poiseuille_radial_profile
from fluidlib.predator_prey_sim import simulate_predator_prey
from fluidlib.radiative_cooling_sim import simulate_radiative_cooling
from fluidlib.reversible_reaction_sim import simulate_reversible_reaction
from fluidlib.rl_transient_sim import simulate_rl_transient
from fluidlib.rlc_circuit_sim import simulate_rlc_circuit
from fluidlib.rocket_ascent_sim import simulate_rocket_ascent
from fluidlib.rolling_incline_sim import simulate_rolling_incline
from fluidlib.maxwell_vacuum_wave_sim import simulate_maxwell_vacuum_wave
from fluidlib.residue_theorem_sim import simulate_residue_theorem
from fluidlib.rutherford_scattering_sim import simulate_rutherford_scattering
from fluidlib.second_order_reaction_sim import simulate_second_order_reaction
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int
from fluidlib.sir_epidemic_sim import simulate_sir_epidemic
from fluidlib.spin_precession_sim import simulate_spin_precession
from fluidlib.stokes_settling_sim import simulate_stokes_settling
from fluidlib.substrate_inhibition_sim import simulate_substrate_inhibition
from fluidlib.torsion_pendulum_sim import simulate_torsion_pendulum
from fluidlib.two_body_spring_sim import simulate_two_body_spring
from fluidlib.two_body_thermal_sim import simulate_two_body_thermal
from fluidlib.two_stage_rc_sim import simulate_two_stage_rc
from fluidlib.van_der_pol_sim import simulate_van_der_pol
from fluidlib.vibrating_string_sim import simulate_vibrating_string
from fluidlib.viscous_projectile_sim import simulate_viscous_projectile
from fluidlib.weak_acid_equilibrium_sim import simulate_weak_acid_relaxation
from fluidlib.acoustic_pipe_sim import simulate_acoustic_pipe_modes
from fluidlib.fitzhugh_nagumo_sim import simulate_fitzhugh_nagumo
from fluidlib.lorenz_convection_sim import simulate_lorenz_convection
from fluidlib.rabi_oscillation_sim import simulate_rabi_bloch_vector
from fluidlib.thermal_runaway_sim import simulate_thermal_runaway
from fluidlib.bateman_decay_sim import simulate_bateman_decay
from fluidlib.donnan_equilibrium_sim import simulate_donnan_relaxation
from fluidlib.shallow_water_sim import simulate_shallow_water_1d
from fluidlib.single_slit_sim import simulate_single_slit_profile
from fluidlib.van_der_waals_sim import simulate_van_der_waals_compression
from fluidlib.brusselator_sim import simulate_brusselator
from fluidlib.vicsek_flocking_sim import simulate_vicsek_flocking
from fluidlib.geostrophic_adjustment_sim import simulate_geostrophic_adjustment
from fluidlib.langmuir_adsorption_sim import simulate_langmuir_adsorption
from fluidlib.nonlinear_pendulum_sim import simulate_nonlinear_pendulum
from fluidlib.plasma_oscillation_sim import simulate_plasma_oscillation
from fluidlib.acid_base_titration_sim import simulate_acid_base_titration
from fluidlib.isostatic_rebound_sim import simulate_isostatic_rebound
from fluidlib.joule_radiative_sim import simulate_joule_radiative
from fluidlib.replicator_hawk_dove_sim import simulate_hawk_dove_replicator
from fluidlib.ultracentrifuge_sim import simulate_ultracentrifuge_trajectory
from fluidlib.cytokine_receptor_sim import simulate_cytokine_receptor_kinetics
from fluidlib.hemoglobin_bohr_sim import simulate_capillary_oxygen_unload
from fluidlib.immune_feedback_sim import simulate_immune_cytokine_feedback
from fluidlib.nephron_urea_sim import simulate_nephron_urea_recycling
from fluidlib.organ_system_network import perfusion_exchange_rates, simulate_organ_network
from fluidlib.pharmacokinetics_sim import simulate_two_compartment_pk
from fluidlib.generalized_exam_suite import (
    BASE_EXAM_SIM_CATALOG,
    EXAM_SIM_CATALOG,
    simulate_exam_system,
    verify_step_halving_convergence,
)


class TestExamScienceSims(unittest.TestCase):
    def test_si_gas_and_faraday_constants_use_nearest_binary64(self) -> None:
        from decimal import Decimal
        from fluidlib import (atmospheric_profile_sim, exam_science_common as table, nernst_cell_sim, osmotic_pressure_sim,
                              photoelectric_effect_sim, plasma_oscillation_sim, symbolic_syntax_sim,
                              thermal_runaway_sim, van_der_waals_sim)

        # Products of the exact SI defining constants, rounded to binary64 only once.
        avogadro = Decimal("6.02214076e23")
        gas = float(avogadro * Decimal("1.380649e-23"))
        faraday = float(avogadro * Decimal("1.602176634e-19"))
        for name, value in {
            "AVOGADRO_PER_MOL": float(avogadro), "K_BOLTZMANN": float(Decimal("1.380649e-23")),
            "E_CHARGE": float(Decimal("1.602176634e-19")),
            "H_PLANCK": float(Decimal("6.62607015e-34")), "C_LIGHT": 299792458.0,
            "R_GAS": gas, "FARADAY_C_PER_MOL": faraday,
        }.items():
            with self.subTest(constant=name):
                self.assertEqual(getattr(table, name).hex(), value.hex())
        for model in (atmospheric_profile_sim, nernst_cell_sim, osmotic_pressure_sim,
                      thermal_runaway_sim, van_der_waals_sim):
            with self.subTest(model=model.__name__):
                self.assertIs(model.R_GAS, table.R_GAS)
        self.assertIs(nernst_cell_sim.FARADAY_C_PER_MOL, table.FARADAY_C_PER_MOL)
        self.assertIs(photoelectric_effect_sim.E_CHARGE_C, table.E_CHARGE)
        self.assertIs(plasma_oscillation_sim.E_CHARGE, table.E_CHARGE)
        self.assertIs(symbolic_syntax_sim.SI_C_MPS, table.C_LIGHT)
        # Exercise the actual public still-model entries, including inline R/F consumers.
        nernst = simulate_nernst_cell_discharge(duration_s=0.0, steps=1)
        self.assertEqual(nernst["e_cell_v"], gas * 298.15 / (2 * faraday) * math.log(100.0))
        osmotic = simulate_osmotic_rise(duration_s=0.0, steps=1)
        self.assertEqual(osmotic["osmotic_pressure_pa"], 2.0 * 100.0 * gas * 298.15)
        electrolysis = simulate_exam_system("faraday_electrolysis_pulse", duration_s=1.0,
                                            steps=1, current_a=1.0, ripple_a=0.0)
        self.assertEqual(electrolysis["charge_c"], 1.0)
        self.assertEqual(electrolysis["deposited_mass_g"], (1.0 / (2 * faraday)) * 63.546)
        chemiosmotic = simulate_exam_system("chemiosmotic_ph_gradient_sweep", steps=1)
        self.assertEqual(chemiosmotic["nernst_slope_mv"], 1000.0 * math.log(10.0) * gas * 310.15 / faraday)

    def test_vendored_references_read_the_one_constant_table(self) -> None:
        import sys
        from fluidlib import exam_science_common
        from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports

        name = "ssislib.exam_science_common"
        with patch.dict(sys.modules):
            sys.modules.pop(name, None)
            bind_ssis_package_imports()
            self.assertIs(sys.modules[name], exam_science_common)
        existing = object()
        with patch.dict(sys.modules, {name: existing}):   # an SSIS checkout loaded first stays
            bind_ssis_package_imports()
            self.assertIs(sys.modules[name], existing)

    def test_shared_sample_indices_preserve_grid_and_bound_oversampling(self) -> None:
        for steps in range(65):
            for count in range(2 * steps + 3):
                if count == 0:
                    expected = set()
                elif count == 1:
                    expected = {steps}
                else:
                    expected = {round(i * steps / (count - 1)) for i in range(count)}
                with self.subTest(steps=steps, count=count):
                    self.assertEqual(sample_indices(steps, count), expected)

        def bounded_range(stop):
            self.assertLessEqual(stop, 5, "sampling must not iterate over the requested excess count")
            return range(stop)

        with patch("fluidlib.simulation_inputs.range", side_effect=bounded_range, create=True):
            self.assertEqual(sample_indices(4, 10**12), {0, 1, 2, 3, 4})

    def test_model_oversampling_uses_bounded_shared_grid(self) -> None:
        def bounded_range(*args):
            grid = range(*args)
            self.assertLessEqual(len(grid), 5, "model must not iterate over excess samples")
            return grid

        for module, simulate in (
            ("chemostat_sim", simulate_chemostat),
            ("rlc_circuit_sim", simulate_rlc_circuit),
        ):
            with self.subTest(module=module):
                params = {"duration_s": 0.04, "steps": 4}
                expected = simulate(**params, sample_count=5)
                with patch(f"fluidlib.{module}.range", side_effect=bounded_range, create=True), \
                     patch("fluidlib.simulation_inputs.range", side_effect=bounded_range, create=True):
                    self.assertEqual(simulate(**params, sample_count=10**12), expected)

    def test_shared_input_validation_preserves_contract(self) -> None:
        for bad in (True, "1", float("nan"), float("inf"), -float("inf")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_finite(bad, "value")
        for bad in (True, 1.0, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_positive_int(bad, "steps")
                with self.assertRaises(ValueError):
                    validate_nonnegative_int(bad, "sample_count")
        self.assertEqual(validate_finite(1, "value", positive=True), 1.0)
        self.assertEqual(validate_nonnegative_int(0, "sample_count"), 0)
        with self.assertRaises(ValueError):
            validate_finite(0, "value", positive=True)
        with self.assertRaises(ValueError):
            validate_finite(-1, "value", nonnegative=True)
        with self.assertRaises(ValueError):
            validate_positive_int(0, "steps")

    def test_shared_grid_in_real_simulations(self) -> None:
        for simulate, options in (
            (simulate_rolling_incline, {"duration_s": 0.4, "steps": 4}),
            (simulate_fermat_ray_descent, {"iterations": 4}),
            (simulate_two_stage_rc, {"duration_s": 0.0001, "steps": 4}),
        ):
            with self.subTest(simulator=simulate.__name__):
                baseline = simulate(sample_count=5, **options)
                self.assertEqual(len(baseline["samples"]), 5)
                self.assertEqual(simulate(sample_count=1000, **options), baseline)

        single_shell = simulate_poiseuille_radial_profile(num_shells=1, sample_count=1)
        self.assertEqual(len(single_shell["samples"]), 1)
        for count in (2, 5, 1000):
            with self.subTest(sample_count=count):
                self.assertEqual(
                    simulate_poiseuille_radial_profile(num_shells=1, sample_count=count),
                    single_shell,
                )

    def test_damped_driven_oscillator_named_parameters(self) -> None:
        result = simulate_damped_driven_oscillator(
            duration_s=math.pi / 8, steps=400, mass_kg=1.0,
            stiffness_newtons_per_meter=16.0, damping_newtons_times_seconds_per_meter=0.4,
            drive_force_n=2.0, drive_omega_rad_s=4.0, x0_m=0.0, v0_mps=5.0,
        )
        self.assertAlmostEqual(result["x_m"], 1.25, delta=1e-9)
        self.assertAlmostEqual(result["v_mps"], 0.0, delta=1e-8)
        for key in ("spring_k", "damping_c"):
            with self.subTest(key=key), self.assertRaises(TypeError):
                simulate_damped_driven_oscillator(**{key: 1.0})
        for key, value in (("stiffness_newtons_per_meter", 0.0),
                           ("damping_newtons_times_seconds_per_meter", -1.0)):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                simulate_damped_driven_oscillator(**{key: value})

    def test_ssis_fourier_reconstruction_of_simulated_oscillation(self) -> None:
        root = Path(__file__).resolve().parents[1]
        signal = load_cli_args().load_vendored(
            "fluidfullspeedsimulation_signal", root / "vendor/ssislib/signal.py",
        )
        frames, frequency_hz, phase = 1024, 4.0, math.pi / 6
        omega = 2 * math.pi * frequency_hz
        result = simulate_damped_driven_oscillator(
            duration_s=1.0, steps=frames, mass_kg=1.0, stiffness_newtons_per_meter=omega**2,
            damping_newtons_times_seconds_per_meter=0.0, drive_force_n=0.0,
            x0_m=math.cos(phase), v0_mps=-omega * math.sin(phase),
            sample_count=frames + 1,
        )
        observed = result["samples"]
        self.assertEqual(len(observed), frames + 1)
        self.assertEqual(
            [row["time_s"] for row in observed],
            [index / frames for index in range(frames + 1)],
        )
        self.assertAlmostEqual(observed[-1]["x_m"], observed[0]["x_m"], delta=1e-6)
        # Use the half-open interval [0, 1): the periodic endpoint is not a new frame.
        values = [row["x_m"] for row in observed[:-1]]
        expected = [math.cos(omega * index / frames + phase) for index in range(frames)]
        self.assertLess(max(abs(actual - exact) for actual, exact in zip(values, expected)), 1e-6)

        # One numerical observation and one FFT supply the independent spectral checks.
        bins = signal.fft(values)
        self.assertEqual(len(bins), frames)
        peak = max(range(frames // 2 + 1), key=lambda index: math.hypot(*bins[index]))
        self.assertEqual(peak, 4)  # rate=1024 Hz and N=1024 give 1 Hz per bin.
        real, imaginary = bins[peak]
        self.assertAlmostEqual(2 * math.hypot(real, imaginary) / frames, 1.0, delta=1e-6)
        self.assertAlmostEqual(math.atan2(imaginary, real), phase, delta=1e-6)

        # Transform round-trip error is distinct from the simulation's discretization error.
        recovered = signal.ifft(bins)
        self.assertEqual(len(recovered), frames)
        self.assertLess(max(abs(pair[0] - value) for pair, value in zip(recovered, values)), 1e-12)
        self.assertLess(max(abs(pair[1]) for pair in recovered), 1e-12)

        # A small non-Hermitian edit must remain visible before selecting a real waveform.
        imaginary_offset = 1e-9
        edited_bins = [pair[:] for pair in bins]
        edited_bins[0][1] += frames * imaginary_offset
        edited = signal.ifft(edited_bins)
        self.assertEqual(len(edited), frames)
        self.assertLess(max(abs(pair[0] - value) for pair, value in zip(edited, values)), 1e-12)
        self.assertLess(max(abs(pair[1] - imaginary_offset) for pair in edited), 1e-12)

    def test_two_body_spring_conservation_and_samples(self) -> None:
        res = simulate_two_body_spring(duration_s=1.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-4)
        self.assertLess(res["max_momentum_error_kg_mps"], 1e-12)
        samples = res["samples"]
        self.assertEqual(len(samples), 5)
        self.assertAlmostEqual(samples[0]["time_s"], 0.0, places=12)
        self.assertAlmostEqual(samples[-1]["time_s"], 1.0, places=12)
        for i in range(1, len(samples)):
            self.assertGreater(samples[i]["time_s"], samples[i - 1]["time_s"])

    def test_conductor_rail_capacitor_conservation_and_samples(self) -> None:
        res = simulate_conductor_rail_capacitor(duration_s=1.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertGreater(res["joule_heat_j"], 0.0)
        self.assertGreater(res["charge_c"], 0.0)
        self.assertLess(res["velocity_mps"], 5.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_adiabatic_piston_conservation_and_samples(self) -> None:
        res = simulate_adiabatic_piston(duration_s=0.5, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-4)
        self.assertGreater(res["pressure_pa"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_michaelis_menten_conservation_and_samples(self) -> None:
        res = simulate_michaelis_menten(duration_s=2.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertLess(res["substrate"], 1.0)
        self.assertGreater(res["product"], 0.0)
        self.assertAlmostEqual(res["substrate"] + res["product"], 1.0, places=12)
        self.assertEqual(len(res["samples"]), 5)

    def test_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_two_body_spring(duration_s=-0.5)
        with self.assertRaises(ValueError):
            simulate_two_body_spring(steps=0)
        with self.assertRaises(ValueError):
            simulate_two_body_spring(sample_count=-1)
        with self.assertRaises(ValueError):
            simulate_two_body_spring(m1_kg=float("nan"))
        with self.assertRaises(ValueError):
            simulate_conductor_rail_capacitor(capacitance_f=0.0)
        with self.assertRaises(ValueError):
            simulate_conductor_rail_capacitor(b_tesla=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            simulate_adiabatic_piston(gamma=1.0)
        with self.assertRaises(ValueError):
            simulate_adiabatic_piston(x_init_m=0.0)
        with self.assertRaises(ValueError):
            simulate_michaelis_menten(s0=float("inf"))
        with self.assertRaises(ValueError):
            simulate_cart_pendulum(cart_mass_kg=0.0)
        with self.assertRaises(ValueError):
            simulate_rlc_circuit(inductance_h=0.0)
        with self.assertRaises(ValueError):
            simulate_viscous_projectile(drag_coeff=0.0)
        with self.assertRaises(ValueError):
            simulate_consecutive_reaction(k2=0.0)
        with self.assertRaises(ValueError):
            simulate_logistic_growth(carrying_capacity=0.0)

    def test_cart_pendulum_conservation_and_samples(self) -> None:
        res = simulate_cart_pendulum(duration_s=2.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertLess(res["max_momentum_error_kg_mps"], 1e-6)
        self.assertEqual(len(res["samples"]), 5)

    def test_rlc_circuit_conservation_and_samples(self) -> None:
        res = simulate_rlc_circuit(duration_s=2.0, steps=2000, emf_v=1.5, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertGreater(res["dissipated_energy_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_viscous_projectile_conservation_and_samples(self) -> None:
        res = simulate_viscous_projectile(duration_s=2.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertGreater(res["drag_dissipated_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_consecutive_reaction_conservation_and_samples(self) -> None:
        res = simulate_consecutive_reaction(duration_s=3.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertGreater(res["c"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_logistic_growth_and_samples(self) -> None:
        res = simulate_logistic_growth(duration_s=6.0, steps=1000, sample_count=5)
        self.assertGreater(res["population"], 10.0)
        self.assertLess(res["population"], 100.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_damped_driven_oscillator_conservation_and_samples(self) -> None:
        res = simulate_damped_driven_oscillator(duration_s=6.0, steps=3000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertGreater(res["damped_energy_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_charged_particle_em_conservation_and_samples(self) -> None:
        res = simulate_charged_particle_em(duration_s=4.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertEqual(len(res["samples"]), 5)

    def test_kepler_orbit_conservation_and_samples(self) -> None:
        res = simulate_kepler_orbit(duration_s=6.0, steps=3000, sample_count=5)
        self.assertLess(res["max_energy_error_j_per_kg"], 1e-5)
        self.assertLess(res["max_angular_momentum_error_m2_s"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_predator_prey_invariant_and_samples(self) -> None:
        res = simulate_predator_prey(duration_s=10.0, steps=4000, sample_count=5)
        self.assertLess(res["max_invariant_error"], 1e-7)
        self.assertEqual(len(res["samples"]), 5)

    def test_two_body_thermal_conservation_and_samples(self) -> None:
        res = simulate_two_body_thermal(duration_s=20.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-9)
        self.assertGreater(res["entropy_production_j_per_k"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_additional_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_damped_driven_oscillator(drive_omega_rad_s=0.0)
        with self.assertRaises(ValueError):
            simulate_charged_particle_em(charge_c=0.0)
        with self.assertRaises(ValueError):
            simulate_kepler_orbit(r0_m=0.0)
        with self.assertRaises(ValueError):
            simulate_predator_prey(prey0=0.0)
        with self.assertRaises(ValueError):
            simulate_two_body_thermal(t1_0_k=0.0)
        with self.assertRaises(ValueError):
            simulate_coupled_modes(wall_k=0.0)
        with self.assertRaises(ValueError):
            simulate_mutual_inductance_lc(inductance_h=1.0, mutual_m_h=1.0)
        with self.assertRaises(ValueError):
            simulate_atmospheric_profile(max_altitude_m=50000.0)
        with self.assertRaises(ValueError):
            simulate_reversible_reaction(a0=0.0, b0=0.0)
        with self.assertRaises(ValueError):
            simulate_sir_epidemic(population=100.0, s0=80.0, i0=30.0)

    def test_coupled_modes_conservation_and_samples(self) -> None:
        res = simulate_coupled_modes(duration_s=6.0, steps=6000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-4)
        self.assertEqual(len(res["samples"]), 5)

    def test_mutual_inductance_lc_conservation_and_samples(self) -> None:
        res = simulate_mutual_inductance_lc(duration_s=4.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertEqual(len(res["samples"]), 5)

    def test_mutual_inductance_uncoupled_small_signal(self) -> None:
        run = simulate_mutual_inductance_lc(
            duration_s=math.pi / 2, steps=512, mutual_m_h=0.0, q2_0_c=1e-20)
        self.assertAlmostEqual(run["q2_c"] / 1e-20, -1.0, delta=1e-10)

    def test_mutual_inductance_nearly_singular_quarter_period(self) -> None:
        for inductance in (1.0, 1.5):
            mutual = math.nextafter(inductance, 0.0)
            fast = 1.0 / math.sqrt((inductance - mutual) * 0.25)
            slow = 1.0 / math.sqrt((inductance + mutual) * 0.25)
            end = math.pi / (2.0 * fast)
            run = simulate_mutual_inductance_lc(
                duration_s=end, steps=512, inductance_h=inductance, mutual_m_h=mutual,
                capacitance_f=0.25, q1_0_c=2.0, q2_0_c=0.0, sample_count=17)
            self.assertEqual(len(run["samples"]), 17)
            self.assertLess(run["max_energy_error_j"], 1e-10)
            for i, row in enumerate(run["samples"]):
                with self.subTest(inductance=inductance, index=i):
                    t = end * i / 16
                    self.assertEqual(row["time_s"], t)
                    for sign, key in ((1, "1"), (-1, "2")):
                        q = math.cos(slow * t) + sign * math.cos(fast * t)
                        current = -slow * math.sin(slow * t) - sign * fast * math.sin(fast * t)
                        self.assertAlmostEqual(row[f"q{key}_c"], q, delta=1e-10)
                        self.assertAlmostEqual(row[f"i{key}_a"] / fast, current / fast, delta=1e-10)
                    self.assertAlmostEqual(row["total_energy_j"], 8.0, delta=1e-10)
            for invalid in (inductance, math.nextafter(inductance, math.inf)):
                with self.assertRaises(ValueError):
                    simulate_mutual_inductance_lc(inductance_h=inductance, mutual_m_h=invalid)

    def test_atmospheric_profile_hydrostatic_balance_and_samples(self) -> None:
        res = simulate_atmospheric_profile(max_altitude_m=10000.0, steps=1000, sample_count=5)
        self.assertLess(res["max_hydrostatic_error_pa"], 1e-6)
        self.assertLess(res["pressure_pa"], 101325.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_reversible_reaction_conservation_and_samples(self) -> None:
        res = simulate_reversible_reaction(duration_s=5.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_sir_epidemic_invariants_and_samples(self) -> None:
        res = simulate_sir_epidemic(duration_s=60.0, steps=2400, sample_count=5)
        self.assertLess(res["max_population_error"], 1e-11)
        self.assertLess(res["max_invariant_error"], 1e-6)
        self.assertGreater(res["peak_infected"], 10.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_double_pendulum_conservation_and_samples(self) -> None:
        res = simulate_double_pendulum(duration_s=4.0, steps=4000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertEqual(len(res["samples"]), 5)

    def test_rutherford_scattering_conservation_and_samples(self) -> None:
        res = simulate_rutherford_scattering(duration_s=4.0, steps=4000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-5)
        self.assertLess(res["max_angular_momentum_error_kg_m2_s"], 1e-12)
        self.assertGreater(res["x_m"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_second_order_reaction_conservation_and_samples(self) -> None:
        res = simulate_second_order_reaction(duration_s=5.0, steps=1000, sample_count=5)
        self.assertLess(res["max_stoichiometric_error"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_radiative_cooling_conservation_and_samples(self) -> None:
        res = simulate_radiative_cooling(duration_s=1000.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-7)
        self.assertLess(res["temperature_k"], 600.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_lif_neuron_spikes_and_samples(self) -> None:
        res = simulate_lif_neuron(duration_s=0.2, steps=4000, sample_count=5)
        self.assertGreater(res["spike_count"], 0)
        self.assertGreater(res["firing_rate_hz"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_latest_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_double_pendulum(l1_m=0.0)
        with self.assertRaises(ValueError):
            simulate_rutherford_scattering(x_start_m=1.0)
        with self.assertRaises(ValueError):
            simulate_second_order_reaction(k=0.0)
        with self.assertRaises(ValueError):
            simulate_radiative_cooling(emissivity=1.2)
        with self.assertRaises(ValueError):
            simulate_lif_neuron(v_th_v=-0.08, v_reset_v=-0.07)
        with self.assertRaises(ValueError):
            simulate_van_der_pol(mu=0.0)
        with self.assertRaises(ValueError):
            simulate_bouncing_ball(restitution=1.0)
        with self.assertRaises(ValueError):
            simulate_autocatalytic_reaction(b0=0.0)
        with self.assertRaises(ValueError):
            simulate_planetary_energy_balance(albedo=1.0)
        with self.assertRaises(ValueError):
            simulate_gene_expression(gamma_p=0.0)

    def test_van_der_pol_limit_cycle_and_samples(self) -> None:
        res = simulate_van_der_pol(duration_s=20.0, steps=4000, sample_count=5)
        self.assertLess(res["max_energy_error"], 1e-6)
        self.assertGreater(res["max_amplitude"], 1.9)
        self.assertEqual(len(res["samples"]), 5)

    def test_bouncing_ball_energy_balance_and_samples(self) -> None:
        res = simulate_bouncing_ball(duration_s=6.0, steps=3000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-9)
        self.assertGreater(res["bounce_count"], 2)
        self.assertEqual(len(res["samples"]), 5)


    def test_bouncing_ball_stays_at_rest_after_one_inelastic_impact(self) -> None:
        for steps in (7, 8):  # Impact inside a step and exactly at a grid point.
            with self.subTest(steps=steps):
                result = simulate_bouncing_ball(
                    duration_s=2.0, steps=steps, height_m=0.125,
                    restitution=0.0, g_mps2=1.0, sample_count=steps + 1,
                )
                self.assertEqual(result["bounce_count"], 1)
                self.assertEqual(result["height_m"], 0.0)
                self.assertEqual(result["velocity_mps"], 0.0)
                self.assertAlmostEqual(result["dissipated_energy_j"], 0.125)
                self.assertLess(result["max_energy_error_j"], 1e-12)
                settled = [s for s in result["samples"] if s["time_s"] >= 0.5]
                self.assertTrue(settled)
                for sample in settled:
                    self.assertEqual(sample["height_m"], 0.0)
                    self.assertEqual(sample["velocity_mps"], 0.0)

    def test_autocatalytic_reaction_conservation_and_samples(self) -> None:
        res = simulate_autocatalytic_reaction(duration_s=8.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertGreater(res["b"], 0.05)
        self.assertEqual(len(res["samples"]), 5)

    def test_planetary_energy_balance_and_samples(self) -> None:
        res = simulate_planetary_energy_balance(duration_s=5.0e8, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j_per_m2"], 1e-3)
        self.assertGreater(res["temperature_k"], 255.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_gene_expression_and_samples(self) -> None:
        res = simulate_gene_expression(duration_s=20.0, steps=2000, sample_count=5)
        self.assertGreater(res["mrna"], 3.9)
        self.assertGreater(res["protein"], 50.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_elastic_wall_collisions_pi_and_energy(self) -> None:
        res = simulate_elastic_wall_collisions(
            duration_s=15.0, steps=3000, big_mass_kg=100.0, small_mass_kg=1.0, sample_count=5
        )
        self.assertEqual(res["collision_count"], 31)
        self.assertLess(res["max_energy_error_j"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_vibrating_string_conservation_and_samples(self) -> None:
        res = simulate_vibrating_string(duration_s=1.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-5)
        self.assertEqual(len(res["samples"]), 5)

    def test_spin_precession_norm_and_samples(self) -> None:
        res = simulate_spin_precession(duration_s=10.0, steps=2000, sample_count=5)
        self.assertLess(res["max_norm_error"], 1e-9)
        self.assertEqual(len(res["samples"]), 5)

    def test_hill_kinetics_conservation_and_samples(self) -> None:
        res = simulate_hill_kinetics(duration_s=2.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_chemostat_and_samples(self) -> None:
        res = simulate_chemostat(duration_s=20.0, steps=2000, sample_count=5)
        self.assertGreater(res["biomass"], 0.5)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch5_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_elastic_wall_collisions(x_big_0_m=1.0, x_small_0_m=2.0)
        with self.assertRaises(ValueError):
            simulate_vibrating_string(mode_n=20, num_masses=16)
        with self.assertRaises(ValueError):
            simulate_spin_precession(theta0_rad=3.5)
        with self.assertRaises(ValueError):
            simulate_hill_kinetics(hill_n=0.0)
        with self.assertRaises(ValueError):
            simulate_chemostat(dilution_rate=0.0)

    def test_photoelectric_retarding_flight_and_samples(self) -> None:
        res = simulate_photoelectric_retarding_flight(duration_s=2.0e-8, steps=1000, sample_count=5)
        self.assertTrue(res["emitted"])
        self.assertTrue(res["reached_anode"])
        self.assertLess(res["max_energy_error_j"], 1e-25)
        self.assertEqual(len(res["samples"]), 5)

    def test_heat_diffusion_1d_and_samples(self) -> None:
        res = simulate_heat_diffusion_1d(duration_s=200.0, steps=2000, sample_count=5)
        self.assertLessEqual(res["cfl"], 0.5)
        self.assertLess(res["peak_temperature_k"], 100.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_dielectric_slab_motion_conservation_and_samples(self) -> None:
        res = simulate_dielectric_slab_motion(duration_s=0.5, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-9)
        self.assertGreater(res["x_m"], 0.02)
        self.assertEqual(len(res["samples"]), 5)

    def test_competitive_inhibition_conservation_and_samples(self) -> None:
        res = simulate_competitive_inhibition(duration_s=3.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_rocket_ascent_and_samples(self) -> None:
        res = simulate_rocket_ascent(duration_s=40.0, steps=2000, sample_count=5)
        self.assertGreater(res["velocity_mps"], 3000.0)
        self.assertGreater(res["altitude_m"], 40000.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch6_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_photoelectric_retarding_flight(wavelength_nm=0.0)
        with self.assertRaises(ValueError):
            simulate_heat_diffusion_1d(duration_s=200.0, steps=10, num_nodes=31)
        with self.assertRaises(ValueError):
            simulate_dielectric_slab_motion(rel_permittivity=0.5)
        with self.assertRaises(ValueError):
            simulate_competitive_inhibition(k_i=0.0)
        with self.assertRaises(ValueError):
            simulate_rocket_ascent(dry_mass_kg=1200.0, initial_mass_kg=1000.0)

    def test_coriolis_inertial_speed_and_samples(self) -> None:
        res = simulate_coriolis_inertial(duration_s=86400.0, steps=2000, sample_count=5)
        self.assertLess(res["max_speed_error_mps"], 1e-9)
        self.assertEqual(len(res["samples"]), 5)

    def test_doppler_wavefronts_and_samples(self) -> None:
        res = simulate_doppler_wavefronts(num_pulses=20, sample_count=5)
        self.assertAlmostEqual(res["observed_freq_hz"], 440.0 * (350.0 / 320.0), places=9)
        self.assertEqual(len(res["samples"]), 5)

    def test_eddy_brake_conservation_and_samples(self) -> None:
        res = simulate_eddy_brake(duration_s=2.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertGreater(res["joule_heat_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_weak_acid_relaxation_and_samples(self) -> None:
        res = simulate_weak_acid_relaxation(duration_s=1.0e-4, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error_m"], 1e-12)
        self.assertGreater(res["ph"], 2.5)
        self.assertLess(res["ph"], 3.5)
        self.assertEqual(len(res["samples"]), 5)

    def test_allele_selection_fisher_monotonic_and_samples(self) -> None:
        res = simulate_allele_selection(generations=50, sample_count=5)
        self.assertGreater(res["p"], 0.1)
        self.assertGreater(res["mean_fitness"], res["initial_mean_fitness"])
        self.assertEqual(len(res["samples"]), 5)

    def test_batch7_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_coriolis_inertial(latitude_deg=0.0)
        with self.assertRaises(ValueError):
            simulate_doppler_wavefronts(v_source_mps=350.0)
        with self.assertRaises(ValueError):
            simulate_eddy_brake(resistance_ohm=0.0)
        with self.assertRaises(ValueError):
            simulate_weak_acid_relaxation(concentration_m=0.0)
        with self.assertRaises(ValueError):
            simulate_allele_selection(p0=1.2)

    def test_rolling_incline_conservation_and_samples(self) -> None:
        res = simulate_rolling_incline(duration_s=0.9, steps=1000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-6)
        self.assertEqual(len(res["samples"]), 5)

    def test_rl_transient_conservation_and_samples(self) -> None:
        res = simulate_rl_transient(duration_s=0.2, steps=1000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-9)
        self.assertEqual(len(res["samples"]), 5)

    def test_electrical_relaxation_step_bounds(self) -> None:
        for simulate, options in (
            (simulate_rl_transient, {"resistance_ohm": 1.0, "inductance_h": 1.0}),
            (simulate_two_stage_rc, {"r1_ohm": 1.0, "r2_ohm": 1.0, "c1_f": 3.0, "c2_f": 3.0}),
        ):
            for count in (0, 5):
                with self.subTest(simulator=simulate.__name__, sample_count=count):
                    result = simulate(duration_s=1.0, steps=1, sample_count=count, **options)
                    self.assertTrue(all(math.isfinite(value) for key, value in result.items() if key != "samples"))
                    with self.assertRaisesRegex(ValueError, "conservative relaxation-step limit"):
                        simulate(duration_s=math.nextafter(1.0, math.inf), steps=1, sample_count=count, **options)
            with self.subTest(simulator=simulate.__name__), self.assertRaisesRegex(ValueError, "increase steps"):
                simulate(steps=1)

    def test_electrical_signed_states_and_work_remain_valid(self) -> None:
        # These circuits can return energy to the source; work must not be clipped.
        rl = simulate_rl_transient(duration_s=0.001, steps=4, emf_v=12.0, i0_a=-1.0, sample_count=5)
        self.assertLess(rl["current_a"], 0.0)
        self.assertLess(rl["emf_work_j"], 0.0)
        self.assertGreater(rl["joule_heat_j"], 0.0)
        rc = simulate_two_stage_rc(duration_s=0.00001, steps=4, v_in=1.0, v1_0=2.0, v2_0=-1.0, sample_count=5)
        self.assertLess(rc["v2_v"], 0.0)
        self.assertLess(rc["input_work_j"], 0.0)
        self.assertGreater(rc["joule_heat_j"], 0.0)
        for result in (rl, rc):
            self.assertLess(result["max_energy_error_j"], 1e-8)
            self.assertEqual(len(result["samples"]), 5)

    def test_electrical_nonfinite_derived_values_are_rejected(self) -> None:
        for simulate, cases in (
            (simulate_rl_transient, ({"i0_a": 1e308}, {"inductance_h": 5e-324}, {"emf_v": 1e308})),
            (simulate_two_stage_rc, ({"v1_0": 1e308}, {"r1_ohm": 5e-324}, {"c1_f": 5e-324}, {"v_in": 1e308})),
        ):
            for options in cases:
                with self.subTest(simulator=simulate.__name__, options=options), self.assertRaises(ValueError):
                    simulate(**options)
            with self.subTest(simulator=simulate.__name__, duration_s=5e-324), self.assertRaisesRegex(ValueError, "time step"):
                simulate(duration_s=5e-324, steps=2)

    def test_electrical_zero_duration_skips_rhs_and_keeps_observations(self) -> None:
        for simulate, options, state in (
            (simulate_rl_transient, {"inductance_h": 5e-324, "i0_a": -1.0}, {"current_a": -1.0}),
            (simulate_two_stage_rc, {"r1_ohm": 5e-324, "v1_0": -1.0, "v2_0": 2.0}, {"v1_v": -1.0, "v2_v": 2.0}),
        ):
            with self.subTest(simulator=simulate.__name__):
                result = simulate(duration_s=0.0, steps=4, sample_count=5, **options)
                self.assertEqual(result["max_energy_error_j"], 0.0)
                self.assertEqual(result["joule_heat_j"], 0.0)
                self.assertEqual(len(result["samples"]), 5)
                for row in result["samples"]:
                    self.assertEqual(row["time_s"], 0.0)
                    for name, expected in state.items():
                        self.assertEqual(row[name], expected)
                        self.assertEqual(result[name], expected)

    def test_fermat_ray_descent_and_samples(self) -> None:
        res = simulate_fermat_ray_descent(iterations=200, sample_count=5)
        self.assertLess(res["snell_residual"], 1e-9)
        self.assertEqual(len(res["samples"]), 5)

    def test_henry_partition_conservation_and_samples(self) -> None:
        res = simulate_henry_partition(duration_s=10.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)
        self.assertAlmostEqual(res["c_gas"], 0.5 + 0.5 * math.exp(-8.0), delta=1e-10)
        self.assertAlmostEqual(res["c_liq"], 1.0 - math.exp(-8.0), delta=1e-10)

    def test_henry_partition_rejects_unphysical_coarse_steps(self) -> None:
        # Mass conservation alone missed cg=55.67, cl=-109.33 at steps=1.
        for steps in (1, 7):
            for count in (0, 5):
                with self.subTest(steps=steps, sample_count=count), self.assertRaisesRegex(
                    ValueError, "conservative physical-stage limit",
                ):
                    simulate_henry_partition(duration_s=10.0, steps=steps, sample_count=count)

    def test_henry_partition_physical_step_boundary_and_observations(self) -> None:
        options = {"vol_gas_l": 1.0, "vol_liq_l": 1.0, "henry_h": 1.0, "k_transfer_per_s": 0.5}
        # lambda=1/s and dt=1s exercise the accepted boundary in both directions.
        for cg0, cl0 in ((1.0, 0.0), (0.0, 1.0), (0.25, 0.25), (0.0, 0.0)):
            with self.subTest(c_gas_0=cg0, c_liq_0=cl0):
                res = simulate_henry_partition(
                    duration_s=8.0, steps=8, c_gas_0=cg0, c_liq_0=cl0, sample_count=9, **options,
                )
                equilibrium = (cg0 + cl0) / 2.0
                rows = res["samples"]
                self.assertEqual([row["time_s"] for row in rows], list(range(9)))
                for row in rows:
                    for name, initial in (("c_gas", cg0), ("c_liq", cl0)):
                        self.assertTrue(math.isfinite(row[name]))
                        self.assertGreaterEqual(row[name], min(initial, equilibrium))
                        self.assertLessEqual(row[name], max(initial, equilibrium))
                    self.assertAlmostEqual(row["c_gas"] + row["c_liq"], cg0 + cl0, delta=1e-12)
                self.assertEqual(res["c_gas"], rows[-1]["c_gas"])
                self.assertEqual(res["c_liq"], rows[-1]["c_liq"])
        with self.assertRaisesRegex(ValueError, "conservative physical-stage limit"):
            simulate_henry_partition(duration_s=math.nextafter(1.0, math.inf), steps=1, **options)

    def test_henry_partition_rejects_nonfinite_derived_values(self) -> None:
        # All inputs below are finite; overflow in a derived value must fail explicitly.
        cases = (
            ({"c_gas_0": 1e308}, "total_moles"),
            ({"vol_gas_l": 5e-324}, "volume ratio"),
            ({"henry_h": 5e-324}, "relaxation rate"),
            ({"k_transfer_per_s": 1e308}, "relaxation rate"),
            ({"vol_gas_l": 1.0, "henry_h": 1e-308, "k_transfer_per_s": 1e-308,
              "c_gas_0": 1e308}, "transfer flux"),
            ({"vol_gas_l": 1e-308, "henry_h": 1e308,
              "c_gas_0": 1e308, "c_liq_0": 1e308}, "gas derivative"),
        )
        for options, message in cases:
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, message):
                simulate_henry_partition(duration_s=0.1, steps=1, **options)

    def test_henry_partition_zero_duration_preserves_initial_observations(self) -> None:
        res = simulate_henry_partition(
            duration_s=0.0, steps=4, vol_gas_l=5e-324, henry_h=5e-324,
            c_gas_0=1.0, c_liq_0=2.0, sample_count=5,
        )
        self.assertEqual(res["c_gas"], 1.0)
        self.assertEqual(res["c_liq"], 2.0)
        self.assertEqual(res["total_moles"], 2.0)
        self.assertEqual(res["max_mass_error"], 0.0)
        self.assertEqual(res["samples"], [
            {"time_s": 0.0, "c_gas": 1.0, "c_liq": 2.0, "step": index, "rate": None}
            for index in range(5)
        ])
        with self.assertRaises(ValueError):
            simulate_henry_partition(k_transfer_per_s=0.0)

    def test_henry_partition_fourth_order_step_halving_convergence(self) -> None:
        # Independently solve the default exchange: cg=.5+.5*exp(-.8t), cl=1-exp(-.8t).
        expected = {"c_gas": 0.5 + 0.5 * math.exp(-1.6), "c_liq": 1.0 - math.exp(-1.6)}
        errors = []
        for steps in (4, 8, 16):
            res = simulate_henry_partition(duration_s=2.0, steps=steps)
            errors.append(max(abs(res[name] - value) for name, value in expected.items()))
        self.assertLess(errors[-1], 3e-7)
        for coarse, fine in zip(errors, errors[1:]):
            self.assertGreater(fine, 0.0)
            self.assertGreater(coarse / fine, 14.0)
            self.assertLess(coarse / fine, 20.0)

    def test_logistic_harvesting_and_samples(self) -> None:
        res = simulate_logistic_harvesting(duration_s=20.0, steps=2000, sample_count=5)
        self.assertGreater(res["cumulative_yield"], 0.0)
        self.assertGreater(res["population"], 500.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch8_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_rolling_incline(incline_deg=90.0)
        with self.assertRaises(ValueError):
            simulate_rl_transient(inductance_h=0.0)
        with self.assertRaises(ValueError):
            simulate_fermat_ray_descent(n1=0.0)
        with self.assertRaises(ValueError):
            simulate_henry_partition(henry_h=0.0)
        with self.assertRaises(ValueError):
            simulate_logistic_harvesting(carrying_capacity=0.0)

    def test_torsion_pendulum_conservation_and_samples(self) -> None:
        res = simulate_torsion_pendulum(duration_s=5.0, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-8)
        self.assertGreater(res["dissipated_energy_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_two_stage_rc_conservation_and_samples(self) -> None:
        res = simulate_two_stage_rc(duration_s=0.01, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-8)
        self.assertGreater(res["v2_v"], 4.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_stokes_settling_conservation_and_samples(self) -> None:
        res = simulate_stokes_settling(duration_s=0.1, steps=1000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-9)
        self.assertGreater(res["drag_work_j"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_nernst_cell_discharge_conservation_and_samples(self) -> None:
        res = simulate_nernst_cell_discharge(duration_s=100.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error_m"], 1e-12)
        self.assertGreater(res["c_anode_m"], 0.01)
        self.assertEqual(len(res["samples"]), 5)

    def test_facilitated_transport_conservation_and_samples(self) -> None:
        res = simulate_facilitated_transport(duration_s=10.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertGreater(res["c_in"], 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch9_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_torsion_pendulum(inertia_kg_m2=0.0)
        with self.assertRaises(ValueError):
            simulate_two_stage_rc(r1_ohm=0.0)
        with self.assertRaises(ValueError):
            simulate_stokes_settling(viscosity_pa_s=0.0)
        with self.assertRaises(ValueError):
            simulate_nernst_cell_discharge(valence_z=0)
        with self.assertRaises(ValueError):
            simulate_facilitated_transport(k_t=0.0)

    def test_bragg_pattern_and_samples(self) -> None:
        res = simulate_bragg_pattern(num_angles=180, sample_count=5)
        self.assertGreater(res["peak_intensity"], 100.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_magnetic_mirror_conservation_and_samples(self) -> None:
        res = simulate_magnetic_mirror(duration_s=3.0e-5, steps=2000, sample_count=5)
        self.assertLess(res["max_energy_error_j"], 1e-19)
        self.assertAlmostEqual(res["max_z_m"], math.sqrt(0.75), places=3)
        self.assertEqual(len(res["samples"]), 5)

    def test_osmotic_rise_and_samples(self) -> None:
        res = simulate_osmotic_rise(duration_s=50.0, steps=1000, sample_count=5)
        self.assertGreater(res["height_m"], 10.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_poiseuille_radial_profile_and_samples(self) -> None:
        res = simulate_poiseuille_radial_profile(num_shells=80, sample_count=5)
        self.assertLess(res["flow_error_m3_s"] / res["exact_flow_rate_m3_s"], 1e-3)
        self.assertEqual(len(res["samples"]), 5)

    def test_genetic_toggle_bistable_and_samples(self) -> None:
        res = simulate_genetic_toggle(duration_s=15.0, steps=1500, sample_count=5)
        self.assertGreater(res["u"], 3.0)
        self.assertLess(res["v"], 0.5)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch10_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_bragg_pattern(num_angles=1)
        with self.assertRaises(ValueError):
            simulate_magnetic_mirror(pitch_angle_deg=90.0)
        with self.assertRaises(ValueError):
            simulate_osmotic_rise(hydraulic_k=0.0)
        with self.assertRaises(ValueError):
            simulate_poiseuille_radial_profile(radius_m=0.0)
        with self.assertRaises(ValueError):
            simulate_genetic_toggle(alpha=0.0)

    def test_foucault_pendulum_conservation_and_samples(self) -> None:
        res = simulate_foucault_pendulum(duration_s=300.0, steps=6000, sample_count=5)
        self.assertLess(res["max_energy_error_j_per_kg"], 1e-6)
        self.assertGreater(abs(res["y_m"]), 0.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_hall_charge_buildup_and_samples(self) -> None:
        res = simulate_hall_charge_buildup(duration_s=8.0e-12, steps=2000, sample_count=5)
        self.assertAlmostEqual(res["hall_voltage_v"], res["equilibrium_voltage_v"], places=6)
        self.assertEqual(len(res["samples"]), 5)

    def test_double_slit_profile_and_samples(self) -> None:
        res = simulate_double_slit_profile(num_points=201, sample_count=5)
        self.assertAlmostEqual(res["max_intensity"], 1.0, places=12)
        self.assertGreater(res["bright_fringe_count"], 1)
        self.assertEqual(len(res["samples"]), 5)

    def test_residue_theorem_and_samples(self) -> None:
        res = simulate_residue_theorem(contour_samples=256, sample_count=5)
        self.assertLess(res["holomorphic_integral_abs"], 1e-12)
        self.assertLess(res["residue_theorem_error"], 1e-10)
        self.assertEqual(len(res["samples"]), 5)

    def test_maxwell_vacuum_wave_and_samples(self) -> None:
        res = simulate_maxwell_vacuum_wave(sample_count=5, path_samples=32)
        self.assertLess(res["max_phase_speed_error"], 1e-9)
        self.assertLess(res["max_phase_mismatch"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)

    def test_substrate_inhibition_conservation_and_samples(self) -> None:
        res = simulate_substrate_inhibition(duration_s=10.0, steps=1000, sample_count=5)
        self.assertLess(res["max_mass_error"], 1e-12)
        self.assertGreater(res["peak_rate"], 0.5)
        self.assertEqual(len(res["samples"]), 5)

    def test_competitive_lotka_volterra_and_samples(self) -> None:
        res = simulate_competitive_lotka_volterra(duration_s=30.0, steps=1500, sample_count=5)
        self.assertGreater(res["n1"], 70.0)
        self.assertGreater(res["n2"], 35.0)
        self.assertEqual(len(res["samples"]), 5)

    def test_batch11_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_foucault_pendulum(latitude_deg=0.0)
        with self.assertRaises(ValueError):
            simulate_hall_charge_buildup(carrier_charge_c=0.0)
        with self.assertRaises(ValueError):
            simulate_double_slit_profile(slit_width_m=1.0e-3, slit_sep_m=2.0e-4)
        with self.assertRaises(ValueError):
            simulate_substrate_inhibition(k_si=0.0)
        with self.assertRaises(ValueError):
            simulate_competitive_lotka_volterra(k1=0.0)

    def test_lorenz_convection_sim(self) -> None:
        res = simulate_lorenz_convection(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["max_z"]), 10.0)
        self.assertTrue(math.isfinite(float(res["x"])))
        self.assertTrue(math.isfinite(float(res["y"])))
        self.assertTrue(math.isfinite(float(res["z"])))

    def test_acoustic_pipe_modes_sim(self) -> None:
        res = simulate_acoustic_pipe_modes(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLessEqual(float(res["courant"]), 1.0)
        self.assertGreater(float(res["initial_energy"]), 0.0)
        self.assertLess(
            float(res["max_energy_error"]) / float(res["initial_energy"]),
            0.05,
        )

    def test_rabi_bloch_vector_sim(self) -> None:
        res = simulate_rabi_bloch_vector(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_norm_error"]), 1e-6)
        self.assertGreaterEqual(float(res["p_excited"]), 0.0)
        self.assertLessEqual(float(res["p_excited"]), 1.0)

    def test_thermal_runaway_sim(self) -> None:
        res = simulate_thermal_runaway(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreaterEqual(float(res["max_temperature_k"]), 355.0)
        self.assertLess(
            float(res["max_energy_error_j"]) / max(1.0, float(res["heat_generated_j"])),
            1e-10,
        )

    def test_fitzhugh_nagumo_sim(self) -> None:
        res = simulate_fitzhugh_nagumo(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreaterEqual(int(res["spike_count"]), 1)
        self.assertTrue(math.isfinite(float(res["v"])))
        self.assertTrue(math.isfinite(float(res["w"])))

    def test_batch12_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_lorenz_convection(sigma=0.0)
        with self.assertRaises(ValueError):
            simulate_acoustic_pipe_modes(open_ends=3)
        with self.assertRaises(ValueError):
            simulate_rabi_bloch_vector(rabi_omega_rad_s=-1.0)
        with self.assertRaises(ValueError):
            simulate_thermal_runaway(c_v_j_per_k=0.0)
        with self.assertRaises(ValueError):
            simulate_fitzhugh_nagumo(eps=0.0)

    def test_bateman_decay_sim(self) -> None:
        res = simulate_bateman_decay(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_conservation_error"]), 1e-9)
        for row in res["samples"]:
            time = row["time_s"]
            expected_a = 1000.0 * math.exp(-0.5 * time)
            expected_b = 1000.0 * 0.5 / (0.2 - 0.5) * (math.exp(-0.5 * time) - math.exp(-0.2 * time))
            self.assertAlmostEqual(row["n_a"], expected_a, places=6)
            self.assertAlmostEqual(row["n_b"], expected_b, places=6)
            self.assertAlmostEqual(row["n_c"], 1000.0 - expected_a - expected_b, places=6)
        self.assertGreater(float(res["max_n_b"]), 0.0)
        equal = simulate_bateman_decay(lambda_b=0.5, sample_count=5)
        for row in equal["samples"]:
            self.assertAlmostEqual(row["n_b"], 500.0 * row["time_s"] * math.exp(-0.5 * row["time_s"]), places=6)
        zero = simulate_bateman_decay(duration_s=0.0, n_a0=2.0, n_b0=3.0, n_c0=4.0, sample_count=2)
        self.assertEqual((zero["n_a"], zero["n_b"], zero["n_c"]), (2.0, 3.0, 4.0))
        with self.assertRaises(ValueError):
            simulate_bateman_decay(duration_s=10.0, steps=1)

    def test_single_slit_profile_sim(self) -> None:
        res = simulate_single_slit_profile(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertAlmostEqual(float(res["peak_intensity"]), 1.0, places=9)
        self.assertLess(float(res["symmetry_error"]), 1e-12)
        self.assertAlmostEqual(float(res["first_minimum_position_m"]), 0.005, places=3)

    def test_van_der_waals_compression_sim(self) -> None:
        res = simulate_van_der_waals_compression(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["work_done_on_gas_j"]), 0.0)
        self.assertLess(float(res["work_error_j"]), 1e-2)

    def test_donnan_relaxation_sim(self) -> None:
        res = simulate_donnan_relaxation(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_charge_balance_error"]), 1e-12)
        self.assertGreater(float(res["donnan_ratio"]), 1.0)
        equilibrium = (0.05 + math.sqrt(0.05**2 + 4.0 * 0.1**2)) / 2.0
        for row in res["samples"]:
            self.assertAlmostEqual(row["m_in_mol_l"] - row["a_in_mol_l"], 0.05, places=12)
            self.assertLessEqual(row["m_in_mol_l"], equilibrium)
        self.assertLess(abs(res["m_in_mol_l"] - equilibrium), 0.001)
        zero = simulate_donnan_relaxation(duration_s=0.0, sample_count=2)
        self.assertEqual((zero["m_in_mol_l"], zero["a_in_mol_l"]), (0.1, 0.05))
        with self.assertRaises(ValueError):
            simulate_donnan_relaxation(duration_s=20.0, steps=1)

    def test_shallow_water_1d_sim(self) -> None:
        res = simulate_shallow_water_1d(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLessEqual(float(res["courant"]), 1.0)
        self.assertGreater(float(res["initial_energy"]), 0.0)
        self.assertLess(
            float(res["max_energy_error"]) / float(res["initial_energy"]),
            0.05,
        )

    def test_batch13_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_bateman_decay(lambda_a=0.0)
        with self.assertRaises(ValueError):
            simulate_single_slit_profile(slit_points=2)
        with self.assertRaises(ValueError):
            simulate_van_der_waals_compression(v_final_m3_per_mol=1.0e-5)
        with self.assertRaises(ValueError):
            simulate_donnan_relaxation(m_in0_mol_l=0.2, a_in0_mol_l=0.05, z_p_conc_eq_l=0.05)
        with self.assertRaises(ValueError):
            simulate_shallow_water_1d(duration_s=100.0, steps=10)

    def test_nonlinear_pendulum_sim(self) -> None:
        res = simulate_nonlinear_pendulum(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_energy_error_j"]), 1e-3)
        self.assertGreater(float(res["measured_period_s"]), 2.0)

    def test_plasma_oscillation_sim(self) -> None:
        res = simulate_plasma_oscillation(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_energy_error_ratio"]), 1e-3)
        self.assertGreater(float(res["plasma_omega_rad_s"]), 1.0e9)

    def test_langmuir_adsorption_sim(self) -> None:
        res = simulate_langmuir_adsorption(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_analytic_error"]), 1e-9)
        self.assertGreater(float(res["theta"]), 0.79)

    def test_brusselator_sim(self) -> None:
        res = simulate_brusselator(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["amplitude_x"]), 1.0)
        self.assertGreater(float(res["min_x"]), 0.0)

    def test_geostrophic_adjustment_sim(self) -> None:
        res = simulate_geostrophic_adjustment(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_invariant_error"]), 1e-8)

    def test_batch14_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_nonlinear_pendulum(theta0_rad=3.2)
        with self.assertRaises(ValueError):
            simulate_plasma_oscillation(electron_density_m3=0.0)
        with self.assertRaises(ValueError):
            simulate_langmuir_adsorption(theta0=1.2)
        with self.assertRaises(ValueError):
            simulate_brusselator(x0=0.0)
        with self.assertRaises(ValueError):
            simulate_geostrophic_adjustment(latitude_deg=0.0)

    def test_ultracentrifuge_sim(self) -> None:
        res = simulate_ultracentrifuge_trajectory(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["radius_m"]), 0.05)
        self.assertLess(float(res["max_analytic_error_m"]), 1e-10)

    def test_joule_radiative_sim(self) -> None:
        res = simulate_joule_radiative(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["temperature_k"]), 300.0)
        self.assertLess(float(res["max_energy_error_j"]), 1e-4)

    def test_acid_base_titration_sim(self) -> None:
        res = simulate_acid_base_titration(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertAlmostEqual(float(res["steepest_v_base_ml"]), 25.0, delta=0.5)
        self.assertLess(float(res["max_charge_residual"]), 1e-12)

    def test_hawk_dove_replicator_sim(self) -> None:
        res = simulate_hawk_dove_replicator(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertAlmostEqual(float(res["hawk_freq"]), 2.0 / 3.0, places=4)
        self.assertGreaterEqual(float(res["min_hawk_freq"]), 0.0)
        self.assertLessEqual(float(res["max_hawk_freq"]), 1.0)

    def test_isostatic_rebound_sim(self) -> None:
        res = simulate_isostatic_rebound(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["uplift_m"]), 0.0)
        self.assertLess(float(res["max_analytic_error_m"]), 1e-8)

    def test_vicsek_flocking_sim(self) -> None:
        res = simulate_vicsek_flocking(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["initial_order_parameter"]), 0.3)
        self.assertGreater(float(res["late_mean_order_parameter"]), 0.9)
        self.assertLess(float(res["max_stride_error_m"]), 1e-12)
        self.assertAlmostEqual(float(res["number_density_m2"]), 7.5)
        for coordinate in (*res["x_m"], *res["y_m"]):
            self.assertTrue(0.0 <= coordinate < 4.0)
        self.assertEqual(res, simulate_vicsek_flocking(sample_count=5))
        self.assertNotEqual(res["heading_rad"], simulate_vicsek_flocking(seed=1)["heading_rad"])

    def test_vicsek_flocking_limits(self) -> None:
        # 全員が互いに見える・ノイズなし: 1 歩で完全に揃い、向きは初期の速度の和の向きのまま
        aligned = simulate_vicsek_flocking(
            duration_s=5.0, steps=5, interaction_radius_m=4.0, noise_width_rad=0.0, sample_count=3)
        self.assertAlmostEqual(float(aligned["order_parameter"]), 1.0, places=12)
        self.assertAlmostEqual(
            float(aligned["mean_heading_rad"]), float(aligned["initial_mean_heading_rad"]), places=9)
        # 誰も見えない・ノイズなし: 向きは変わらない
        frozen = simulate_vicsek_flocking(
            duration_s=10.0, steps=10, box_length_m=40.0, interaction_radius_m=1e-6, noise_width_rad=0.0)
        self.assertAlmostEqual(
            float(frozen["order_parameter"]), float(frozen["initial_order_parameter"]), places=12)
        # 誰も見えない・ノイズ最大: 無秩序。N 個の独立な単位ベクトルの平均の長さは sqrt(pi) / (2 sqrt(N))
        for count in (100, 400):
            with self.subTest(particle_count=count):
                disordered = simulate_vicsek_flocking(
                    duration_s=40.0, steps=40, particle_count=count, box_length_m=40.0,
                    interaction_radius_m=1e-6, noise_width_rad=2.0 * math.pi)
                expected = math.sqrt(math.pi) / (2.0 * math.sqrt(count))
                self.assertLess(abs(float(disordered["late_mean_order_parameter"]) - expected), 0.5 * expected)
        # 全員が互いに見える・ノイズあり: 各自の向きは共通の向き + 一様ノイズなので、
        # 揃い具合は 2 sin(eta/2) / eta（有限 N の rms は sqrt(s^2 + (1 - s^2) / N)）。SciSeqInfSuites の
        # vicsek_order_limits が同じ式を独立に持つ。
        for noise in (1.0, 3.0, 5.0):
            with self.subTest(noise_width_rad=noise):
                mixed = simulate_vicsek_flocking(
                    duration_s=60.0, steps=60, interaction_radius_m=4.0, noise_width_rad=noise)
                sinc = 2.0 * math.sin(0.5 * noise) / noise
                expected = math.sqrt(sinc * sinc + (1.0 - sinc * sinc) / 120.0)
                self.assertLess(abs(float(mixed["late_mean_order_parameter"]) - expected), 0.02)
        # ノイズを上げるほど揃いにくい
        ordered = [
            float(simulate_vicsek_flocking(noise_width_rad=noise, seed=1)["late_mean_order_parameter"])
            for noise in (0.0, 2.0, 4.0, 2.0 * math.pi)
        ]
        self.assertEqual(ordered, sorted(ordered, reverse=True))
        self.assertAlmostEqual(ordered[0], 1.0, places=6)
        # 時間が進まなければ何も変わらない
        still = simulate_vicsek_flocking(duration_s=0.0, steps=2, sample_count=3)["samples"]
        self.assertEqual([row["step"] for row in still], [0, 1, 2])
        physical = [
            {key: value for key, value in row.items() if key not in ("step", "rate")}
            for row in still
        ]
        self.assertEqual(physical, [physical[0]] * 3)

    def test_vicsek_flocking_negative_inputs_raise_value_error(self) -> None:
        for kwargs in (
            {"particle_count": 0}, {"box_length_m": 0.0}, {"interaction_radius_m": 0.0}, {"speed_m_s": -1.0},
            {"noise_width_rad": -0.1}, {"noise_width_rad": 7.0}, {"seed": -1}, {"speed_m_s": 3.0},
            {"duration_s": float("nan")}, {"steps": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_vicsek_flocking(**kwargs)

    def test_shared_rk4_models_zero_duration(self) -> None:
        for simulate in (
            simulate_brusselator, simulate_geostrophic_adjustment,
            simulate_langmuir_adsorption, simulate_hawk_dove_replicator,
            simulate_isostatic_rebound, simulate_ultracentrifuge_trajectory,
            simulate_joule_radiative, simulate_mutual_inductance_lc,
        ):
            with self.subTest(model=simulate.__name__):
                samples = simulate(duration_s=0.0, steps=2, sample_count=3)["samples"]
                self.assertEqual(len(samples), 3)
                self.assertEqual([row["step"] for row in samples], [0, 1, 2])
                physical = [
                    {key: value for key, value in row.items() if key not in ("step", "rate")}
                    for row in samples
                ]
                self.assertEqual(physical, [physical[0]] * 3)

    def test_shared_rk4_rejects_nonfinite_stage(self) -> None:
        with self.assertRaises(ValueError):
            simulate_brusselator(x0=1e100, y0=1e100, duration_s=1.0, steps=1)

    def test_batch15_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_ultracentrifuge_trajectory(r0_m=0.0)
        with self.assertRaises(ValueError):
            simulate_joule_radiative(emissivity=1.5)
        with self.assertRaises(ValueError):
            simulate_acid_base_titration(ka=0.0)
        with self.assertRaises(ValueError):
            simulate_hawk_dove_replicator(p0=1.2)
        with self.assertRaises(ValueError):
            simulate_isostatic_rebound(relaxation_tau_s=0.0)

    def test_nephron_urea_recycling_sim(self) -> None:
        res = simulate_nephron_urea_recycling(duration_min=300.0, steps=1500, sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_mass_balance_error"]), 1e-8)
        self.assertGreater(float(res["excreted_urea_mmol"]), 0.0)

    def test_cytokine_receptor_kinetics_sim(self) -> None:
        tight = simulate_cytokine_receptor_kinetics(k_off=0.2, sample_count=5)
        loose = simulate_cytokine_receptor_kinetics(k_off=1.0, sample_count=5)
        self.assertEqual(len(tight["samples"]), 5)
        self.assertLess(float(tight["max_receptor_bound_error"]), 1e-9)
        self.assertGreater(float(loose["free_cytokine"]), float(tight["free_cytokine"]))
        self.assertGreater(float(loose["cumulative_binding_events"]), 0.0)

    def test_two_compartment_pk_sim(self) -> None:
        res = simulate_two_compartment_pk(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_mass_balance_error"]), 1e-9)
        self.assertGreater(float(res["auc_mg_h"]), 0.0)

    def test_immune_cytokine_feedback_sim(self) -> None:
        res = simulate_immune_cytokine_feedback(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertGreater(float(res["cytokine"]), 0.0)
        self.assertGreaterEqual(float(res["peak_cytokine"]), float(res["cytokine"]))

    def test_capillary_oxygen_unload_sim(self) -> None:
        res = simulate_capillary_oxygen_unload(sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_o2_balance_error"]), 1e-10)
        self.assertLess(float(res["venous_po2_mmhg"]), 95.0)

    def test_organ_system_network_sim(self) -> None:
        res = simulate_organ_network(duration_min=240.0, steps=1200, sample_count=5)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(float(res["max_mass_balance_error"]), 1e-8)
        self.assertIn("kidney", res["organ_amounts"])
        self.assertIn("liver", res["organ_amounts"])
        self.assertIn("skin", res["organ_amounts"])
        self.assertIn("lung", res["organ_amounts"])

    def test_organ_network_perfusion_matches_closed_two_compartment_exchange(self) -> None:
        for flow, organ_volume, effective_volume in (
            (0.0, 2.0, 4.0),
            (0.6, 2.0, 4.0),
            (1.2, 2.0, 4.0),
            (0.6, 4.0, 8.0),
        ):
            with self.subTest(flow_l_per_min=flow, organ_volume_l=organ_volume):
                rates = perfusion_exchange_rates(
                    flow_l_per_min=flow, plasma_volume_l=3.0,
                    organ_volume_l=organ_volume, organ_to_plasma_partition=2.0,
                )
                result = simulate_organ_network(
                    duration_min=5.0, steps=500, plasma_initial_amount=6.0,
                    organs={"tissue": rates}, sample_count=6,
                )
                self.assertLess(result["max_mass_balance_error"], 1e-12)
                self.assertEqual(result["cleared_amount"], 0.0)
                equilibrium_tissue_amount = 6.0 * effective_volume / (3.0 + effective_volume)
                exchange_rate = flow * (1.0 / 3.0 + 1.0 / effective_volume)
                for row in result["samples"]:
                    expected_tissue_amount = -equilibrium_tissue_amount * math.expm1(
                        -exchange_rate * row["time_min"],
                    )
                    self.assertAlmostEqual(row["tissue_amount"], expected_tissue_amount, places=9)
                    self.assertAlmostEqual(row["plasma_amount"], 6.0 - expected_tissue_amount, places=9)

    def test_perfusion_exchange_rates_reject_invalid_parameters(self) -> None:
        baseline = {
            "flow_l_per_min": 1.0, "plasma_volume_l": 3.0,
            "organ_volume_l": 2.0, "organ_to_plasma_partition": 2.0,
        }
        for name, value in (
            ("flow_l_per_min", -1.0),
            ("plasma_volume_l", 0.0),
            ("organ_volume_l", float("inf")),
            ("organ_to_plasma_partition", 0.0),
            ("organ_to_plasma_partition", 1e308),
        ):
            with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                perfusion_exchange_rates(**(baseline | {name: value}))

    def test_batch16_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_nephron_urea_recycling(reabsorption_fraction=1.0)
        with self.assertRaises(ValueError):
            simulate_cytokine_receptor_kinetics(cr0=12.0, r_total=10.0)
        with self.assertRaises(ValueError):
            simulate_two_compartment_pk(ke_per_h=0.0)
        with self.assertRaises(ValueError):
            simulate_immune_cytokine_feedback(k_half=0.0)
        with self.assertRaises(ValueError):
            simulate_capillary_oxygen_unload(unload_rate_ml_per_dl_s=100.0)
        with self.assertRaises(ValueError):
            simulate_organ_network(organs={})

    def test_generalized_invariant_missing_zero_drift_and_invalid_are_distinct(self):
        from fluidlib.generalized_exam_suite import run_generalized_rk4, run_generalized_verlet

        common = dict(duration_s=1.0, steps=4, initial_state=(2.0,),
                      rhs=lambda _t, _s: (0.0,), state_names=("value",))
        for count in (0, 2):
            self.assertIsNone(run_generalized_rk4(**common, sample_count=count)["max_invariant_error"])
            self.assertEqual(run_generalized_rk4(**common, sample_count=count,
                                                 invariant_fn=lambda _t, s: s[0])["max_invariant_error"], 0.0)
        drift = run_generalized_rk4(**(common | {"rhs": lambda _t, _s: (1.0,)}),
                                    invariant_fn=lambda _t, s: s[0])
        self.assertAlmostEqual(drift["max_invariant_error"], 1.0)
        for invalid in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                run_generalized_rk4(**common, invariant_fn=lambda _t, _s: invalid)
            with self.assertRaises(ValueError):
                run_generalized_rk4(**common, invariant_fn=lambda t, s: invalid if t > 0 else s[0])
            with self.assertRaises(ValueError):
                run_generalized_verlet(duration_s=1, steps=4, q0=(0.0,), v0=(1.0,),
                                       accel_fn=lambda q: (0.0,), q_names=("q",), v_names=("v",),
                                       energy_fn=lambda q, v: invalid if q[0] > 0 else 0.5)

    def test_solubility_rejects_a_step_that_makes_concentration_negative(self) -> None:
        model = "solubility_precipitation_kinetics"
        settings = {"duration_s": 1.0, "k_precip": 10_000.0, "s0_mol_l": 0.001}
        with self.assertRaisesRegex(ValueError, "negative dissolved concentration"):
            simulate_exam_system(model, steps=1, **settings)
        stable = simulate_exam_system(model, steps=1000, sample_count=8, **settings)
        self.assertGreater(stable["dissolved_mol_l"], 0.0)
        self.assertLess(stable["dissolved_mol_l"], settings["s0_mol_l"])
        self.assertTrue(all(row["dissolved_mol_l"] >= 0.0 for row in stable["samples"]))

    def test_generalized_exam_sim_catalog(self) -> None:
        # Exact total is base (81) + each wave module's EXAM_SIMS, asserted in
        # the wave tests; asserting the total here made every wave edit this
        # line and conflict with parallel waves.
        self.assertEqual(len(BASE_EXAM_SIM_CATALOG), 81)
        self.assertGreaterEqual(len(EXAM_SIM_CATALOG), len(BASE_EXAM_SIM_CATALOG))
        self.assertTrue(set(BASE_EXAM_SIM_CATALOG) <= set(EXAM_SIM_CATALOG))
        for sys_id in EXAM_SIM_CATALOG:
            with self.subTest(system_id=sys_id):
                res = simulate_exam_system(sys_id, sample_count=4)
                self.assertEqual(len(res["samples"]), 4)
                no_invariant = {"mutation_selection_dynamics", "wheatstone_bridge_transient",
                                "repressilator_network", "friedmann_flat_cosmos",
                                "solubility_precipitation_kinetics", "ross_macdonald_sim",
                                "two_layer_greenhouse_relaxation", "fitzhugh_nagumo_sim"}
                if sys_id in no_invariant:
                    self.assertIsNone(res["max_invariant_error"])
                elif "max_invariant_error" in res:
                    self.assertIsNotNone(res["max_invariant_error"])
                for key, err in res.items():
                    if key.startswith("max_") and "error" in key and err is not None:
                        self.assertTrue(math.isfinite(err), key)

        atwood = simulate_exam_system("atwood_incline_motion", sample_count=4)
        self.assertLess(float(atwood["max_energy_error"]), 1e-10)
        chain = simulate_exam_system("coupled_three_mass_chain", sample_count=4)
        self.assertLess(float(chain["max_energy_error"]), 5e-3)
        adiab = simulate_exam_system("carnot_adiabatic_expansion", sample_count=4)
        self.assertLess(float(adiab["max_invariant_error"]), 1e-7)
        ray = simulate_exam_system("seismic_ray_layered_medium", sample_count=4)
        self.assertLess(float(ray["max_invariant_error"]), 1e-10)
        selector = simulate_exam_system("charged_particle_selector", sample_count=4)
        self.assertAlmostEqual(float(selector["y_m"]), 0.0, places=9)

        coll = simulate_exam_system("two_body_collision_1d", restitution=1.0, sample_count=4)
        self.assertTrue(coll["collided"])
        self.assertLess(float(coll["max_momentum_error"]), 1e-12)
        self.assertLess(abs(float(coll["ke_loss_j"])), 1e-10)

        wheat = simulate_exam_system("wheatstone_bridge_transient", sample_count=4)
        self.assertAlmostEqual(float(wheat["bridge_current_a"]), 0.0, places=12)

        bohr = simulate_exam_system("bohr_radiative_cascade", sample_count=4)
        self.assertLess(float(bohr["max_invariant_error"]), 1e-10)
        self.assertGreater(float(bohr["p_n1"]), 0.9)

        otto = simulate_exam_system("ideal_gas_otto_cycle", sample_count=4)
        self.assertAlmostEqual(
            float(otto["thermal_efficiency"]),
            1.0 - 8.0 ** (-0.4),
            places=3,
        )
        self.assertLess(float(otto["cycle_energy_balance_error_j"]), 0.1)

        cyc = simulate_exam_system("helical_cyclotron_3d", sample_count=4)
        self.assertLess(
            float(cyc["max_invariant_error"]) / (0.5 * (1.0e5**2 + 5.0e4**2)),
            1e-9,
        )
        faraday = simulate_exam_system("faraday_electrolysis_pulse", sample_count=4)
        self.assertLess(float(faraday["max_invariant_error"]), 1e-10)
        clausius = simulate_exam_system("clausius_clapeyron_heating", sample_count=4)
        self.assertLess(float(clausius["max_invariant_error"]), 1e-10)
        dna = simulate_exam_system("dna_thermal_denaturation", sample_count=4)
        self.assertLess(float(dna["ds_fraction"]), 0.5)
        foehn = simulate_exam_system("moist_adiabatic_foehn", sample_count=4)
        self.assertGreater(float(foehn["foehn_warming_c"]), 0.0)

        rlc = simulate_exam_system("ac_rlc_resonance", sample_count=4)
        self.assertLess(float(rlc["max_invariant_error"]), 1e-4)
        rel = simulate_exam_system("relativistic_constant_force", sample_count=4)
        self.assertLess(abs(float(rel["max_invariant_error"])), 1e-8)
        ostwald = simulate_exam_system("ostwald_dilution_sweep", sample_count=4)
        self.assertLess(float(ostwald["max_solute_moles_error"]), 1e-12)
        ghk = simulate_exam_system("ghk_membrane_relaxation", sample_count=4)
        self.assertLess(float(ghk["max_invariant_error"]), 1e-10)
        cosmos = simulate_exam_system("friedmann_flat_cosmos", sample_count=4)
        self.assertGreater(float(cosmos["scale_factor"]), 0.5)

        roll = simulate_exam_system("rigid_body_rolling_energy", sample_count=4)
        self.assertLess(float(roll["max_energy_error"]), 1e-10)
        film = simulate_exam_system("thin_film_wavelength_sweep", sample_count=4)
        self.assertLess(float(film["max_conservation_error"]), 1e-12)
        mwc = simulate_exam_system("mwc_allosteric_titration", sample_count=4)
        self.assertLess(float(mwc["max_state_conservation_error"]), 1e-12)
        ross = simulate_exam_system("ross_macdonald_sim", sample_count=4)
        self.assertGreater(float(ross["host_infected"]), 0.05)
        gh_sim = simulate_exam_system("two_layer_greenhouse_relaxation", sample_count=4)
        self.assertGreater(float(gh_sim["surface_temp_k"]), float(gh_sim["upper_atm_temp_k"]))

        well = simulate_exam_system("infinite_well_probability_sweep", sample_count=4)
        self.assertLess(float(well["max_norm_error"]), 1e-6)
        rc_lp = simulate_exam_system("rc_lowpass_transient", sample_count=4)
        self.assertLess(float(rc_lp["max_invariant_error"]), 1e-7)
        buf = simulate_exam_system("buffer_perturbation_sweep", sample_count=4)
        self.assertLess(float(buf["max_charge_residual"]), 1e-12)
        cable = simulate_exam_system("neural_cable_1d_diffusion", sample_count=4)
        self.assertLessEqual(float(cable["cfl_factor"]), 1.0)
        self.assertGreater(float(cable["mid_voltage_mv"]), 0.0)
        sat_pk = simulate_exam_system("saturable_pk_sim", sample_count=4)
        self.assertLess(float(sat_pk["max_invariant_error"]), 1e-8)
        ekman = simulate_exam_system("ekman_depth_spiral", sample_count=4)
        self.assertGreater(float(ekman["mass_transport_x_kg_m_s"]), 0.0)

        planck = simulate_exam_system("planck_spectrum_sweep", sample_count=4)
        self.assertGreater(float(planck["relative_band_fraction"]), 0.99)
        torr = simulate_exam_system("torricelli_tank_drain", sample_count=4)
        self.assertLess(float(torr["max_invariant_error"]), 1e-8)
        gas_d = simulate_exam_system("gas_dissociation_kinetics", sample_count=4)
        self.assertLess(float(gas_d["max_invariant_error"]), 1e-12)
        enz = simulate_exam_system("generalized_enzyme_inhibition_sim", sample_count=4)
        self.assertLess(float(enz["max_invariant_error"]), 1e-10)
        morph = simulate_exam_system("morphogen_gradient_1d", sample_count=4)
        self.assertLessEqual(float(morph["cfl_factor"]), 1.0)
        self.assertGreater(float(morph["mid_conc_nm"]), 0.0)
        geo = simulate_exam_system("crustal_geotherm_1d", sample_count=4)
        self.assertLessEqual(float(geo["cfl_factor"]), 1.0)
        self.assertGreater(float(geo["mid_temp_k"]), 288.0)
        couette = simulate_exam_system("couette_viscous_1d", sample_count=4)
        self.assertLessEqual(float(couette["cfl_factor"]), 1.0)
        self.assertGreater(float(couette["mid_speed_mps"]), 0.0)
        self.assertLess(float(couette["mid_speed_mps"]), 1.0)
        grating = simulate_exam_system("diffraction_grating_sweep", sample_count=4)
        self.assertAlmostEqual(float(grating["peak_intensity"]), 1.0, places=9)
        vib = simulate_exam_system("diatomic_bond_verlet", sample_count=4)
        self.assertLess(float(vib["max_energy_error"]), 1e-3)
        pk = simulate_exam_system("repeated_dosing_pk_sim", sample_count=4)
        self.assertLess(float(pk["max_mass_balance_error"]), 1e-8)
        self.assertGreater(float(pk["total_dosed_mg"]), 100.0)
        wf = simulate_exam_system("wright_fisher_drift_sim", sample_count=4)
        self.assertLess(float(wf["max_conservation_error"]), 1e-12)
        self.assertLess(float(wf["expected_heterozygosity"]), 0.5)
        tidal = simulate_exam_system("tidal_potential_gradient_sweep", sample_count=4)
        self.assertGreater(float(tidal["rigid_roche_limit_m"]), 0.0)
        self.assertGreater(float(tidal["final_tidal_ratio"]), 0.0)
        decay = simulate_exam_system("radioactive_decay_chain_sim", sample_count=4)
        self.assertLess(float(decay["max_invariant_error"]), 1e-9)
        self.assertGreater(float(decay["stable_n"]), 0.0)
        bragg = simulate_exam_system("bragg_reflection_sweep", sample_count=4)
        self.assertGreater(float(bragg["peak_intensity"]), 0.5)
        donnan = simulate_exam_system("donnan_equilibration_sim", sample_count=4)
        self.assertLess(float(donnan["max_invariant_error"]), 1e-12)
        self.assertGreater(float(donnan["na_side1_m"]), float(donnan["cl_side1_m"]))
        lv = simulate_exam_system("lotka_volterra_competition_sim", sample_count=4)
        self.assertGreater(float(lv["n1"]), 10.0)
        self.assertGreater(float(lv["n2"]), 15.0)
        jc = simulate_exam_system("jukes_cantor_substitution_sim", sample_count=4)
        self.assertLess(float(jc["max_invariant_error"]), 1e-12)
        self.assertGreater(float(jc["p_diff"]), 0.0)
        rail = simulate_exam_system("magnetic_rail_braking_sim", sample_count=4)
        self.assertLess(float(rail["max_invariant_error"]), 1e-9)
        self.assertGreater(float(rail["joule_heat_j"]), 0.0)
        damped = simulate_exam_system("damped_harmonic_oscillator_sim", sample_count=4)
        self.assertLess(float(damped["max_invariant_error"]), 1e-9)
        self.assertGreater(float(damped["dissipated_energy_j"]), 0.0)
        sb = simulate_exam_system("stefan_boltzmann_cooling_sim", sample_count=4)
        self.assertLess(float(sb["max_invariant_error"]), 1e-9)
        self.assertLess(float(sb["temp_k"]), 1000.0)
        dop = simulate_exam_system("doppler_wavefront_sweep", sample_count=4)
        self.assertGreater(float(dop["final_observed_freq_hz"]), 440.0)
        chemo = simulate_exam_system("chemostat_monod_sim", sample_count=4)
        self.assertLess(float(chemo["max_invariant_error"]), 1e-10)
        self.assertGreater(float(chemo["biomass_g_l"]), 0.1)
        pcr = simulate_exam_system("pcr_amplification_sim", sample_count=4)
        self.assertLess(float(pcr["max_conservation_error"]) / 1.0e11, 1e-12)
        self.assertGreater(float(pcr["final_copies"]), 1.0e8)
        atm = simulate_exam_system("hydrostatic_atmosphere_profile", sample_count=4)
        self.assertLess(float(atm["max_relative_profile_error"]), 1e-10)
        self.assertLess(float(atm["pressure_pa"]), 101325.0)
        fresnel = simulate_exam_system("fresnel_incidence_sweep", sample_count=4)
        self.assertLess(float(fresnel["min_reflectance_p"]), 1e-3)
        venturi = simulate_exam_system("venturi_pressure_profile", sample_count=4)
        self.assertLess(float(venturi["max_conservation_error"]), 1e-10)
        self.assertLess(float(venturi["min_pressure_pa"]), 101325.0)
        muon = simulate_exam_system("relativistic_muon_flux_sim", sample_count=4)
        self.assertLess(float(muon["max_invariant_error"]), 1e-10)
        self.assertGreater(float(muon["surviving_flux"]), 100.0)
        bv = simulate_exam_system("butler_volmer_overpotential_sweep", sample_count=4)
        self.assertGreater(float(bv["final_net_current_a_m2"]), 0.0)
        dogma = simulate_exam_system("central_dogma_expression_sim", sample_count=4)
        self.assertLess(float(dogma["max_invariant_error"]), 1e-10)
        self.assertGreater(float(dogma["protein_count"]), 1000.0)
        omori = simulate_exam_system("seismic_ps_travel_sweep", sample_count=4)
        self.assertGreater(float(omori["final_ps_lag_s"]), 10.0)
        pipe = simulate_exam_system("acoustic_pipe_mode_sweep", sample_count=4)
        self.assertAlmostEqual(float(pipe["peak_envelope"]), 1.0, places=6)
        skin = simulate_exam_system("em_skin_attenuation_profile", sample_count=4)
        self.assertLess(float(skin["max_conservation_error"]), 1e-12)
        self.assertLess(float(skin["final_amplitude"]), 0.01)
        qbt = simulate_exam_system("quantum_tunneling_energy_sweep", sample_count=4)
        self.assertLess(float(qbt["max_conservation_error"]), 1e-12)
        self.assertGreater(float(qbt["final_transmission_prob"]), 0.05)
        collig = simulate_exam_system("colligative_molality_sweep", sample_count=4)
        self.assertGreater(float(collig["final_freezing_depression_k"]), 5.0)
        self.assertLess(float(collig["final_vapor_pressure_pa"]), 3169.0)
        cyto = simulate_exam_system("cytokine_receptor_binding_sim", sample_count=4)
        self.assertLess(float(cyto["max_invariant_error"]), 1e-10)
        self.assertGreater(float(cyto["internalized_ligand_nm"]), 0.0)
        allee = simulate_exam_system("allee_population_sim", sample_count=4)
        self.assertEqual(float(allee["persisted"]), 1.0)
        self.assertGreater(float(allee["final_population"]), 200.0)
        motor = simulate_exam_system("dc_motor_spinup_sim", sample_count=4)
        self.assertLess(float(motor["max_invariant_error"]), 1e-8)
        self.assertGreater(float(motor["angular_speed_rad_s"]), 0.0)
        fp = simulate_exam_system("fabry_perot_phase_sweep", sample_count=4)
        self.assertLess(float(fp["max_conservation_error"]), 1e-12)
        self.assertGreater(float(fp["peak_transmission"]), 0.99)
        vh = simulate_exam_system("vant_hoff_temperature_sweep", sample_count=4)
        self.assertGreater(float(vh["final_k_eq"]), 0.0)
        gmap = simulate_exam_system("genetic_map_distance_sweep", sample_count=4)
        self.assertLess(float(gmap["max_profile_error"]), 1e-9)
        self.assertLess(float(gmap["final_recomb_fraction"]), 0.5)
        alv = simulate_exam_system("alveolar_capillary_o2_sim", sample_count=4)
        self.assertLess(float(alv["max_invariant_error"]), 1e-10)
        self.assertGreater(float(alv["capillary_po2_mmhg"]), 90.0)
        hohm = simulate_exam_system("hohmann_transfer_verlet", sample_count=4)
        self.assertLess(float(hohm["max_energy_error"]) / 1.0e7, 1e-4)
        self.assertLess(float(hohm["x_m"]), 0.0)

        conv = verify_step_halving_convergence(
            "banked_curve_motion",
            "x_m",
            base_steps=100,
            duration_s=5.0,
        )
        self.assertGreater(float(conv["error_ratio"]), 3.5)

        with self.assertRaises(ValueError):
            simulate_exam_system("unknown_system")
        with self.assertRaises(ValueError):
            simulate_exam_system("seismic_ray_layered_medium", takeoff_angle_deg=95.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("two_body_collision_1d", x1_0_m=3.0, x2_0_m=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("dna_thermal_denaturation", delta_h_j_per_mol=100.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("friedmann_flat_cosmos", omega_m=1.2)
        with self.assertRaises(ValueError):
            simulate_exam_system("two_layer_greenhouse_relaxation", emissivity=1.5)
        with self.assertRaises(ValueError):
            simulate_exam_system("ekman_depth_spiral", latitude_deg=0.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("torricelli_tank_drain", orifice_area_m2=2.0, tank_area_m2=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("couette_viscous_1d", duration_s=1.0, steps=10)
        with self.assertRaises(ValueError):
            simulate_exam_system("wright_fisher_drift_sim", h0=1.2)
        with self.assertRaises(ValueError):
            simulate_exam_system("bragg_reflection_sweep", duration_s=2.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("magnetic_rail_braking_sim", incline_deg=95.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("doppler_wavefront_sweep", duration_s=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("hydrostatic_atmosphere_profile", duration_s=50000.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("relativistic_muon_flux_sim", beta=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("seismic_ps_travel_sweep", vp_mps=3000.0, vs_mps=3700.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("quantum_tunneling_energy_sweep", duration_s=5.5)
        with self.assertRaises(ValueError):
            simulate_exam_system("allee_population_sim", allee_threshold_a=1200.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("fabry_perot_phase_sweep", reflectivity=1.0)
        with self.assertRaises(ValueError):
            simulate_exam_system("hohmann_transfer_verlet", r1_m=7.0e6, r2_m=7.0e6)


class TorricelliDrainTests(unittest.TestCase):
    def test_drain_rejects_negative_height_even_with_exact_volume_balance(self):
        with self.assertRaisesRegex(ValueError, "negative water height"):
            simulate_exam_system("torricelli_tank_drain", duration_s=60.0, steps=1)

    def test_drain_resolved_samples_match_the_analytic_height_and_volume(self):
        area, orifice, initial, gravity = 2.0, 0.01, 2.0, 9.80665
        result = simulate_exam_system(
            "torricelli_tank_drain", duration_s=60.0, steps=1200, sample_count=9,
            tank_area_m2=area, orifice_area_m2=orifice, initial_height_m=initial, gravity_mps2=gravity,
        )
        self.assertEqual(len(result["samples"]), 9)
        dry_time = area / orifice * math.sqrt(2.0 * initial / gravity)
        for row in result["samples"]:
            expected_height = initial * (1.0 - row["time_s"] / dry_time) ** 2
            self.assertAlmostEqual(row["height_m"], expected_height, places=8)
            self.assertAlmostEqual(row["drained_volume_m3"], area * (initial - expected_height), places=8)
        self.assertLess(result["max_invariant_error"], 1e-10)

    def test_empty_tank_remains_empty(self):
        result = simulate_exam_system("torricelli_tank_drain", duration_s=60.0, steps=1, initial_height_m=0.0)
        self.assertEqual(result["height_m"], 0.0)
        self.assertEqual(result["drained_volume_m3"], 0.0)



class FabryPerotSweepTests(unittest.TestCase):
    def test_oblique_period_and_conservation(self):
        for angle in (0.0, 30.0, 60.0):
            for reflectivity in (0.0, 0.1, 0.2, 0.9):
                with self.subTest(angle=angle, reflectivity=reflectivity):
                    wavelength, index = 5e-7, 1.5
                    period = wavelength / (2 * index * math.cos(math.radians(angle)))
                    result = simulate_exam_system(
                        "fabry_perot_phase_sweep", duration_s=2 * period,
                        steps=16, sample_count=17, d0_m=4 * period,
                        refractive_index=index, wavelength_m=wavelength,
                        reflectivity=reflectivity, incidence_deg=angle,
                    )
                    rows = result["samples"]
                    self.assertEqual(len(rows), 17)
                    for i, row in enumerate(rows):
                        self.assertAlmostEqual(row["cavity_spacing_m"] / period, 4 + i / 8, places=12)
                        self.assertAlmostEqual(row["transmission"] + row["reflectance"], 1.0, places=12)
                        self.assertGreaterEqual(row["transmission"], 0.0)
                        self.assertLessEqual(row["transmission"], 1.0)
                    for i in (0, 8, 16):
                        self.assertAlmostEqual(rows[i]["transmission"], 1.0, places=12)
                    for i in (4, 12):
                        self.assertAlmostEqual(rows[i]["transmission"], ((1 - reflectivity) / (1 + reflectivity)) ** 2, places=12)
                    self.assertLessEqual(result["max_conservation_error"], 1e-12)

    def test_invalid_reflectivity_and_internal_angle(self):
        for options in (
            {"reflectivity": -0.1}, {"reflectivity": 1.0},
            {"reflectivity": float("nan")}, {"reflectivity": True},
            {"incidence_deg": -1.0}, {"incidence_deg": 90.0},
            {"incidence_deg": float("inf")}, {"incidence_deg": True},
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                simulate_exam_system("fabry_perot_phase_sweep", **options)


class LapicqueCyclotronWaveSimTests(unittest.TestCase):
    def test_lapicque_short_pulse_and_explicit_zero(self):
        system = "lapicque_membrane_excitation_sim"
        short = simulate_exam_system(system, duration_s=1e-20, steps=1)
        self.assertTrue(math.isclose(short["stim_current_a"] * 1e-20, 5e-12, rel_tol=1e-14))
        self.assertTrue(math.isclose(short["depolarization_v"], 0.05, rel_tol=1e-14))
        zero = simulate_exam_system(
            system, duration_s=1e-40, membrane_tau_s=1e300, steps=1, stim_current_a=0.0)
        self.assertEqual(zero["depolarization_v"], 0.0)
        self.assertEqual(zero["stim_current_a"], 0.0)
        with self.assertRaisesRegex(ValueError, "pulse duration is too small"):
            simulate_exam_system(system, duration_s=1e-40, membrane_tau_s=1e300, steps=1)

    def test_lapicque_rejects_coarse_step_even_if_charge_would_balance(self):
        system = "lapicque_membrane_excitation_sim"
        params = {"duration_s": 0.02, "stim_current_a": 1e-9}
        with self.assertRaisesRegex(ValueError, "increase steps"):
            simulate_exam_system(system, **params, steps=1)
        fine = simulate_exam_system(system, **params, steps=200)
        self.assertTrue(0.0 <= fine["depolarization_v"] <= 0.05)
        self.assertAlmostEqual(fine["depolarization_v"], 0.05 * (1.0 - math.exp(-4.0)), places=10)
        self.assertLess(fine["max_invariant_error"], 1e-18)

    def test_wave_sims_accuracy_and_samples(self):
        lap = simulate_exam_system("lapicque_membrane_excitation_sim", sample_count=5)
        self.assertEqual(len(lap["samples"]), 5)
        self.assertEqual(lap["reached_threshold"], 1.0)
        self.assertLess(lap["max_invariant_error"], 1e-18)

        mos = simulate_exam_system("moseley_atomic_number_sweep", sample_count=4)
        self.assertEqual(len(mos["samples"]), 4)
        self.assertLess(mos["max_linearity_error"], 1e-6)

        otto = simulate_exam_system("otto_compression_sweep", sample_count=4)
        self.assertEqual(len(otto["samples"]), 4)
        self.assertLess(otto["max_energy_balance_error"], 1e-9)

        msb = simulate_exam_system("mutation_selection_sim", steps=300, sample_count=5)
        self.assertEqual(len(msb["samples"]), 5)
        self.assertLess(abs(msb["final_allele_q"] - msb["equilibrium_q"]), 5e-3)

        thiem = simulate_exam_system("thiem_radial_drawdown_sweep", sample_count=4)
        self.assertEqual(len(thiem["samples"]), 4)
        self.assertLess(thiem["max_flux_error"], 1e-12)

        cyc = simulate_exam_system("cyclotron_radiation_damping_sim", sample_count=4)
        self.assertEqual(len(cyc["samples"]), 4)
        self.assertLess(cyc["max_invariant_error"], 1e-24)

    def test_wave_sims_negative_inputs_raise_value_error(self):
        for sys_id, kwargs in (
            ("lapicque_membrane_excitation_sim", {"membrane_tau_s": 0.0}),
            ("moseley_atomic_number_sweep", {"z_min": 50, "duration_s": 40.0}),
            ("otto_compression_sweep", {"r_min": 0.5}),
            ("mutation_selection_sim", {"q0": 1.2}),
            ("thiem_radial_drawdown_sweep", {"duration_s": 0.1, "well_radius_m": 0.2}),
            ("cyclotron_radiation_damping_sim", {"speed_mps": 3.0e8}),
        ):
            with self.subTest(sys_id=sys_id, kwargs=kwargs), self.assertRaises(ValueError):
                simulate_exam_system(sys_id, **kwargs)


if __name__ == "__main__":
    unittest.main()
