"""Discrete second-order joint steps for the underdamped and critical arms.

Integrates the printed second-order equation with RK4 and compares the
trajectory with the vendored closed form. Settling uses the printed
+/- 2 degree band. The arms are not animated.
"""

from __future__ import annotations

from typing import Any

from .rk4 import rk4_step
from .simulation_inputs import validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference


def _integrate(zeta: float, duration_s: float, steps: int, joint) -> dict[str, Any]:
    omega = joint.NATURAL_FREQUENCY_RAD_S
    target = joint.TARGET_DEG
    band = joint.TOLERANCE_DEG
    dt = duration_s / steps
    theta = 0.0
    rate = 0.0
    peak = theta
    first = None
    last_outside = 0.0
    max_error = 0.0

    def rhs(_time, state):
        angle, speed = state
        accel = omega * omega * (target - angle) - 2.0 * zeta * omega * speed
        return (speed, accel)

    for i in range(steps + 1):
        time_s = i * dt
        closed = joint.joint_step_angle(time_s, zeta)
        max_error = max(max_error, abs(theta - closed))
        peak = max(peak, theta)
        inside = abs(theta - target) <= band
        if inside and first is None:
            first = time_s
        if not inside:
            last_outside = time_s
        if i < steps:
            theta, rate = rk4_step(rhs, time_s, (theta, rate), dt)
    if first is None:
        raise ValueError("discrete step did not enter the tolerance band")
    return {
        "peak_deg": peak,
        "first_band_entry_s": first,
        "settling_time_s": last_outside + dt,
        "max_closed_form_error_deg": max_error,
        "final_deg": theta,
    }


def simulate_joint_step(*, duration_s: float = 2.0, steps: int = 2000) -> dict[str, Any]:
    n_steps = validate_positive_int(steps, "steps")
    joint = load_ssis_reference("joint_step")
    under = _integrate(joint.UNDERDAMPED_ZETA, duration_s, n_steps, joint)
    critical = _integrate(joint.CRITICAL_ZETA, duration_s, n_steps, joint)
    return {
        "underdamped": under,
        "critical": critical,
        "underdamped_arrives_sooner": under["first_band_entry_s"] < critical["settling_time_s"],
        "underdamped_settles_later": under["settling_time_s"] > critical["settling_time_s"],
        "critical_has_no_overshoot": critical["peak_deg"] <= joint.TARGET_DEG + 1.0e-6,
        "animation_played": False,
    }
