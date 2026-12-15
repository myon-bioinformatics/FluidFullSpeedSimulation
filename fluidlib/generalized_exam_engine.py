"""Shared RK4 / Velocity-Verlet drivers for generalized exam-science simulations.

Wave modules (``fluidlib/generalized_exam_wave_*.py``) import the drivers from
here instead of from ``generalized_exam_suite`` so that the suite can discover
and import wave modules without a circular import.
"""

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
    inv0 = validate_finite(invariant_fn(0.0, state), "initial_invariant") if invariant_fn is not None else None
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
        if invariant_fn is not None and inv0 is not None:
            inv_now = validate_finite(invariant_fn(t_next, state), "invariant")
            max_inv_err = max(max_inv_err, validate_finite(abs(inv_now - inv0), "invariant_error"))
        if step in sample_idx:
            row = {"time_s": t_next}
            row.update({name: val for name, val in zip(state_names, state)})
            samples.append(row)

    result: dict[str, Any] = {name: val for name, val in zip(state_names, state)}
    result["max_invariant_error"] = max_inv_err if inv0 is not None else None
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
    e0 = validate_finite(energy_fn(q, v), "initial_energy")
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

        e_now = validate_finite(energy_fn(q, v), "energy")
        max_err = max(max_err, validate_finite(abs(e_now - e0), "energy_error"))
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
