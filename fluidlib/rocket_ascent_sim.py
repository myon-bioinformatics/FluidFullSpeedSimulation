"""Discrete-time RK4 simulation for vertical rocket ascent with variable mass."""

from typing import Any

from .exam_science_common import EXAM_GRAVITY_MPS2
from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_rocket_ascent(
    duration_s: float = 40.0,
    steps: int = 2000,
    *,
    initial_mass_kg: float = 1000.0,
    dry_mass_kg: float = 200.0,
    exhaust_vel_mps: float = 2500.0,
    burn_rate_kg_s: float = 20.0,
    g_mps2: float = EXAM_GRAVITY_MPS2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate vertical variable-mass rocket ascent and coasting via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    m0 = validate_finite(initial_mass_kg, "initial_mass_kg", positive=True)
    md = validate_finite(dry_mass_kg, "dry_mass_kg", positive=True)
    if md >= m0:
        raise ValueError("dry_mass_kg must be < initial_mass_kg")
    vex = validate_finite(exhaust_vel_mps, "exhaust_vel_mps", positive=True)
    mdot = validate_finite(burn_rate_kg_s, "burn_rate_kg_s", positive=True)
    g = validate_finite(g_mps2, "g_mps2", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    t_burn = (m0 - md) / mdot
    dt = t_end / n_steps
    h = 0.0
    v = 0.0

    def _mass(time: float) -> float:
        return max(md, m0 - mdot * time)

    def _deriv(time: float, vel: float) -> tuple[float, float]:
        if time < t_burn:
            m_cur = _mass(time)
            acc = (mdot * vex) / m_cur - g
        else:
            acc = -g
        return vel, acc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "altitude_m": h, "velocity_mps": v, "mass_kg": m0})

    for step in range(1, n_steps + 1):
        h, v = rk4_step(lambda t, s: _deriv(t, s[1]), (step - 1) * dt, (h, v), dt)

        if step in sample_idx:
            t_cur = step * dt
            samples.append(
                {
                    "time_s": t_cur,
                    "altitude_m": h,
                    "velocity_mps": v,
                    "mass_kg": _mass(t_cur),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "altitude_m": h,
        "velocity_mps": v,
        "mass_kg": _mass(t_end),
        "samples": numbered_observations(samples),
    }
