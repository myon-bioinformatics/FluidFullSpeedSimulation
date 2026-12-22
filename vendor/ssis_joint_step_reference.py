"""Second-order joint step closed form for the underdamped and critical arms.

Source: https://x.com/ahm3dhub/status/2134931952440410349

The clip prints a second-order simulation with natural frequency 10 rad/s.
One arm is underdamped, zeta = 0.3. The other is critically damped, zeta = 1.
Both start at 0 degrees and are commanded to 90 degrees, with a +/- 2 degree
tolerance.

    theta'' + 2 zeta omega_n theta' + omega_n^2 theta = omega_n^2 * 90

The error theta - 90 satisfies the homogeneous equation already solved by
``ssislib.math_primitives.damped_second_order_state``. This module does not
reimplement that solver, the driven oscillator, or the RLC response.

Printed labels, rounded from this closed form:
- underdamped peak 123.5 degrees
- underdamped first enters the band at 0.19 s and settles at 1.12 s
- critically damped has no overshoot and settles at 0.57 s

Aoi owns the identity checks. No arm animation.
"""

from __future__ import annotations

import math

from ssislib.math_primitives import damped_second_order_state
from ssislib.vacuum_validation import _finite

__all__ = (
    "CRITICAL_ZETA",
    "NATURAL_FREQUENCY_RAD_S",
    "TARGET_DEG",
    "TOLERANCE_DEG",
    "UNDERDAMPED_ZETA",
    "joint_step_angle",
    "joint_step_facts",
    "joint_step_metrics",
    "underdamped_peak_deg",
)

NATURAL_FREQUENCY_RAD_S = 10.0
TARGET_DEG = 90.0
TOLERANCE_DEG = 2.0
UNDERDAMPED_ZETA = 0.3
CRITICAL_ZETA = 1.0


def joint_step_angle(
    time_s,
    damping_ratio,
    *,
    natural_frequency_rad_s=NATURAL_FREQUENCY_RAD_S,
    target_deg=TARGET_DEG,
) -> float:
    """Return the joint angle in degrees for a rest-to-target second-order step."""
    t = _finite(time_s, "time_s", nonnegative=True)
    zeta = _finite(damping_ratio, "damping_ratio", nonnegative=True)
    omega = _finite(natural_frequency_rad_s, "natural_frequency_rad_s", positive=True)
    target = _finite(target_deg, "target_deg")
    error, _, _ = damped_second_order_state(-target, 0.0, zeta * omega, omega, t)
    return target + error


def underdamped_peak_deg(
    *,
    damping_ratio=UNDERDAMPED_ZETA,
    target_deg=TARGET_DEG,
) -> float:
    """Return the first overshoot peak of an underdamped step, in degrees."""
    zeta = _finite(damping_ratio, "damping_ratio", positive=True)
    target = _finite(target_deg, "target_deg")
    if zeta >= 1.0:
        raise ValueError("peak overshoot requires damping_ratio < 1")
    overshoot = math.exp(-zeta * math.pi / math.sqrt(1.0 - zeta * zeta))
    return target * (1.0 + overshoot)


def _band_times(damping_ratio: float, *, step_s: float = 0.001, horizon_s: float = 4.0):
    target = TARGET_DEG
    band = TOLERANCE_DEG
    first = None
    last_outside = 0.0
    steps = int(horizon_s / step_s)
    for i in range(steps + 1):
        time_s = i * step_s
        inside = abs(joint_step_angle(time_s, damping_ratio) - target) <= band
        if inside and first is None:
            first = time_s
        if not inside:
            last_outside = time_s
    if first is None:
        raise ValueError("step did not enter the tolerance band")
    return first, last_outside + step_s


def joint_step_metrics(damping_ratio) -> dict[str, float | str | bool]:
    """Return regime, peak, first band entry, and +/- 2 degree settling time."""
    zeta = _finite(damping_ratio, "damping_ratio", nonnegative=True)
    first, settled = _band_times(zeta)
    peak = TARGET_DEG
    overshoot = False
    if zeta < 1.0:
        peak = underdamped_peak_deg(damping_ratio=zeta)
        overshoot = True
    _, _, regime = damped_second_order_state(
        -TARGET_DEG, 0.0, zeta * NATURAL_FREQUENCY_RAD_S, NATURAL_FREQUENCY_RAD_S, 0.0
    )
    return {
        "damping_ratio": zeta,
        "regime": regime,
        "peak_deg": peak,
        "overshoot": overshoot,
        "first_band_entry_s": first,
        "settling_time_s": settled,
    }


def joint_step_facts() -> dict[str, str | float | bool]:
    """Return the printed joint-step labels and the closed-form owners."""
    under = joint_step_metrics(UNDERDAMPED_ZETA)
    critical = joint_step_metrics(CRITICAL_ZETA)
    return {
        "kind": "joint-step",
        "equation": "theta'' + 2 zeta omega_n theta' + omega_n^2 theta = omega_n^2 * target",
        "natural_frequency_rad_s": NATURAL_FREQUENCY_RAD_S,
        "target_deg": TARGET_DEG,
        "tolerance_deg": TOLERANCE_DEG,
        "underdamped_zeta": UNDERDAMPED_ZETA,
        "critical_zeta": CRITICAL_ZETA,
        "printed_underdamped_peak_deg": 123.5,
        "printed_underdamped_first_entry_s": 0.19,
        "printed_underdamped_settling_s": 1.12,
        "printed_critical_settling_s": 0.57,
        "underdamped_peak_deg": under["peak_deg"],
        "underdamped_settles_later": under["settling_time_s"] > critical["settling_time_s"],
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
