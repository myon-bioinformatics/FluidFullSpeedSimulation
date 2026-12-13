"""Generalized RK4 and Velocity-Verlet simulation engine for Imperial Univ. science exam systems."""

import math
from collections.abc import Callable
from typing import Any

from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def run_generalized_rk4(
    *,
    duration_s: float,
    steps: int,
    initial_state: tuple[float, ...],
    rhs: Callable[[float, tuple[float, ...]], tuple[float, ...]],
    state_names: tuple[str, ...],
    invariant_fn: Callable[[float, tuple[float, ...]], float] | None = None,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Generic RK4 driver reusing fluidlib.rk4.rk4_step with invariant tracking and sampling."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if len(initial_state) != len(state_names) or not state_names:
        raise ValueError("state_names must match initial_state length")

    state = tuple(validate_finite(val, name) for val, name in zip(initial_state, state_names))
    dt = t_end / n_steps
    inv0 = invariant_fn(0.0, state) if invariant_fn is not None else 0.0
    max_inv_err = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        row = {"time_s": 0.0}
        row.update({name: val for name, val in zip(state_names, state)})
        samples.append(row)

    for step in range(1, n_steps + 1):
        t_cur = (step - 1) * dt
        state = rk4_step(rhs, t_cur, state, dt)
        t_next = step * dt
        if invariant_fn is not None:
            inv_now = invariant_fn(t_next, state)
            max_inv_err = max(max_inv_err, abs(inv_now - inv0))
        if step in sample_idx:
            row = {"time_s": t_next}
            row.update({name: val for name, val in zip(state_names, state)})
            samples.append(row)

    result: dict[str, Any] = {name: val for name, val in zip(state_names, state)}
    result["max_invariant_error"] = max_inv_err
    result["samples"] = samples
    return result


def run_generalized_verlet(
    *,
    duration_s: float,
    steps: int,
    q0: tuple[float, ...],
    v0: tuple[float, ...],
    accel_fn: Callable[[tuple[float, ...]], tuple[float, ...]],
    q_names: tuple[str, ...],
    v_names: tuple[str, ...],
    energy_fn: Callable[[tuple[float, ...], tuple[float, ...]], float],
    sample_count: int = 0,
) -> dict[str, Any]:
    """Generic Velocity-Verlet driver for conservative mechanical/orbital systems."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if len(q0) != len(v0) or len(q0) != len(q_names) or len(v0) != len(v_names) or not q0:
        raise ValueError("q0, v0, q_names, v_names must have matching non-zero length")

    q = tuple(validate_finite(val, name) for val, name in zip(q0, q_names))
    v = tuple(validate_finite(val, name) for val, name in zip(v0, v_names))
    dt = t_end / n_steps
    e0 = energy_fn(q, v)
    max_err = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        row = {"time_s": 0.0}
        row.update({name: val for name, val in zip(q_names, q)})
        row.update({name: val for name, val in zip(v_names, v)})
        samples.append(row)

    acc = accel_fn(q)
    for step in range(1, n_steps + 1):
        v_half = tuple(vi + 0.5 * dt * ai for vi, ai in zip(v, acc))
        q = tuple(qi + dt * vhi for qi, vhi in zip(q, v_half))
        acc_next = accel_fn(q)
        v = tuple(vhi + 0.5 * dt * ani for vhi, ani in zip(v_half, acc_next))
        acc = acc_next

        e_now = energy_fn(q, v)
        max_err = max(max_err, abs(e_now - e0))
        if step in sample_idx:
            row = {"time_s": step * dt}
            row.update({name: val for name, val in zip(q_names, q)})
            row.update({name: val for name, val in zip(v_names, v)})
            samples.append(row)

    result: dict[str, Any] = {}
    result.update({name: val for name, val in zip(q_names, q)})
    result.update({name: val for name, val in zip(v_names, v)})
    result["initial_energy"] = e0
    result["max_energy_error"] = max_err
    result["samples"] = samples
    return result


def _sim_atwood_incline(duration_s: float = 2.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m1 = validate_finite(params.get("m1_kg", 3.0), "m1_kg", positive=True)
    m2 = validate_finite(params.get("m2_kg", 2.0), "m2_kg", positive=True)
    incline_deg = validate_finite(params.get("incline_deg", 90.0), "incline_deg", positive=True)
    if incline_deg > 90.0:
        raise ValueError("incline_deg must be <= 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    sin_th = math.sin(math.radians(incline_deg))
    acc = (m1 * sin_th - m2) * g / (m1 + m2)
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(0.0,),
        v0=(0.0,),
        accel_fn=lambda _q: (acc,),
        q_names=("displacement_m",),
        v_names=("velocity_mps",),
        energy_fn=lambda q, v: 0.5 * (m1 + m2) * v[0] * v[0] - (m1 * sin_th - m2) * g * q[0],
        sample_count=sample_count,
    )


def _sim_conical_pendulum(duration_s: float = 4.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(params.get("length_m", 1.0), "length_m", positive=True)
    angle_deg = validate_finite(params.get("angle_deg", 30.0), "angle_deg", positive=True)
    if angle_deg >= 90.0:
        raise ValueError("angle_deg must be < 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    theta0 = math.radians(angle_deg)
    r = length * math.sin(theta0)
    omega = math.sqrt(g / (length * math.cos(theta0)))
    v_tan = r * omega
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(r, 0.0),
        v0=(0.0, v_tan),
        accel_fn=lambda q: (-(omega * omega) * q[0], -(omega * omega) * q[1]),
        q_names=("x_m", "y_m"),
        v_names=("vx_mps", "vy_mps"),
        energy_fn=lambda q, v: 0.5 * (v[0] * v[0] + v[1] * v[1]) + 0.5 * omega * omega * (q[0] * q[0] + q[1] * q[1]),
        sample_count=sample_count,
    )


def _sim_charged_selector(duration_s: float = 1.0e-6, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_field = validate_finite(params.get("e_field_v_per_m", 1.0e4), "e_field_v_per_m")
    b_field = validate_finite(params.get("b_field_t", 0.2), "b_field_t", positive=True)
    q_over_m = validate_finite(params.get("q_over_m", 9.5788e7), "q_over_m")
    if q_over_m == 0.0:
        raise ValueError("q_over_m must be non-zero")
    vx0 = validate_finite(params.get("vx0_mps", e_field / b_field), "vx0_mps")
    vy0 = validate_finite(params.get("vy0_mps", 0.0), "vy0_mps")

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        x, y, vx, vy = s
        del x, y
        # E along +y, B along +z => F_x = q*vy*B, F_y = q*(E - vx*B)
        ax = q_over_m * vy * b_field
        ay = q_over_m * (e_field - vx * b_field)
        return (vx, vy, ax, ay)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, vx0, vy0),
        rhs=rhs,
        state_names=("x_m", "y_m", "vx_mps", "vy_mps"),
        invariant_fn=lambda _t, s: 0.5 * (s[2] * s[2] + s[3] * s[3]) - q_over_m * e_field * s[1],
        sample_count=sample_count,
    )


def _sim_three_mass_chain(duration_s: float = 10.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    k = validate_finite(params.get("spring_k", 10.0), "spring_k", positive=True)
    m = validate_finite(params.get("mass_kg", 1.0), "mass_kg", positive=True)
    x1_0 = validate_finite(params.get("x1_0", 0.5), "x1_0")
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(x1_0, 0.0, 0.0),
        v0=(0.0, 0.0, 0.0),
        accel_fn=lambda q: (
            (-2.0 * k * q[0] + k * q[1]) / m,
            (k * q[0] - 2.0 * k * q[1] + k * q[2]) / m,
            (k * q[1] - 2.0 * k * q[2]) / m,
        ),
        q_names=("x1_m", "x2_m", "x3_m"),
        v_names=("v1_mps", "v2_mps", "v3_mps"),
        energy_fn=lambda q, v: (
            0.5 * m * sum(vi * vi for vi in v)
            + 0.5 * k * (q[0] ** 2 + (q[1] - q[0]) ** 2 + (q[2] - q[1]) ** 2 + q[2] ** 2)
        ),
        sample_count=sample_count,
    )


def _sim_arrhenius_ramp(duration_s: float = 100.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    a_pre = validate_finite(params.get("pre_exponential", 1.0e8), "pre_exponential", positive=True)
    ea = validate_finite(params.get("activation_energy_j_per_mol", 65000.0), "activation_energy_j_per_mol", positive=True)
    t0 = validate_finite(params.get("t0_k", 290.0), "t0_k", positive=True)
    ramp = validate_finite(params.get("ramp_k_per_s", 0.8), "ramp_k_per_s", nonnegative=True)

    def rhs(t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        conc, prod = s
        temp = t0 + ramp * t
        rate = a_pre * math.exp(-ea / (8.314462618 * temp)) * conc
        return (-rate, rate)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(1.0, 0.0),
        rhs=rhs,
        state_names=("reactant", "product"),
        invariant_fn=lambda _t, s: s[0] + s[1],
        sample_count=sample_count,
    )


def _sim_adiabatic_expansion(duration_s: float = 1.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v0 = validate_finite(params.get("v0_m3", 1.0e-3), "v0_m3", positive=True)
    v_dot = validate_finite(params.get("expansion_rate_m3_per_s", 1.0e-3), "expansion_rate_m3_per_s", positive=True)
    p0 = validate_finite(params.get("p0_pa", 1.0e5), "p0_pa", positive=True)
    gamma = validate_finite(params.get("gamma", 1.4), "gamma", positive=True)
    if gamma <= 1.0:
        raise ValueError("gamma must be > 1.0")
    pv_gamma0 = p0 * (v0**gamma)

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        vol, pres, work = s
        dp = -gamma * pres * v_dot / vol
        dw = pres * v_dot
        return (v_dot, dp, dw)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(v0, p0, 0.0),
        rhs=rhs,
        state_names=("volume_m3", "pressure_pa", "work_j"),
        invariant_fn=lambda _t, s: s[1] * (s[0] ** gamma) - pv_gamma0,
        sample_count=sample_count,
    )


def _sim_mutation_selection(duration_s: float = 200.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    mu = validate_finite(params.get("mutation_rate", 1.0e-4), "mutation_rate", nonnegative=True)
    s_coeff = validate_finite(params.get("selection_coeff", 0.1), "selection_coeff", positive=True)
    q0 = validate_finite(params.get("q0", 0.1), "q0", nonnegative=True)
    if q0 > 1.0:
        raise ValueError("q0 must be <= 1.0")

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        q = st[0]
        dq = mu * (1.0 - q) - s_coeff * q * q * (1.0 - q)
        return (dq,)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(q0,),
        rhs=rhs,
        state_names=("allele_freq",),
        sample_count=sample_count,
    )


def _sim_seismic_ray(duration_s: float = 5.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v0 = validate_finite(params.get("v0_mps", 3000.0), "v0_mps", positive=True)
    grad = validate_finite(params.get("velocity_gradient_per_s", 0.5), "velocity_gradient_per_s", positive=True)
    angle_deg = validate_finite(params.get("takeoff_angle_deg", 30.0), "takeoff_angle_deg", positive=True)
    if angle_deg >= 90.0:
        raise ValueError("takeoff_angle_deg must be < 90")
    theta0 = math.radians(angle_deg)
    ray_param = math.sin(theta0) / v0

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        _x, z, theta = st
        vel = v0 + grad * z
        return (vel * math.sin(theta), vel * math.cos(theta), grad * math.sin(theta))

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, theta0),
        rhs=rhs,
        state_names=("x_m", "z_m", "theta_rad"),
        invariant_fn=lambda _t, st: math.sin(st[2]) / (v0 + grad * st[1]) - ray_param,
        sample_count=sample_count,
    )


EXAM_SIM_CATALOG = {
    "atwood_incline_motion": _sim_atwood_incline,
    "conical_pendulum_3d": _sim_conical_pendulum,
    "charged_particle_selector": _sim_charged_selector,
    "coupled_three_mass_chain": _sim_three_mass_chain,
    "arrhenius_temperature_ramp": _sim_arrhenius_ramp,
    "carnot_adiabatic_expansion": _sim_adiabatic_expansion,
    "mutation_selection_dynamics": _sim_mutation_selection,
    "seismic_ray_layered_medium": _sim_seismic_ray,
}


def simulate_exam_system(
    system_id: str,
    *,
    duration_s: float | None = None,
    steps: int | None = None,
    sample_count: int = 0,
    **params: Any,
) -> dict[str, Any]:
    """Dispatch a generalized exam-science discrete simulation by system_id."""
    if system_id not in EXAM_SIM_CATALOG:
        raise ValueError(f"unknown system_id: {system_id}")
    kwargs = dict(params)
    kwargs["sample_count"] = sample_count
    if duration_s is not None:
        kwargs["duration_s"] = duration_s
    if steps is not None:
        kwargs["steps"] = steps
    return EXAM_SIM_CATALOG[system_id](**kwargs)
