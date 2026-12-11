"""Event-aware discrete-time simulation for an inelastic bouncing ball under gravity."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


def simulate_bouncing_ball(
    duration_s: float = 6.0,
    steps: int = 3000,
    *,
    height_m: float = 5.0,
    restitution: float = 0.8,
    g_mps2: float = 9.8,
    mass_kg: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Simulate a bouncing ball with exact sub-step ground impact and restitution."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    y = _validate_finite(height_m, "height_m", positive=True)
    e = _validate_finite(restitution, "restitution", nonnegative=True)
    if e >= 1.0:
        raise ValueError("restitution must be < 1")
    g = _validate_finite(g_mps2, "g_mps2", positive=True)
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    v = 0.0
    bounce_count = 0
    e0 = m * g * y
    dissipated_j = 0.0
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "height_m": y,
                "velocity_mps": v,
                "mechanical_energy_j": e0,
                "dissipated_energy_j": dissipated_j,
            }
        )

    for step in range(1, n_steps + 1):
        rem = dt
        while rem > 0.0:
            # A settled ball is supported by the ground, not in free fall.
            if y == 0.0 and v == 0.0:
                break
            y_next = y + v * rem - 0.5 * g * rem * rem
            # Resolve an impact on the grid boundary in this step as well.
            if y_next > 0.0:
                y = y_next
                v = v - g * rem
                rem = 0.0
            else:
                disc = max(0.0, v * v + 2.0 * g * y)
                t_hit = (v + math.sqrt(disc)) / g
                t_hit = max(0.0, min(rem, t_hit))
                v_impact = v - g * t_hit
                ke_before = 0.5 * m * v_impact * v_impact
                v_after = -e * v_impact
                ke_after = 0.5 * m * v_after * v_after
                dissipated_j += ke_before - ke_after
                bounce_count += 1
                y = 0.0
                v = v_after
                if abs(v) < 1e-6:
                    v = 0.0
                    rem = 0.0
                else:
                    rem -= t_hit

        mech_e = 0.5 * m * v * v + m * g * y
        max_energy_error = max(max_energy_error, abs((mech_e + dissipated_j) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "height_m": y,
                    "velocity_mps": v,
                    "mechanical_energy_j": mech_e,
                    "dissipated_energy_j": dissipated_j,
                }
            )

    mech_f = 0.5 * m * v * v + m * g * y
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "height_m": y,
        "velocity_mps": v,
        "bounce_count": bounce_count,
        "initial_energy_j": e0,
        "mechanical_energy_j": mech_f,
        "dissipated_energy_j": dissipated_j,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
