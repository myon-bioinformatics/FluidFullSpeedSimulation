"""Generalized exam simulations for the Thomson-e/m to Seebeck-generator wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import E_CHARGE, M_ELECTRON, R_GAS, STANDARD_GRAVITY_MPS2

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_thomson_em_trajectory(duration_s: float = 2.0e-8, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_val = validate_finite(params.get("e_field_v_m", 2.0e4), "e_field_v_m", nonnegative=True)
    b_val = validate_finite(params.get("b_field_t", 1.0e-3), "b_field_t", positive=True)
    q = validate_finite(params.get("charge_c", E_CHARGE), "charge_c", positive=True)
    m = validate_finite(params.get("mass_kg", M_ELECTRON), "mass_kg", positive=True)
    v0 = e_val / b_val
    omega_c = (q * b_val) / m
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, v0, 0.0),
        rhs=lambda _t, y: (
            y[2],
            y[3],
            omega_c * y[3],
            -omega_c * y[2],
        ),
        state_names=("x_m", "y_m", "vx_mps", "vy_mps"),
        invariant_fn=lambda _t, y: (y[2] * y[2] + y[3] * y[3]) - v0 * v0,
        sample_count=sample_count,
    )


def _sim_raoult_composition_sweep(duration_s: float = 1.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    x_max = validate_finite(duration_s, "duration_s", positive=True)
    if x_max > 1.0:
        raise ValueError("duration_s (max liquid_x_a) must be <= 1.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    pa_star = validate_finite(params.get("p_star_a_kpa", 80.0), "p_star_a_kpa", positive=True)
    pb_star = validate_finite(params.get("p_star_b_kpa", 20.0), "p_star_b_kpa", positive=True)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_vol_err = 0.0
    p_tot = pb_star
    for step in range(n_steps + 1):
        xa = (x_max * step) / n_steps
        pa = xa * pa_star
        pb = (1.0 - xa) * pb_star
        p_tot = pa + pb
        ya = pa / p_tot
        # Cross-multiply the volatility identity and normalize by total
        # pressure. Valid even when the returned vapor fraction rounds to 1.
        max_vol_err = max(max_vol_err, abs(ya * pb - (1.0 - ya) * pa) / p_tot)
        if step in sample_idx:
            samples.append({"liquid_x_a": xa, "total_pressure_kpa": p_tot, "vapor_y_a": ya})

    return {
        "final_total_pressure_kpa": p_tot,
        "max_volatility_identity_error": max_vol_err,
        "samples": samples,
    }


def _sim_chevron_denaturant_sweep(duration_s: float = 6.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    kf0 = validate_finite(params.get("kf0_per_s", 100.0), "kf0_per_s", positive=True)
    ku0 = validate_finite(params.get("ku0_per_s", 0.01), "ku0_per_s", positive=True)
    mf = validate_finite(params.get("m_f_j_mol_m", 4000.0), "m_f_j_mol_m", positive=True)
    mu = validate_finite(params.get("m_u_j_mol_m", 2000.0), "m_u_j_mol_m", positive=True)
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    rt = R_GAS * temp
    dg0 = -rt * math.log(kf0 / ku0)
    m_tot = mf + mu

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_lem_err = 0.0
    min_k_obs = float("inf")
    for step in range(n_steps + 1):
        d_conc = (d_max * step) / n_steps
        kf = kf0 * math.exp(-(mf * d_conc) / rt)
        ku = ku0 * math.exp((mu * d_conc) / rt)
        k_obs = kf + ku
        min_k_obs = min(min_k_obs, k_obs)
        dg = -rt * math.log(kf / ku)
        max_lem_err = max(max_lem_err, abs(dg - (dg0 + m_tot * d_conc)))
        if step in sample_idx:
            samples.append({"denaturant_m": d_conc, "observed_rate_per_s": k_obs, "delta_g_fold_j_mol": dg})

    return {
        "min_observed_rate_per_s": min_k_obs,
        "max_linear_free_energy_error": max_lem_err,
        "samples": samples,
    }


def _sim_hodgkin_potassium_gate(duration_s: float = 0.020, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    """Integrate in seconds; the supplied gate rate constants are per millisecond."""
    alpha = validate_finite(params.get("alpha_n_per_ms", 0.3), "alpha_n_per_ms", nonnegative=True)
    beta = validate_finite(params.get("beta_n_per_ms", 0.1), "beta_n_per_ms", nonnegative=True)
    if alpha + beta <= 0.0:
        raise ValueError("alpha_n_per_ms + beta_n_per_ms must be > 0")
    n0 = validate_finite(params.get("n0", 0.05), "n0", nonnegative=True)
    if n0 > 1.0:
        raise ValueError("n0 must be <= 1.0")
    res = run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(n0,),
        rhs=lambda _t, y: (1000.0 * (alpha * (1.0 - y[0]) - beta * y[0]),),
        state_names=("gate_n",),
        invariant_fn=lambda _t, _y: 0.0,
        sample_count=sample_count,
    )
    n_inf = alpha / (alpha + beta)
    res["analytic_n_steady"] = n_inf
    res["open_probability"] = float(res["gate_n"]) ** 4
    return res


def _sim_gravity_wave_wavelength_sweep(duration_s: float = 200.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    lam_max = validate_finite(duration_s, "duration_s", positive=True)
    lam_min = validate_finite(params.get("lam_min_m", 10.0), "lam_min_m", positive=True)
    if lam_min >= lam_max:
        raise ValueError("lam_min_m must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_ratio_err = 0.0
    c_phase = 0.0
    for step in range(n_steps + 1):
        lam = lam_min + ((lam_max - lam_min) * step) / n_steps
        k = (2.0 * math.pi) / lam
        omega = math.sqrt(g * k)
        c_phase = omega / k
        c_group = 0.5 * c_phase
        max_ratio_err = max(max_ratio_err, abs((c_group / c_phase) - 0.5))
        if step in sample_idx:
            samples.append({"wavelength_m": lam, "phase_speed_mps": c_phase, "group_speed_mps": c_group})

    return {
        "final_phase_speed_mps": c_phase,
        "max_group_phase_ratio_error": max_ratio_err,
        "samples": samples,
    }


def _sim_seebeck_load_sweep(duration_s: float = 10.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    rl_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    alpha = validate_finite(params.get("seebeck_coeff_v_k", 2.0e-4), "seebeck_coeff_v_k", positive=True)
    dt = validate_finite(params.get("delta_t_k", 150.0), "delta_t_k", nonnegative=True)
    r_i = validate_finite(params.get("internal_resistance_ohm", 2.0), "internal_resistance_ohm", positive=True)
    v_oc = alpha * dt
    analytic_p_max = (v_oc * v_oc) / (4.0 * r_i)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_power = 0.0
    for step in range(n_steps + 1):
        r_l = (rl_max * step) / n_steps
        current = v_oc / (r_i + r_l)
        power = current * current * r_l
        max_power = max(max_power, power)
        if step in sample_idx:
            samples.append({"load_resistance_ohm": r_l, "load_power_w": power})

    return {
        "observed_max_power_w": max_power,
        "analytic_max_power_w": analytic_p_max,
        "samples": samples,
    }


EXAM_SIMS = {
    "thomson_em_trajectory_sim": _sim_thomson_em_trajectory,
    "raoult_composition_sweep": _sim_raoult_composition_sweep,
    "chevron_denaturant_sweep": _sim_chevron_denaturant_sweep,
    "hodgkin_potassium_gate_sim": _sim_hodgkin_potassium_gate,
    "gravity_wave_wavelength_sweep": _sim_gravity_wave_wavelength_sweep,
    "seebeck_load_sweep": _sim_seebeck_load_sweep,
}
