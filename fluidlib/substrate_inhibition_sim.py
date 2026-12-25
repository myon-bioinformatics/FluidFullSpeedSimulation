"""Discrete-time RK4 simulation for Haldane substrate-inhibition enzyme kinetics."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_substrate_inhibition(
    duration_s: float = 5.0,
    steps: int = 1000,
    *,
    s0: float = 4.0,
    v_max: float = 1.0,
    k_m: float = 0.2,
    k_si: float = 2.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Haldane substrate-inhibited kinetics dS/dt = -Vmax*S/(Km + S + S^2/Ksi) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    s_init = validate_finite(s0, "s0", positive=True)
    vmax = validate_finite(v_max, "v_max", positive=True)
    km = validate_finite(k_m, "k_m", positive=True)
    ksi = validate_finite(k_si, "k_si", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    s = s_init
    p = 0.0
    max_mass_error = 0.0

    def _rate(sub: float) -> float:
        sub_c = max(sub, 0.0)
        return (vmax * sub_c) / (km + sub_c + (sub_c * sub_c) / ksi)

    peak_rate = _rate(s)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "substrate": s, "product": p, "rate": peak_rate})

    for step in range(1, n_steps + 1):
        r1 = _rate(s)
        r2 = _rate(s - 0.5 * dt * r1)
        r3 = _rate(s - 0.5 * dt * r2)
        r4 = _rate(s - dt * r3)

        ds = -(dt / 6.0) * (r1 + 2.0 * r2 + 2.0 * r3 + r4)
        s += ds
        p -= ds

        cur_rate = _rate(s)
        peak_rate = max(peak_rate, cur_rate)
        max_mass_error = max(max_mass_error, abs((s + p) - s_init))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "substrate": s,
                    "product": p,
                    "rate": cur_rate,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "substrate": s,
        "product": p,
        "peak_rate": peak_rate,
        "max_mass_error": max_mass_error,
        "samples": numbered_observations(samples),
    }
