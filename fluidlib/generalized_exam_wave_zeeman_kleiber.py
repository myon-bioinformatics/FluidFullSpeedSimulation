"""Generalized exam simulations for the Zeeman-splitting to Kleiber-scaling wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import E_CHARGE, H_PLANCK, M_ELECTRON, STANDARD_GRAVITY_MPS2

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_zeeman_magnetic_field_sweep(duration_s: float = 5.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    b_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    ml = params.get("magnetic_quantum_ml", 1)
    if isinstance(ml, bool) or not isinstance(ml, int):
        raise ValueError("magnetic_quantum_ml must be an integer")
    hbar = H_PLANCK / (2.0 * math.pi)
    mu_b = (E_CHARGE * hbar) / (2.0 * M_ELECTRON)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_lin_err = 0.0
    delta_e = 0.0
    for step in range(n_steps + 1):
        b = (b_max * step) / n_steps
        delta_e = ml * mu_b * b
        if b > 0.0:
            max_lin_err = max(max_lin_err, abs((delta_e / b) - ml * mu_b))
        if step in sample_idx:
            samples.append({"b_field_t": b, "delta_energy_j": delta_e})

    return {
        "final_delta_energy_j": delta_e,
        "bohr_magneton_j_t": mu_b,
        "max_linearity_error": max_lin_err,
        "samples": samples,
    }


def _sim_quadratic_drag_fall(duration_s: float = 2.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("mass_kg", 1.0), "mass_kg", positive=True)
    c2 = validate_finite(params.get("drag_coeff_kg_m", 0.25), "drag_coeff_kg_m", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    v_term = math.sqrt((m * g) / c2)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0),
        rhs=lambda _t, y: (
            y[1],
            g - (c2 / m) * y[1] * abs(y[1]),
        ),
        state_names=("distance_m", "speed_mps"),
        invariant_fn=lambda t, y: y[1] - v_term * math.tanh((g * t) / v_term),
        sample_count=sample_count,
    )


def _sim_goldbeter_koshland(duration_s: float = 30.0, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v1 = validate_finite(params.get("v1_rate", 1.2), "v1_rate", nonnegative=True)
    v2 = validate_finite(params.get("v2_rate", 1.0), "v2_rate", positive=True)
    k1 = validate_finite(params.get("k1_norm", 0.05), "k1_norm", positive=True)
    k2 = validate_finite(params.get("k2_norm", 0.05), "k2_norm", positive=True)
    w0 = validate_finite(params.get("w0", 0.1), "w0", nonnegative=True)
    if w0 > 1.0:
        raise ValueError("w0 must be <= 1.0")
    res = run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(w0,),
        rhs=lambda _t, y: (
            v1 * ((1.0 - y[0]) / (k1 + (1.0 - y[0]))) - v2 * (y[0] / (k2 + y[0])),
        ),
        state_names=("modified_fraction",),
        invariant_fn=lambda _t, _y: 0.0,
        sample_count=sample_count,
    )
    ratio = v1 / v2
    if v1 == 0.0:
        w_star = 0.0
    elif abs(ratio - 1.0) < 1.0e-12:
        w_star = k2 / (k1 + k2)
    else:
        b = (ratio - 1.0) - k2 * ratio - k1
        disc = b * b + 4.0 * (ratio - 1.0) * k2 * ratio
        w_star = (b + math.sqrt(max(0.0, disc))) / (2.0 * (ratio - 1.0))
        w_star = max(0.0, min(1.0, w_star))
    res["analytic_steady_state_w"] = w_star
    return res


def _sim_alveolar_ventilation_sweep(duration_s: float = 10.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    va_max = validate_finite(duration_s, "duration_s", positive=True)
    va_min = validate_finite(params.get("va_min_l_min", 2.0), "va_min_l_min", positive=True)
    if va_min >= va_max:
        raise ValueError("va_min_l_min must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    vco2 = validate_finite(params.get("co2_production_l_min", 0.2), "co2_production_l_min", nonnegative=True)
    fio2 = validate_finite(params.get("inspired_o2_fraction", 0.21), "inspired_o2_fraction", nonnegative=True)
    if fio2 > 1.0:
        raise ValueError("inspired_o2_fraction must be <= 1.0")
    pb = validate_finite(params.get("barometric_pressure_mmhg", 760.0), "barometric_pressure_mmhg", positive=True)
    ph2o = validate_finite(params.get("water_vapor_mmhg", 47.0), "water_vapor_mmhg", nonnegative=True)
    if ph2o >= pb:
        raise ValueError("water_vapor_mmhg must be < barometric_pressure_mmhg")
    rq = validate_finite(params.get("respiratory_quotient", 0.8), "respiratory_quotient", positive=True)

    pio2 = fio2 * (pb - ph2o)
    target_prod = 863.0 * vco2
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_prod_err = 0.0
    pao2 = pio2
    for step in range(n_steps + 1):
        va = va_min + ((va_max - va_min) * step) / n_steps
        paco2 = target_prod / va
        pao2 = pio2 - (paco2 / rq)
        max_prod_err = max(max_prod_err, abs(va * paco2 - target_prod))
        if step in sample_idx:
            samples.append({"alveolar_ventilation_l_min": va, "alveolar_pco2_mmhg": paco2, "alveolar_po2_mmhg": pao2})

    return {
        "final_alveolar_po2_mmhg": pao2,
        "max_ventilation_product_error": max_prod_err,
        "samples": samples,
    }


def _sim_rb_sr_isochron_sweep(duration_s: float = 5.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    rb_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    sr0 = validate_finite(params.get("initial_sr87_sr86", 0.704), "initial_sr87_sr86", positive=True)
    age = validate_finite(params.get("age_years", 1.0e9), "age_years", nonnegative=True)
    lam = validate_finite(params.get("decay_constant_per_yr", 1.397e-11), "decay_constant_per_yr", positive=True)

    slope = math.expm1(lam * age)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_age_err = 0.0
    sr_ratio = sr0
    for step in range(n_steps + 1):
        rb_sr = (rb_max * step) / n_steps
        sr_ratio = sr0 + rb_sr * slope
        if rb_sr > 0.0:
            est_slope = (sr_ratio - sr0) / rb_sr
            est_age = math.log1p(est_slope) / lam
            max_age_err = max(max_age_err, abs(est_age - age))
        if step in sample_idx:
            samples.append({"rb87_sr86_ratio": rb_sr, "sr87_sr86_ratio": sr_ratio})

    return {
        "final_sr87_sr86_ratio": sr_ratio,
        "isochron_slope": slope,
        "max_age_recovery_error_yr": max_age_err,
        "samples": samples,
    }


def _sim_kleiber_mass_scaling_sweep(duration_s: float = 10000.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m_max = validate_finite(duration_s, "duration_s", positive=True)
    m_min = validate_finite(params.get("m_min_kg", 0.01), "m_min_kg", positive=True)
    if m_min >= m_max:
        raise ValueError("m_min_kg must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    b0 = validate_finite(params.get("bmr_coeff_w_kg34", 3.4), "bmr_coeff_w_kg34", positive=True)
    f0 = validate_finite(params.get("heart_rate_coeff_hz_kg14", 3.6), "heart_rate_coeff_hz_kg14", positive=True)
    t0 = validate_finite(params.get("lifespan_coeff_s_kg14", 8.0e8), "lifespan_coeff_s_kg14", positive=True)

    target_beats = f0 * t0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_beats_rel_err = 0.0
    bmr = 0.0
    for step in range(n_steps + 1):
        mass = m_min * ((m_max / m_min) ** (step / n_steps))
        bmr = b0 * (mass ** 0.75)
        hr = f0 * (mass ** -0.25)
        life = t0 * (mass ** 0.25)
        beats = hr * life
        max_beats_rel_err = max(max_beats_rel_err, abs(beats - target_beats) / target_beats)
        if step in sample_idx:
            samples.append({"body_mass_kg": mass, "basal_metabolic_rate_w": bmr, "lifetime_heartbeats": beats})

    return {
        "final_basal_metabolic_rate_w": bmr,
        "max_heartbeat_rel_error": max_beats_rel_err,
        "samples": samples,
    }


EXAM_SIMS = {
    "zeeman_magnetic_field_sweep": _sim_zeeman_magnetic_field_sweep,
    "quadratic_drag_fall_sim": _sim_quadratic_drag_fall,
    "goldbeter_koshland_sim": _sim_goldbeter_koshland,
    "alveolar_ventilation_sweep": _sim_alveolar_ventilation_sweep,
    "rb_sr_isochron_sweep": _sim_rb_sr_isochron_sweep,
    "kleiber_mass_scaling_sweep": _sim_kleiber_mass_scaling_sweep,
}
