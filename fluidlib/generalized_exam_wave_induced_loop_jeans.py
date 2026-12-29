"""Generalized exam simulations for the induced-loop to Jeans-escape wave.

Auto-discovered by generalized_exam_suite. The six FFSS #153 simulation
functions are moved unchanged; the shared engine remains the sole driver.
"""
import math
from typing import Any

from fluidlib.exam_science_common import EARTH_MASS_KG, EARTH_RADIUS_M, G_GRAV, H_PLANCK, K_BOLTZMANN, M_ELECTRON, R_GAS

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_induced_loop_entry(duration_s: float = 0.05, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    w = validate_finite(params.get("loop_width_m", 0.2), "loop_width_m", positive=True)
    m = validate_finite(params.get("mass_kg", 0.05), "mass_kg", positive=True)
    r_ohm = validate_finite(params.get("resistance_ohm", 0.1), "resistance_ohm", positive=True)
    b = validate_finite(params.get("b_field_t", 0.5), "b_field_t", positive=True)
    v0 = validate_finite(params.get("v0_mps", 4.0), "v0_mps", nonnegative=True)
    k_damp = (b * b * w * w) / (m * r_ohm)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, v0, 0.0),
        rhs=lambda _t, y: (
            y[1],
            -k_damp * y[1],
            ((b * w * y[1]) ** 2) / r_ohm,
        ),
        state_names=("distance_entered_m", "speed_mps", "joule_heat_j"),
        invariant_fn=lambda _t, y: 0.5 * m * y[1] * y[1] + y[2],
        sample_count=sample_count,
    )


def _sim_gaussian_wavepacket_sweep(duration_s: float = 1.0e-12, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    sig0 = validate_finite(params.get("initial_width_m", 1.0e-9), "initial_width_m", positive=True)
    m = validate_finite(params.get("mass_kg", M_ELECTRON), "mass_kg", positive=True)
    hbar = H_PLANCK / (2.0 * math.pi)
    sigma_p = hbar / (2.0 * sig0)
    tau_spread = (2.0 * m * sig0 * sig0) / hbar

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    sigma_x = sig0
    prod = 0.5 * hbar
    for step in range(n_steps + 1):
        t = (t_end * step) / n_steps
        sigma_x = sig0 * math.sqrt(1.0 + (t / tau_spread) ** 2)
        prod = sigma_x * sigma_p
        if step in sample_idx:
            samples.append({"time_s": t, "position_width_m": sigma_x, "uncertainty_product_j_s": prod})

    return {
        "final_position_width_m": sigma_x,
        "final_uncertainty_product_j_s": prod,
        "samples": samples,
    }


def _sim_brownian_msd_diffusion(duration_s: float = 1.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("particle_radius_m", 1.0e-7), "particle_radius_m", positive=True)
    eta = validate_finite(params.get("viscosity_pa_s", 1.0e-3), "viscosity_pa_s", positive=True)
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    d_dim = validate_positive_int(params.get("dimension", 3), "dimension")
    diff_coeff = (K_BOLTZMANN * temp) / (6.0 * math.pi * eta * r)
    slope = 2.0 * d_dim * diff_coeff
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0,),
        rhs=lambda _t, _y: (slope,),
        state_names=("msd_m2",),
        invariant_fn=lambda t, y: y[0] - slope * t,
        sample_count=sample_count,
    )


def _sim_competitive_ic50_titration(duration_s: float = 100.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_inh = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lig = validate_finite(params.get("ligand_nm", 10.0), "ligand_nm", nonnegative=True)
    kd = validate_finite(params.get("ligand_kd_nm", 5.0), "ligand_kd_nm", positive=True)
    ki = validate_finite(params.get("inhibitor_ki_nm", 10.0), "inhibitor_ki_nm", positive=True)
    ic50 = ki * (1.0 + lig / kd)
    occ_0 = (lig / kd) / (1.0 + lig / kd)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    occ = occ_0
    rel = 1.0
    for step in range(n_steps + 1):
        inh = (max_inh * step) / n_steps
        occ = (lig / kd) / (1.0 + lig / kd + inh / ki)
        rel = occ / occ_0 if occ_0 > 0.0 else 0.0
        if step in sample_idx:
            samples.append({"inhibitor_nm": inh, "fractional_occupancy": occ, "relative_activity": rel})

    return {
        "ic50_nm": ic50,
        "final_relative_activity": rel,
        "samples": samples,
    }


def _sim_guyton_venous_return_sweep(duration_s: float = 7.0, steps: int = 140, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    p_msf = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r_vr = validate_finite(params.get("venous_resistance_mmhg_min_l", 1.4), "venous_resistance_mmhg_min_l", positive=True)
    k_st = validate_finite(params.get("starling_slope_l_min_mmhg", 2.5), "starling_slope_l_min_mmhg", positive=True)
    p_ra_eq = p_msf / (1.0 + k_st * r_vr)
    co_eq = k_st * p_ra_eq

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_gap = float("inf")
    for step in range(n_steps + 1):
        p_ra = (p_msf * step) / n_steps
        vr = (p_msf - p_ra) / r_vr
        co = k_st * p_ra
        min_gap = min(min_gap, abs(vr - co))
        if step in sample_idx:
            samples.append({"pra_mmhg": p_ra, "venous_return_l_min": vr, "cardiac_output_l_min": co})

    return {
        "equilibrium_pra_mmhg": p_ra_eq,
        "equilibrium_cardiac_output_l_min": co_eq,
        "min_curve_gap_l_min": min_gap,
        "samples": samples,
    }


def _sim_jeans_escape_temp_sweep(duration_s: float = 2000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_max = validate_finite(duration_s, "duration_s", positive=True)
    t_min = validate_finite(params.get("t_min_k", 200.0), "t_min_k", positive=True)
    if t_min >= t_max:
        raise ValueError("t_min_k must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    m_p = validate_finite(params.get("planet_mass_kg", EARTH_MASS_KG), "planet_mass_kg", positive=True)
    r_p = validate_finite(params.get("planet_radius_m", EARTH_RADIUS_M), "planet_radius_m", positive=True)
    m_mol = validate_finite(params.get("molar_mass_kg_mol", 0.00201588), "molar_mass_kg_mol", positive=True)
    g_grav = G_GRAV
    r_gas = R_GAS

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    jeans_lam = 0.0
    v_rms = 0.0
    for step in range(n_steps + 1):
        temp = t_min + ((t_max - t_min) * step) / n_steps
        v_rms = math.sqrt((3.0 * r_gas * temp) / m_mol)
        jeans_lam = (g_grav * m_p * m_mol) / (r_gas * temp * r_p)
        if step in sample_idx:
            samples.append({"exobase_temp_k": temp, "rms_speed_mps": v_rms, "jeans_parameter": jeans_lam})

    return {
        "final_jeans_parameter": jeans_lam,
        "final_rms_speed_mps": v_rms,
        "samples": samples,
    }


EXAM_SIMS = {
    "induced_loop_entry_sim": _sim_induced_loop_entry,
    "gaussian_wavepacket_sweep": _sim_gaussian_wavepacket_sweep,
    "brownian_msd_diffusion_sim": _sim_brownian_msd_diffusion,
    "competitive_ic50_titration_sweep": _sim_competitive_ic50_titration,
    "guyton_venous_return_sweep": _sim_guyton_venous_return_sweep,
    "jeans_escape_temp_sweep": _sim_jeans_escape_temp_sweep,
}
