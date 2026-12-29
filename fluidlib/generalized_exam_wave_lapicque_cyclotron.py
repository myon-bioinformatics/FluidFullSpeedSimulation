"""Generalized exam simulations for the Lapicque-excitation to cyclotron-radiation wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import C_LIGHT, EPSILON_0, E_CHARGE, H_PLANCK, M_ELECTRON

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_lapicque_membrane_excitation(duration_s: float = 0.002, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_pulse = validate_finite(duration_s, "duration_s", positive=True)
    i_rh = validate_finite(params.get("rheobase_current_a", 1.0e-9), "rheobase_current_a", positive=True)
    tau = validate_finite(params.get("membrane_tau_s", 0.005), "membrane_tau_s", positive=True)
    c_m = validate_finite(params.get("capacitance_f", 1.0e-10), "capacitance_f", positive=True)
    g_l = c_m / tau
    v_th = i_rh / g_l
    if "stim_current_a" in params:
        stim_current = params["stim_current_a"]
    else:
        factor = -math.expm1(-d_pulse / tau)
        if factor == 0.0:
            raise ValueError("pulse duration is too small relative to the membrane time constant")
        stim_current = i_rh / factor
    i_stim = validate_finite(stim_current, "stim_current_a", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    # Keep this passive RC update in the monotone, bounded part of classical RK4.
    # Charge conservation alone also holds for an unstable, negative voltage.
    if (d_pulse / n_steps) / tau > 2.0:
        raise ValueError("pulse step exceeds twice the membrane time constant; increase steps")
    res = run_generalized_rk4(
        duration_s=d_pulse,
        steps=n_steps,
        initial_state=(0.0, 0.0),
        rhs=lambda _t, y: (
            (i_stim - g_l * y[0]) / c_m,
            g_l * y[0],
        ),
        state_names=("depolarization_v", "leak_charge_c"),
        invariant_fn=lambda t, y: (c_m * y[0] + y[1]) - i_stim * t,
        sample_count=sample_count,
    )
    res["threshold_depolarization_v"] = v_th
    res["stim_current_a"] = i_stim
    res["reached_threshold"] = 1.0 if float(res["depolarization_v"]) >= v_th * (1.0 - 1.0e-9) else 0.0
    return res


def _sim_moseley_atomic_number_sweep(duration_s: float = 40.0, steps: int = 30, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    z_max = validate_positive_int(int(round(validate_finite(duration_s, "duration_s", positive=True))), "duration_s")
    z_min = validate_positive_int(params.get("z_min", 10), "z_min")
    if z_min >= z_max:
        raise ValueError("z_min must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    sigma = validate_finite(params.get("screening_constant", 1.0), "screening_constant", nonnegative=True)
    if z_min <= sigma:
        raise ValueError("z_min must exceed screening_constant")
    n1 = validate_positive_int(params.get("n_lower", 1), "n_lower")
    n2 = validate_positive_int(params.get("n_upper", 2), "n_upper")
    if n2 <= n1:
        raise ValueError("n_upper must be > n_lower")

    rydberg_ev = 13.605693122994
    e_charge = E_CHARGE
    h_planck = H_PLANCK
    delta_inv = (1.0 / (n1 * n1)) - (1.0 / (n2 * n2))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_linearity_err = 0.0
    freq = 0.0
    energy_ev = 0.0
    slope_sqrt = math.sqrt((rydberg_ev * e_charge * delta_inv) / h_planck)
    for step in range(n_steps + 1):
        z_val = z_min + ((z_max - z_min) * step) / n_steps
        z_eff = z_val - sigma
        energy_ev = rydberg_ev * (z_eff * z_eff) * delta_inv
        freq = (energy_ev * e_charge) / h_planck
        err = abs(math.sqrt(freq) - slope_sqrt * z_eff)
        max_linearity_err = max(max_linearity_err, err)
        if step in sample_idx:
            samples.append({
                "atomic_number": z_val,
                "z_effective": z_eff,
                "photon_energy_ev": energy_ev,
                "sqrt_frequency_hz_half": math.sqrt(freq),
            })

    return {
        "final_photon_energy_ev": energy_ev,
        "final_frequency_hz": freq,
        "max_linearity_error": max_linearity_err,
        "samples": samples,
    }


def _sim_otto_compression_sweep(duration_s: float = 12.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r_max = validate_finite(duration_s, "duration_s", positive=True)
    r_min = validate_finite(params.get("r_min", 2.0), "r_min", positive=True)
    if r_min <= 1.0 or r_min >= r_max:
        raise ValueError("r_min must satisfy 1 < r_min < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    gam = validate_finite(params.get("gamma", 1.4), "gamma", positive=True)
    if gam <= 1.0:
        raise ValueError("gamma must be > 1")
    t1 = validate_finite(params.get("t1_k", 300.0), "t1_k", positive=True)
    t3 = validate_finite(params.get("t3_k", 1800.0), "t3_k", positive=True)
    cv = validate_finite(params.get("cv_j_mol_k", 20.786), "cv_j_mol_k", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    eta = 0.0
    w_net = 0.0
    max_balance_err = 0.0
    for step in range(n_steps + 1):
        r = r_min + ((r_max - r_min) * step) / n_steps
        t2 = t1 * (r ** (gam - 1.0))
        if t3 <= t2:
            raise ValueError("t3_k must exceed post-compression temperature t2_k")
        t4 = t3 * (r ** (1.0 - gam))
        q_in = cv * (t3 - t2)
        q_out = cv * (t4 - t1)
        w_net = q_in - q_out
        eta = 1.0 - (r ** (1.0 - gam))
        max_balance_err = max(max_balance_err, abs(w_net - eta * q_in))
        if step in sample_idx:
            samples.append({
                "compression_ratio": r,
                "thermal_efficiency": eta,
                "net_work_j_mol": w_net,
                "t2_k": t2,
            })

    return {
        "final_thermal_efficiency": eta,
        "final_net_work_j_mol": w_net,
        "max_energy_balance_error": max_balance_err,
        "samples": samples,
    }


def _sim_mutation_selection_sim(duration_s: float = 200.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    validate_finite(duration_s, "duration_s", positive=True)
    n_gens = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mu = validate_finite(params.get("mutation_rate", 1.0e-4), "mutation_rate", positive=True)
    if mu >= 0.5:
        raise ValueError("mutation_rate must be < 0.5")
    s = validate_finite(params.get("selection_coeff", 0.25), "selection_coeff", positive=True)
    if s > 1.0 or mu >= s:
        raise ValueError("selection_coeff must satisfy mutation_rate < selection_coeff <= 1.0")
    h = validate_finite(params.get("dominance_h", 0.1), "dominance_h", nonnegative=True)
    if h > 1.0:
        raise ValueError("dominance_h must be <= 1.0")
    q = validate_finite(params.get("q0", 0.2), "q0", nonnegative=True)
    if q > 1.0:
        raise ValueError("q0 must be <= 1.0")

    sample_idx = sample_indices(n_gens, n_samples)
    samples: list[dict[str, float]] = []
    w_bar = 1.0
    for gen in range(n_gens + 1):
        p = 1.0 - q
        w_bar = p * p + 2.0 * p * q * (1.0 - h * s) + q * q * (1.0 - s)
        if gen in sample_idx:
            samples.append({"generation": float(gen), "allele_q": q, "mean_fitness": w_bar})
        if gen < n_gens:
            q_sel = (p * q * (1.0 - h * s) + q * q * (1.0 - s)) / w_bar
            q = q_sel + mu * (1.0 - q_sel)

    q_eq = math.sqrt(mu / s) if h == 0.0 else min(1.0, mu / (h * s))
    return {
        "final_allele_q": q,
        "equilibrium_q": q_eq,
        "final_mean_fitness": w_bar,
        "samples": samples,
    }


def _sim_thiem_radial_drawdown_sweep(duration_s: float = 500.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r_out = validate_finite(duration_s, "duration_s", positive=True)
    rw = validate_finite(params.get("well_radius_m", 0.2), "well_radius_m", positive=True)
    if r_out <= rw:
        raise ValueError("duration_s (outer_radius_m) must be > well_radius_m")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    q = validate_finite(params.get("pumping_rate_m3_s", 0.02), "pumping_rate_m3_s", positive=True)
    t_trans = validate_finite(params.get("transmissivity_m2_s", 5.0e-3), "transmissivity_m2_s", positive=True)
    hw = validate_finite(params.get("well_head_m", 18.0), "well_head_m", positive=True)

    coeff = q / (2.0 * math.pi * t_trans)
    head_out = hw + coeff * math.log(r_out / rw)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_flux_err = 0.0
    head_r = hw
    for step in range(n_steps + 1):
        r = rw * ((r_out / rw) ** (step / n_steps))
        head_r = hw + coeff * math.log(r / rw)
        drawdown = head_out - head_r
        grad = coeff / r
        q_check = 2.0 * math.pi * t_trans * r * grad
        max_flux_err = max(max_flux_err, abs(q_check - q))
        if step in sample_idx:
            samples.append({"radius_m": r, "head_m": head_r, "drawdown_m": drawdown})

    return {
        "outer_head_m": head_out,
        "max_drawdown_m": head_out - hw,
        "max_flux_error": max_flux_err,
        "samples": samples,
    }


def _sim_cyclotron_radiation_damping(duration_s: float = 1.0e-9, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    b = validate_finite(params.get("b_field_t", 1.5), "b_field_t", positive=True)
    v0 = validate_finite(params.get("speed_mps", 1.0e7), "speed_mps", positive=True)
    c_light = C_LIGHT
    if v0 >= c_light:
        raise ValueError("speed_mps must be < speed of light")
    q = validate_finite(params.get("charge_c", E_CHARGE), "charge_c", positive=True)
    m = validate_finite(params.get("mass_kg", M_ELECTRON), "mass_kg", positive=True)
    eps0 = EPSILON_0
    tau_rad = (3.0 * math.pi * eps0 * (m ** 3) * (c_light ** 3)) / ((q ** 4) * b * b)
    gamma_v = 1.0 / (2.0 * tau_rad)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(v0, 0.0),
        rhs=lambda _t, y: (
            -gamma_v * y[0],
            m * gamma_v * y[0] * y[0],
        ),
        state_names=("speed_mps", "radiated_energy_j"),
        invariant_fn=lambda _t, y: 0.5 * m * y[0] * y[0] + y[1],
        sample_count=sample_count,
    )


EXAM_SIMS = {
    "lapicque_membrane_excitation_sim": _sim_lapicque_membrane_excitation,
    "moseley_atomic_number_sweep": _sim_moseley_atomic_number_sweep,
    "otto_compression_sweep": _sim_otto_compression_sweep,
    "mutation_selection_sim": _sim_mutation_selection_sim,
    "thiem_radial_drawdown_sweep": _sim_thiem_radial_drawdown_sweep,
    "cyclotron_radiation_damping_sim": _sim_cyclotron_radiation_damping,
}
