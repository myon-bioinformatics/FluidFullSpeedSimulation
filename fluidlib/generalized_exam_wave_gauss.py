"""Generalized exam-science wave: gauss_sphere_radial_profile and 5 more systems.

One module per wave, auto-discovered by ``generalized_exam_suite`` via the
``generalized_exam_wave_`` prefix; adding a wave must not edit the suite,
the catalog, or the shared catalog test. ``EXAM_SIMS`` maps system_id to
the simulation function; duplicate system_ids fail at import time.
"""

import math
from typing import Any

from fluidlib.exam_science_common import EPSILON_0, E_CHARGE, K_BOLTZMANN, STANDARD_GRAVITY_MPS2

from fluidlib.generalized_exam_engine import run_generalized_rk4, run_generalized_verlet
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _sim_gauss_sphere_radial(duration_s: float = 0.3, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    q = validate_finite(params.get("total_charge_c", 1.0e-6), "total_charge_c")
    r_sph = validate_finite(params.get("sphere_radius_m", 0.1), "sphere_radius_m", positive=True)
    eps_r = validate_finite(params.get("relative_permittivity", 1.0), "relative_permittivity", positive=True)
    k_coul = 1.0 / (4.0 * math.pi * EPSILON_0)

    def e_at(r_val: float) -> float:
        if r_val <= r_sph:
            return (k_coul / eps_r) * (q * r_val) / (r_sph ** 3)
        return (k_coul * q) / (r_val * r_val)

    def v_exact(r_val: float) -> float:
        if r_val <= r_sph:
            return (k_coul * q / r_sph) * (1.0 + (1.0 / (2.0 * eps_r)) * (1.0 - (r_val / r_sph) ** 2))
        return (k_coul * q) / r_val

    v0 = v_exact(0.0)
    dr = r_max / n_steps
    v_cur = v0
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"radial_r_m": 0.0, "electric_field_v_m": 0.0, "potential_v": v_cur})

    for step in range(1, n_steps + 1):
        r_prev = (step - 1) * dr
        v_cur = rk4_step(lambda r_val, _s: (-e_at(r_val),), r_prev, (v_cur,), dr)[0]
        r_next = step * dr
        max_err = max(max_err, abs(v_cur - v_exact(r_next)) / max(1.0, abs(v0)))
        if step in sample_idx:
            samples.append({"radial_r_m": r_next, "electric_field_v_m": e_at(r_next), "potential_v": v_cur})

    return {
        "potential_v": v_cur,
        "max_relative_profile_error": max_err,
        "samples": samples,
    }


def _sim_coupled_pendulum_verlet(duration_s: float = 10.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("mass_kg", 0.5), "mass_kg", positive=True)
    l_m = validate_finite(params.get("length_m", 1.0), "length_m", positive=True)
    k_c = validate_finite(params.get("coupling_k_n_per_m", 1.0), "coupling_k_n_per_m", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    th1_0 = validate_finite(params.get("theta1_0_rad", 0.1), "theta1_0_rad")
    th2_0 = validate_finite(params.get("theta2_0_rad", 0.0), "theta2_0_rad")
    omega_g = g / l_m
    omega_k = k_c / m
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(th1_0, th2_0),
        v0=(0.0, 0.0),
        accel_fn=lambda q: (
            -omega_g * q[0] - omega_k * (q[0] - q[1]),
            -omega_g * q[1] + omega_k * (q[0] - q[1]),
        ),
        q_names=("theta1_rad", "theta2_rad"),
        v_names=("omega1_rad_s", "omega2_rad_s"),
        energy_fn=lambda q, v: (
            0.5 * m * (l_m * l_m) * (v[0] * v[0] + v[1] * v[1])
            + 0.5 * m * g * l_m * (q[0] * q[0] + q[1] * q[1])
            + 0.5 * k_c * (l_m * (q[0] - q[1])) ** 2
        ),
        sample_count=sample_count,
    )


def _sim_marcus_driving_force_sweep(duration_s: float = 1.6, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_drive = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam = validate_finite(params.get("reorganization_ev", 0.8), "reorganization_ev", positive=True)
    k0 = validate_finite(params.get("prefactor_per_s", 1.0e12), "prefactor_per_s", positive=True)
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    e_kb_t = E_CHARGE / (K_BOLTZMANN * temp)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak_rate = 0.0
    last_rate = 0.0
    for step in range(n_steps + 1):
        drive = (max_drive * step) / n_steps
        dg_star = ((lam - drive) ** 2) / (4.0 * lam)
        rate = k0 * math.exp(-dg_star * e_kb_t)
        peak_rate = max(peak_rate, rate)
        last_rate = rate
        if step in sample_idx:
            samples.append({"driving_force_ev": drive, "rate_constant_per_s": rate})

    return {
        "peak_rate_constant_per_s": peak_rate,
        "final_rate_constant_per_s": last_rate,
        "samples": samples,
    }


def _sim_protein_folding_chevron(duration_s: float = 8.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_c = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    kf0 = validate_finite(params.get("kf0_per_s", 100.0), "kf0_per_s", positive=True)
    ku0 = validate_finite(params.get("ku0_per_s", 0.01), "ku0_per_s", positive=True)
    mf = validate_finite(params.get("mf_per_m", 1.5), "mf_per_m", positive=True)
    mu = validate_finite(params.get("mu_per_m", 0.8), "mu_per_m", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_k_obs = float("inf")
    folded = 1.0
    for step in range(n_steps + 1):
        conc = (max_c * step) / n_steps
        kf = kf0 * math.exp(-mf * conc)
        ku = ku0 * math.exp(mu * conc)
        k_obs = kf + ku
        folded = kf / k_obs
        min_k_obs = min(min_k_obs, k_obs)
        if step in sample_idx:
            samples.append({"denaturant_m": conc, "observed_rate_per_s": k_obs, "folded_fraction": folded})

    return {
        "min_observed_rate_per_s": min_k_obs,
        "final_folded_fraction": folded,
        "samples": samples,
    }


def _sim_renal_clearance_washout(duration_s: float = 120.0, steps: int = 240, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_dist = validate_finite(params.get("distribution_volume_ml", 14000.0), "distribution_volume_ml", positive=True)
    cl = validate_finite(params.get("clearance_ml_min", 120.0), "clearance_ml_min", nonnegative=True)
    c0 = validate_finite(params.get("initial_plasma_mg_ml", 0.1), "initial_plasma_mg_ml", nonnegative=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(c0, 0.0),
        rhs=lambda _t, y: (-(cl / v_dist) * y[0], cl * y[0]),
        state_names=("plasma_conc_mg_ml", "urine_solute_mg"),
        invariant_fn=lambda _t, y: v_dist * y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_mantle_rayleigh_sweep(duration_s: float = 3000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_dt = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    alpha = validate_finite(params.get("thermal_expansivity_per_k", 3.0e-5), "thermal_expansivity_per_k", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    depth = validate_finite(params.get("layer_depth_m", 2.9e6), "layer_depth_m", positive=True)
    kappa = validate_finite(params.get("thermal_diffusivity_m2_s", 1.0e-6), "thermal_diffusivity_m2_s", positive=True)
    nu = validate_finite(params.get("kinematic_viscosity_m2_s", 1.0e17), "kinematic_viscosity_m2_s", positive=True)
    ra_c = validate_finite(params.get("critical_rayleigh", 657.5), "critical_rayleigh", positive=True)
    prefactor = (alpha * g * (depth ** 3)) / (kappa * nu)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    ra = 0.0
    nusselt = 1.0
    for step in range(n_steps + 1):
        dt_k = (max_dt * step) / n_steps
        ra = prefactor * dt_k
        nusselt = (ra / ra_c) ** (1.0 / 3.0) if ra > ra_c else 1.0
        if step in sample_idx:
            samples.append({"delta_temp_k": dt_k, "rayleigh_number": ra, "nusselt_number": nusselt})

    return {
        "final_rayleigh_number": ra,
        "final_nusselt_number": nusselt,
        "samples": samples,
    }


EXAM_SIMS = {
    "gauss_sphere_radial_profile": _sim_gauss_sphere_radial,
    "coupled_pendulum_verlet": _sim_coupled_pendulum_verlet,
    "marcus_driving_force_sweep": _sim_marcus_driving_force_sweep,
    "protein_folding_chevron_sweep": _sim_protein_folding_chevron,
    "renal_clearance_washout_sim": _sim_renal_clearance_washout,
    "mantle_rayleigh_sweep": _sim_mantle_rayleigh_sweep,
}
