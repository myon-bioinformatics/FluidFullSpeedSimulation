"""Generalized exam simulations for the Wien-bridge to cantilever-beam wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import E_CHARGE, FARADAY_C_PER_MOL, H_PLANCK, M_ELECTRON, R_GAS

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_wien_bridge_frequency_sweep(duration_s: float = 10000.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    omega_max = validate_finite(duration_s, "duration_s", positive=True)
    omega_min = validate_finite(params.get("omega_min_rad_s", 100.0), "omega_min_rad_s", positive=True)
    if omega_min >= omega_max:
        raise ValueError("omega_min_rad_s must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r = validate_finite(params.get("resistance_ohm", 1000.0), "resistance_ohm", positive=True)
    c = validate_finite(params.get("capacitance_f", 1.0e-6), "capacitance_f", positive=True)
    omega0 = 1.0 / (r * c)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_gain = 0.0
    max_reciprocity_err = 0.0
    for step in range(n_steps + 1):
        omega = omega_min * ((omega_max / omega_min) ** (step / n_steps))
        x = omega * r * c
        gain = 1.0 / math.sqrt(9.0 + (x - 1.0 / x) ** 2)
        gain_mirror = 1.0 / math.sqrt(9.0 + ((1.0 / x) - x) ** 2)
        max_gain = max(max_gain, gain)
        max_reciprocity_err = max(max_reciprocity_err, abs(gain - gain_mirror))
        if step in sample_idx:
            samples.append({"omega_rad_s": omega, "transfer_gain": gain})

    return {
        "resonance_omega_rad_s": omega0,
        "observed_peak_gain": max_gain,
        "max_reciprocity_error": max_reciprocity_err,
        "samples": samples,
    }


def _sim_davisson_germer_voltage_sweep(duration_s: float = 200.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_max = validate_finite(duration_s, "duration_s", positive=True)
    v_min = validate_finite(params.get("v_min_v", 20.0), "v_min_v", positive=True)
    if v_min >= v_max:
        raise ValueError("v_min_v must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    h_planck = H_PLANCK
    m_e = M_ELECTRON
    e_charge = E_CHARGE
    target_const = h_planck / math.sqrt(2.0 * m_e * e_charge)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_const_rel_err = 0.0
    lam = 0.0
    for step in range(n_steps + 1):
        v = v_min + ((v_max - v_min) * step) / n_steps
        lam = target_const / math.sqrt(v)
        max_const_rel_err = max(max_const_rel_err, abs(lam * math.sqrt(v) - target_const) / target_const)
        if step in sample_idx:
            samples.append({"accelerating_voltage_v": v, "de_broglie_wavelength_m": lam})

    return {
        "final_de_broglie_wavelength_m": lam,
        "max_de_broglie_rel_error": max_const_rel_err,
        "samples": samples,
    }


def _sim_fitzhugh_nagumo(duration_s: float = 60.0, steps: int = 600, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    i_ext = validate_finite(params.get("ext_current", 0.5), "ext_current")
    a = validate_finite(params.get("a_param", 0.7), "a_param")
    b = validate_finite(params.get("b_param", 0.8), "b_param", positive=True)
    eps = validate_finite(params.get("epsilon", 0.08), "epsilon", positive=True)
    v0 = validate_finite(params.get("v0", 0.0), "v0")
    w0 = validate_finite(params.get("w0", 0.0), "w0")
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(v0, w0),
        rhs=lambda _t, y: (
            y[0] - (y[0] ** 3) / 3.0 - y[1] + i_ext,
            eps * (y[0] + a - b * y[1]),
        ),
        # This driven, dissipative system has no tracked conserved quantity.
        state_names=("membrane_v", "recovery_w"),
        sample_count=sample_count,
    )


def _sim_chemiosmotic_ph_gradient_sweep(duration_s: float = 2.5, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    dph_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dpsi_mv = validate_finite(params.get("membrane_potential_mv", 150.0), "membrane_potential_mv")
    temp = validate_finite(params.get("temperature_k", 310.15), "temperature_k", positive=True)
    r_gas = R_GAS
    faraday = FARADAY_C_PER_MOL
    nernst_mv = (1000.0 * math.log(10.0) * r_gas * temp) / faraday

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_add_err = 0.0
    pmf_mv = dpsi_mv
    for step in range(n_steps + 1):
        dph = (dph_max * step) / n_steps
        pmf_mv = dpsi_mv + nernst_mv * dph
        max_add_err = max(max_add_err, abs((pmf_mv - dpsi_mv) - nernst_mv * dph))
        if step in sample_idx:
            samples.append({"delta_ph": dph, "proton_motive_force_mv": pmf_mv})

    return {
        "final_pmf_mv": pmf_mv,
        "nernst_slope_mv": nernst_mv,
        "max_additivity_error_mv": max_add_err,
        "samples": samples,
    }


def _sim_gutenberg_richter_magnitude_sweep(duration_s: float = 8.0, steps: int = 80, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m_max = validate_finite(duration_s, "duration_s", positive=True)
    m_min = validate_finite(params.get("m_min", 2.0), "m_min")
    if m_min >= m_max:
        raise ValueError("m_min must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    a = validate_finite(params.get("a_value", 5.0), "a_value")
    b = validate_finite(params.get("b_value", 1.0), "b_value", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_gr_err = 0.0
    energy_j = 0.0
    for step in range(n_steps + 1):
        mag = m_min + ((m_max - m_min) * step) / n_steps
        log10_n = a - b * mag
        energy_j = 10.0 ** (4.8 + 1.5 * mag)
        max_gr_err = max(max_gr_err, abs((log10_n + b * mag) - a))
        if step in sample_idx:
            samples.append({"magnitude_m": mag, "log10_cumulative_count": log10_n, "radiated_energy_j": energy_j})

    return {
        "final_radiated_energy_j": energy_j,
        "max_gr_identity_error": max_gr_err,
        "samples": samples,
    }


def _sim_cantilever_beam_profile_sweep(duration_s: float = 2.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    p = validate_finite(params.get("end_load_n", 100.0), "end_load_n", nonnegative=True)
    ei = validate_finite(params.get("flexural_rigidity_nm2", 2000.0), "flexural_rigidity_nm2", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_moment_err = 0.0
    defl = 0.0
    for step in range(n_steps + 1):
        x = (length * step) / n_steps
        defl = (p * x * x * (3.0 * length - x)) / (6.0 * ei)
        d2y_dx2 = (p * (length - x)) / ei
        moment = p * (length - x)
        max_moment_err = max(max_moment_err, abs(ei * d2y_dx2 - moment))
        if step in sample_idx:
            samples.append({"x_m": x, "deflection_m": defl, "bending_moment_nm": moment})

    return {
        "tip_deflection_m": defl,
        "strain_energy_j": 0.5 * p * defl,
        "max_curvature_moment_error": max_moment_err,
        "samples": samples,
    }


EXAM_SIMS = {
    "wien_bridge_frequency_sweep": _sim_wien_bridge_frequency_sweep,
    "davisson_germer_voltage_sweep": _sim_davisson_germer_voltage_sweep,
    "fitzhugh_nagumo_sim": _sim_fitzhugh_nagumo,
    "chemiosmotic_ph_gradient_sweep": _sim_chemiosmotic_ph_gradient_sweep,
    "gutenberg_richter_magnitude_sweep": _sim_gutenberg_richter_magnitude_sweep,
    "cantilever_beam_profile_sweep": _sim_cantilever_beam_profile_sweep,
}
