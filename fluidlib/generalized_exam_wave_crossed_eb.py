"""Generalized exam-science wave: crossed_eb_cycloid_sim and 5 more systems.

One module per wave, auto-discovered by ``generalized_exam_suite`` via the
``generalized_exam_wave_`` prefix; adding a wave must not edit the suite,
the catalog, or the shared catalog test. ``EXAM_SIMS`` maps system_id to
the simulation function; duplicate system_ids fail at import time.
"""

import math
from typing import Any

from fluidlib.exam_science_common import E_CHARGE, M_ELECTRON

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _sim_crossed_eb_cycloid(duration_s: float = 1.0e-7, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_y = validate_finite(params.get("e_field_v_m", 1000.0), "e_field_v_m", nonnegative=True)
    b_z = validate_finite(params.get("b_field_t", 0.01), "b_field_t", positive=True)
    q = validate_finite(params.get("charge_c", E_CHARGE), "charge_c", positive=True)
    m = validate_finite(params.get("mass_kg", M_ELECTRON), "mass_kg", positive=True)
    qm = q / m
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            y[2],
            y[3],
            qm * (y[3] * b_z),
            qm * (e_y - y[2] * b_z),
        ),
        state_names=("x_m", "y_m", "vx_mps", "vy_mps"),
        invariant_fn=lambda _t, y: 0.5 * m * (y[2] * y[2] + y[3] * y[3]) - q * e_y * y[1],
        sample_count=sample_count,
    )


def _sim_relativistic_doppler_sweep(duration_s: float = 180.0, steps: int = 180, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_deg = validate_finite(duration_s, "duration_s", positive=True)
    if max_deg > 180.0:
        raise ValueError("duration_s (max angle deg) must be <= 180.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    f0 = validate_finite(params.get("rest_freq_hz", 5.0e14), "rest_freq_hz", positive=True)
    beta = validate_finite(params.get("beta", 0.6), "beta", nonnegative=True)
    if beta >= 1.0:
        raise ValueError("beta must be < 1.0")
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    f_obs = f0
    z_shift = 0.0
    for step in range(n_steps + 1):
        ang_deg = (max_deg * step) / n_steps
        f_obs = f0 / (gamma * (1.0 - beta * math.cos(math.radians(ang_deg))))
        z_shift = (f0 / f_obs) - 1.0
        if step in sample_idx:
            samples.append({"angle_deg": ang_deg, "observed_freq_hz": f_obs, "redshift_z": z_shift})

    return {
        "final_observed_freq_hz": f_obs,
        "final_redshift_z": z_shift,
        "samples": samples,
    }


def _sim_debye_huckel_ionic_sweep(duration_s: float = 0.05, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_m = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    z_p = validate_positive_int(params.get("cation_charge", 1), "cation_charge")
    z_m = validate_positive_int(params.get("anion_charge", 1), "anion_charge")
    nu_p = validate_positive_int(params.get("nu_cation", 1), "nu_cation")
    nu_m = validate_positive_int(params.get("nu_anion", 1), "nu_anion")
    a_dh = validate_finite(params.get("debye_a", 0.509), "debye_a", positive=True)
    i_factor = 0.5 * (nu_p * z_p * z_p + nu_m * z_m * z_m)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    gamma_pm = 1.0
    ionic_strength = 0.0
    for step in range(n_steps + 1):
        m = (max_m * step) / n_steps
        ionic_strength = i_factor * m
        gamma_pm = 10.0 ** (-a_dh * z_p * z_m * math.sqrt(ionic_strength))
        if step in sample_idx:
            samples.append({"molality_mol_kg": m, "ionic_strength_mol_kg": ionic_strength, "mean_activity_coeff": gamma_pm})

    return {
        "final_ionic_strength_mol_kg": ionic_strength,
        "final_mean_activity_coeff": gamma_pm,
        "samples": samples,
    }


def _sim_ion_channel_voltage_sweep(duration_s: float = 160.0, steps: int = 160, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    v_min = validate_finite(params.get("v_min_mv", -100.0), "v_min_mv")
    v_half = validate_finite(params.get("half_activation_mv", -30.0), "half_activation_mv")
    k_slope = validate_finite(params.get("slope_factor_mv", 8.0), "slope_factor_mv", positive=True)
    g_max = validate_finite(params.get("max_conductance_ns", 20.0), "max_conductance_ns", nonnegative=True)
    e_rev = validate_finite(params.get("reversal_potential_mv", 60.0), "reversal_potential_mv")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    p_open = 0.0
    i_cur = 0.0
    for step in range(n_steps + 1):
        v_m = v_min + (v_span * step) / n_steps
        p_open = 1.0 / (1.0 + math.exp(-(v_m - v_half) / k_slope))
        i_cur = g_max * p_open * (v_m - e_rev)
        if step in sample_idx:
            samples.append({"membrane_voltage_mv": v_m, "open_probability": p_open, "channel_current_pa": i_cur})

    return {
        "final_open_probability": p_open,
        "final_channel_current_pa": i_cur,
        "samples": samples,
    }


def _sim_davenport_co2_titration(duration_s: float = 60.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    pco2_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    pco2_min = validate_finite(params.get("pco2_min_mmhg", 20.0), "pco2_min_mmhg", positive=True)
    hco3_0 = validate_finite(params.get("hco3_ref_meq_l", 24.0), "hco3_ref_meq_l", positive=True)
    ph_0 = validate_finite(params.get("ph_ref", 7.4), "ph_ref", positive=True)
    beta_buf = validate_finite(params.get("buffer_slope_meq_l_ph", -21.5), "buffer_slope_meq_l_ph")
    if beta_buf > 0.0:
        raise ValueError("buffer_slope_meq_l_ph must be <= 0.0")
    alpha = 0.0306
    pka = 6.1

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    ph = ph_0
    hco3 = hco3_0
    for step in range(n_steps + 1):
        pco2 = pco2_min + (pco2_span * step) / n_steps
        lo, hi = 6.0, 8.5
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            lhs = hco3_0 + beta_buf * (mid - ph_0)
            rhs = alpha * pco2 * (10.0 ** (mid - pka))
            if lhs > rhs:
                lo = mid
            else:
                hi = mid
        ph = 0.5 * (lo + hi)
        hco3 = hco3_0 + beta_buf * (ph - ph_0)
        if step in sample_idx:
            samples.append({"pco2_mmhg": pco2, "ph": ph, "hco3_meq_l": hco3})

    return {
        "final_ph": ph,
        "final_hco3_meq_l": hco3,
        "samples": samples,
    }


def _sim_lithosphere_age_cooling(duration_s: float = 100.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    age_max = validate_finite(duration_s, "duration_s", positive=True)
    age_min = validate_finite(params.get("age_min_myr", 1.0), "age_min_myr", positive=True)
    if age_min >= age_max:
        raise ValueError("age_min_myr must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    t_m = validate_finite(params.get("mantle_temp_k", 1600.0), "mantle_temp_k", positive=True)
    t_0 = validate_finite(params.get("surface_temp_k", 275.0), "surface_temp_k", positive=True)
    if t_m <= t_0:
        raise ValueError("mantle_temp_k must be > surface_temp_k")
    k_th = validate_finite(params.get("conductivity_w_m_k", 3.1), "conductivity_w_m_k", positive=True)
    kappa = validate_finite(params.get("diffusivity_m2_s", 1.0e-6), "diffusivity_m2_s", positive=True)
    alpha = validate_finite(params.get("thermal_expansivity_per_k", 3.0e-5), "thermal_expansivity_per_k", positive=True)
    rho_m = validate_finite(params.get("mantle_density_kg_m3", 3300.0), "mantle_density_kg_m3", positive=True)
    rho_w = validate_finite(params.get("water_density_kg_m3", 1030.0), "water_density_kg_m3", nonnegative=True)
    d_ridge = validate_finite(params.get("ridge_depth_m", 2500.0), "ridge_depth_m", nonnegative=True)

    dt = t_m - t_0
    sec_per_myr = 1.0e6 * 365.25 * 86400.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    q_surf = 0.0
    depth_m = d_ridge
    for step in range(n_steps + 1):
        age = age_min + ((age_max - age_min) * step) / n_steps
        t_sec = age * sec_per_myr
        q_surf = (k_th * dt) / math.sqrt(math.pi * kappa * t_sec)
        subsidence = ((2.0 * rho_m * alpha * dt) / (rho_m - rho_w)) * math.sqrt((kappa * t_sec) / math.pi)
        depth_m = d_ridge + subsidence
        if step in sample_idx:
            samples.append({"age_myr": age, "heat_flow_w_m2": q_surf, "seafloor_depth_m": depth_m})

    return {
        "final_heat_flow_w_m2": q_surf,
        "final_seafloor_depth_m": depth_m,
        "samples": samples,
    }


EXAM_SIMS = {
    "crossed_eb_cycloid_sim": _sim_crossed_eb_cycloid,
    "relativistic_doppler_angle_sweep": _sim_relativistic_doppler_sweep,
    "debye_huckel_ionic_sweep": _sim_debye_huckel_ionic_sweep,
    "ion_channel_voltage_sweep": _sim_ion_channel_voltage_sweep,
    "davenport_co2_titration_sweep": _sim_davenport_co2_titration,
    "lithosphere_age_cooling_sweep": _sim_lithosphere_age_cooling,
}
