"""Impulse response of a hanging play target (github.io #1175).

The virtual-boxing slice strikes an inanimate hanging target (sandbag /
pad), never a person.  This layer owns only the numerical swing: a
damped pendulum

    theta'' = -(g / L) sin(theta) - 2 * zeta * sqrt(g / L) * theta'

started by one impulse ``J`` at the bob, so ``omega(0) = J / (m L)``.
Input capture (hand / mouse / touch / keyboard), safety notices,
cooldown between strikes and score presentation belong to the
assembly; BrowserTestKit ``play_ops`` judges recorded traces against
the acceptance contract.  This module produces the deterministic
trace such a session would record.

Safety shaping is explicit and caller-declared, not tuned on a real
device: a contact below ``min_impulse_n_s`` is not registered and
does not move the target, an impulse above ``max_impulse_n_s`` is
capped before it reaches the pendulum, and ``reduced_motion`` scales
the initial angular velocity by ``reduced_motion_factor``.  The
defaults are provisional placeholders for synthetic verification;
real-hand thresholds remain unverified (github.io #1175).
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int

_MAX_STEPS = 200_000


def simulate_play_impulse(
    duration_s: float = 4.0,
    steps: int = 4000,
    *,
    impulse_n_s: float = 6.0,
    mass_kg: float = 10.0,
    length_m: float = 1.0,
    gravity_m_s2: float = 9.80665,
    damping_ratio: float = 0.08,
    min_impulse_n_s: float = 1.0,
    max_impulse_n_s: float = 20.0,
    reduced_motion: bool = False,
    reduced_motion_factor: float = 0.35,
    sample_count: int = 121,
) -> dict[str, Any]:
    """Swing a hanging target from one capped impulse.

    ``score`` is the capped impulse as a percentage of the cap, so it
    is monotone in the applied impulse and saturates instead of
    rewarding ever harder strikes.  Samples carry ``time_s``,
    ``angle_deg`` and ``angular_velocity_deg_s`` for direct drawing.
    """
    duration = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    if n_steps > _MAX_STEPS:
        raise ValueError(f"steps must be <= {_MAX_STEPS}")
    impulse = validate_finite(impulse_n_s, "impulse_n_s", nonnegative=True)
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    gravity = validate_finite(gravity_m_s2, "gravity_m_s2", positive=True)
    zeta = validate_finite(damping_ratio, "damping_ratio", nonnegative=True)
    min_impulse = validate_finite(
        min_impulse_n_s, "min_impulse_n_s", nonnegative=True)
    max_impulse = validate_finite(
        max_impulse_n_s, "max_impulse_n_s", positive=True)
    if max_impulse < min_impulse:
        raise ValueError("max_impulse_n_s must be >= min_impulse_n_s")
    factor = validate_finite(
        reduced_motion_factor, "reduced_motion_factor", nonnegative=True)
    if factor > 1.0:
        raise ValueError("reduced_motion_factor must be <= 1")
    if not isinstance(reduced_motion, bool):
        raise ValueError("reduced_motion must be a bool")
    n_samples = validate_positive_int(sample_count, "sample_count")

    registered = impulse >= min_impulse and impulse > 0.0
    capped = registered and impulse > max_impulse
    applied = min(impulse, max_impulse) if registered else 0.0
    omega = applied / (mass * length)
    if reduced_motion:
        omega *= factor
    theta = 0.0
    omega0 = math.sqrt(gravity / length)

    def accel(angle: float, rate: float) -> float:
        return -omega0 * omega0 * math.sin(angle) - 2.0 * zeta * omega0 * rate

    dt = duration / n_steps
    sample_every = max(1, n_steps // max(1, n_samples - 1))
    rows: list[dict[str, Any]] = []
    peak_angle = 0.0
    peak_time = 0.0
    for step in range(n_steps + 1):
        time_s = step * dt
        angle_deg = math.degrees(theta)
        if abs(angle_deg) > peak_angle:
            peak_angle = abs(angle_deg)
            peak_time = time_s
        if step % sample_every == 0 or step == n_steps:
            rows.append({
                "time_s": time_s,
                "angle_deg": angle_deg,
                "angular_velocity_deg_s": math.degrees(omega),
            })
        if step == n_steps:
            break
        # Classical RK4 on (theta, omega); deterministic, no wall clock.
        k1_t, k1_o = omega, accel(theta, omega)
        k2_t, k2_o = omega + 0.5 * dt * k1_o, accel(
            theta + 0.5 * dt * k1_t, omega + 0.5 * dt * k1_o)
        k3_t, k3_o = omega + 0.5 * dt * k2_o, accel(
            theta + 0.5 * dt * k2_t, omega + 0.5 * dt * k2_o)
        k4_t, k4_o = omega + dt * k3_o, accel(
            theta + dt * k3_t, omega + dt * k3_o)
        theta += dt * (k1_t + 2.0 * k2_t + 2.0 * k3_t + k4_t) / 6.0
        omega += dt * (k1_o + 2.0 * k2_o + 2.0 * k3_o + k4_o) / 6.0

    return {
        "duration_s": duration,
        "steps": n_steps,
        "registered": registered,
        "capped": capped,
        "impulse_n_s": impulse,
        "applied_impulse_n_s": applied,
        "score": 100.0 * applied / max_impulse,
        "reduced_motion": reduced_motion,
        "peak_angle_deg": peak_angle,
        "peak_time_s": peak_time,
        "final_angle_deg": math.degrees(theta),
        "samples": numbered_observations(rows),
    }
