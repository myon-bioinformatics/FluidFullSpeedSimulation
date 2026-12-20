"""Discrete tennis-racket / intermediate-axis acceptance (still samples).

Integrates torque-free Euler equations with the vendored SSIS RHS and RK4.
``rigid_body_6dof_sim`` is pose/SO(3) acceptance and is not this integrator.
Closed forms, the video-axis map, growth rate, |L| and rotational energy
come from ``tennis_racket_reference`` (exact blob pin). The 1% nudge is a
model parameter, not a printed video measurement. Standard library only;
no animation.
"""

from __future__ import annotations

import math
import sys
import types
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

ROOT = Path(__file__).resolve().parents[1]
TENNIS_VENDOR_PATH = ROOT / "vendor/ssis_tennis_racket_reference.py"
RIGID_VENDOR_PATH = ROOT / "vendor/ssis_rigid_body_6dof_reference.py"

# Documented model values. I1,I2,I3 and 2 turns/s are on-screen labels.
# The 1% nudge is a model parameter; the caption value is not printed.
DEFAULT_DT_S = 0.001
DEFAULT_STEPS = 8000
DEFAULT_NUDGE_FRACTION = 0.01
DEFAULT_L_TOL = 1e-8
DEFAULT_KE_TOL = 1e-8
DEFAULT_STABLE_TILT_DEG = 5.0
DEFAULT_FLIP_TILT_DEG = 170.0
AXIS_MAP = {
    1: {"body_rate": "p", "inertia": "Ix", "role": "crossbar / stable min"},
    2: {"body_rate": "q", "inertia": "Iy", "role": "intermediate / unstable"},
    3: {"body_rate": "r", "inertia": "Iz", "role": "handle / stable max"},
}


def _finite_ssis(value, name, *, positive=False, nonnegative=False):
    """Same contract as ``ssislib.vacuum_validation._finite`` (import wiring)."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0 or nonnegative and value < 0:
        raise ValueError(f"{name} is out of range")
    return float(value)


def _bind_ssis_package_imports() -> None:
    """Expose flat vendor files under the ``ssislib.*`` names the SSIS source imports."""
    if "ssislib" not in sys.modules:
        pkg = types.ModuleType("ssislib")
        pkg.__path__ = []  # type: ignore[attr-defined]
        sys.modules["ssislib"] = pkg

    vv_name = "ssislib.vacuum_validation"
    if vv_name not in sys.modules:
        vv = types.ModuleType(vv_name)
        vv._finite = _finite_ssis  # type: ignore[attr-defined]
        sys.modules[vv_name] = vv

    rigid_name = "ssislib.rigid_body_6dof_reference"
    if rigid_name not in sys.modules:
        existing = sys.modules.get("ffss_ssis_rigid_body_6dof")
        if existing is not None:
            sys.modules[rigid_name] = existing
        else:
            module = load_cli_args().load_vendored(
                "ffss_ssis_rigid_body_6dof",
                RIGID_VENDOR_PATH,
            )
            sys.modules[rigid_name] = module


def _ssis():
    _bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_tennis_racket",
        TENNIS_VENDOR_PATH,
    )


def _quat_normalize(q: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    n = math.sqrt(sum(c * c for c in q))
    if n == 0.0:
        raise ValueError("quaternion norm vanished")
    return (q[0] / n, q[1] / n, q[2] / n, q[3] / n)


def _rotate_body_to_space(
    quat: tuple[float, float, float, float],
    axis: tuple[float, float, float],
) -> tuple[float, float, float]:
    qw, qx, qy, qz = quat
    x, y, z = axis
    tx = 2.0 * (qy * z - qz * y)
    ty = 2.0 * (qz * x - qx * z)
    tz = 2.0 * (qx * y - qy * x)
    return (
        x + qw * tx + (qy * tz - qz * ty),
        y + qw * ty + (qz * tx - qx * tz),
        z + qw * tz + (qx * ty - qy * tx),
    )


def _angle_deg(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    na = math.sqrt(sum(c * c for c in a))
    nb = math.sqrt(sum(c * c for c in b))
    if na == 0.0 or nb == 0.0:
        raise ValueError("tilt axis or angular momentum vanished")
    cosine = sum(x * y for x, y in zip(a, b)) / (na * nb)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


BODY_AXES = {
    1: (1.0, 0.0, 0.0),
    2: (0.0, 1.0, 0.0),
    3: (0.0, 0.0, 1.0),
}


def _integrate_spin(
    ref,
    *,
    omega0: tuple[float, float, float],
    i1: float,
    i2: float,
    i3: float,
    dt: float,
    steps: int,
    sample_count: int,
) -> dict[str, Any]:
    mapped = ref.video_axes_to_body_rates(
        omega0[0], omega0[1], omega0[2], i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
    )
    l0 = ref.torque_free_angular_momentum(
        omega0[0], omega0[1], omega0[2], i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
    )
    ke0 = ref.torque_free_rotational_energy_j(
        omega0[0], omega0[1], omega0[2], i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
    )
    l_inertial = (
        l0["l1_kg_m2_s"],
        l0["l2_kg_m2_s"],
        l0["l3_kg_m2_s"],
    )

    def rhs(_t: float, state: tuple[float, ...]) -> tuple[float, ...]:
        w1, w2, w3, qw, qx, qy, qz = state
        rates = ref.tennis_racket_euler_omega_dot(
            w1, w2, w3, i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
        )
        p = rates["p_rad_s"]
        q = rates["q_rad_s"]
        r = rates["r_rad_s"]
        return (
            rates["omega1_dot_rad_s2"],
            rates["omega2_dot_rad_s2"],
            rates["omega3_dot_rad_s2"],
            0.5 * (-qx * p - qy * q - qz * r),
            0.5 * (qw * p + qy * r - qz * q),
            0.5 * (qw * q + qz * p - qx * r),
            0.5 * (qw * r + qx * q - qy * p),
        )

    state = (omega0[0], omega0[1], omega0[2], 1.0, 0.0, 0.0, 0.0)
    path = []
    max_l_error = 0.0
    max_ke_error = 0.0
    max_tilt = {1: 0.0, 2: 0.0, 3: 0.0}
    omega2_sign_changes: list[float] = []
    prev_omega2 = omega0[1]
    omega2_min = omega0[1]
    omega2_max = omega0[1]

    for step in range(steps + 1):
        t = step * dt
        w1, w2, w3 = state[0], state[1], state[2]
        quat = _quat_normalize((state[3], state[4], state[5], state[6]))
        momentum = ref.torque_free_angular_momentum(
            w1, w2, w3, i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
        )
        energy = ref.torque_free_rotational_energy_j(
            w1, w2, w3, i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3
        )
        tilts = {}
        for axis, body in BODY_AXES.items():
            inertial = _rotate_body_to_space(quat, body)
            tilts[axis] = _angle_deg(inertial, l_inertial)
            max_tilt[axis] = max(max_tilt[axis], tilts[axis])
        l_err = abs(momentum["l_magnitude_kg_m2_s"] - l0["l_magnitude_kg_m2_s"])
        ke_err = abs(energy["rotational_ke_j"] - ke0["rotational_ke_j"])
        max_l_error = max(max_l_error, l_err)
        max_ke_error = max(max_ke_error, ke_err)
        omega2_min = min(omega2_min, w2)
        omega2_max = max(omega2_max, w2)
        if step > 0 and prev_omega2 * w2 < 0.0:
            omega2_sign_changes.append(t)
        prev_omega2 = w2
        path.append({
            "step": step,
            "time_s": t,
            "omega1_rad_s": w1,
            "omega2_rad_s": w2,
            "omega3_rad_s": w3,
            "p_rad_s": w1,
            "q_rad_s": w2,
            "r_rad_s": w3,
            "tilt1_deg": tilts[1],
            "tilt2_deg": tilts[2],
            "tilt3_deg": tilts[3],
            "l_magnitude_kg_m2_s": momentum["l_magnitude_kg_m2_s"],
            "rotational_ke_j": energy["rotational_ke_j"],
            "l_error": l_err,
            "ke_error": ke_err,
        })
        if step < steps:
            advanced = rk4_step(rhs, t, state, dt)
            quat_next = _quat_normalize((advanced[3], advanced[4], advanced[5], advanced[6]))
            state = (advanced[0], advanced[1], advanced[2], *quat_next)

    picks = sorted(sample_indices(steps, sample_count))
    samples = [path[i] for i in picks]
    intervals = [
        omega2_sign_changes[i] - omega2_sign_changes[i - 1]
        for i in range(1, len(omega2_sign_changes))
    ]
    return {
        "mapped": mapped,
        "omega0": omega0,
        "path": path,
        "samples": samples,
        "l0": l0["l_magnitude_kg_m2_s"],
        "ke0": ke0["rotational_ke_j"],
        "max_l_error": max_l_error,
        "max_ke_error": max_ke_error,
        "max_tilt_deg": max_tilt,
        "omega2_sign_changes_s": omega2_sign_changes,
        "omega2_min": omega2_min,
        "omega2_max": omega2_max,
        "flip_intervals_s": intervals,
        "mean_flip_interval_s": (sum(intervals) / len(intervals)) if intervals else None,
        "omega2_reversed": omega2_min < 0.0 < omega2_max or (
            omega0[1] > 0.0 and omega2_min < 0.0
        ),
    }


def simulate_tennis_racket(
    *,
    i1_kg_m2: float | None = None,
    i2_kg_m2: float | None = None,
    i3_kg_m2: float | None = None,
    omega_rad_s: float | None = None,
    dt_s: float = DEFAULT_DT_S,
    steps: int = DEFAULT_STEPS,
    nudge_fraction: float = DEFAULT_NUDGE_FRACTION,
    sample_count: int = 5,
) -> dict[str, Any]:
    """Accept torque-free tennis-racket stills on a fixed RK4 grid."""
    ref = _ssis()
    i1 = validate_finite(
        ref.VIDEO_I1_KG_M2 if i1_kg_m2 is None else i1_kg_m2, "i1_kg_m2", positive=True
    )
    i2 = validate_finite(
        ref.VIDEO_I2_KG_M2 if i2_kg_m2 is None else i2_kg_m2, "i2_kg_m2", positive=True
    )
    i3 = validate_finite(
        ref.VIDEO_I3_KG_M2 if i3_kg_m2 is None else i3_kg_m2, "i3_kg_m2", positive=True
    )
    omega = validate_finite(
        ref.VIDEO_OMEGA_RAD_S if omega_rad_s is None else omega_rad_s,
        "omega_rad_s",
        positive=True,
    )
    dt = validate_finite(dt_s, "dt_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    if n_steps < 2:
        raise ValueError("steps must be at least 2")
    nudge_frac = validate_finite(nudge_fraction, "nudge_fraction", positive=True)
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    nudge = nudge_frac * omega

    axis_map = ref.video_axes_to_body_rates(0.0, omega, 0.0, i1_kg_m2=i1, i2_kg_m2=i2, i3_kg_m2=i3)
    growth = float(ref.intermediate_axis_growth_rate(i1, i2, i3, omega))
    stability = {
        axis: ref.principal_axis_spin_stability(i1, i2, i3, omega, spin_axis=axis)
        for axis in (1, 2, 3)
    }

    intermediate = _integrate_spin(
        ref,
        omega0=(nudge, omega, 0.0),
        i1=i1,
        i2=i2,
        i3=i3,
        dt=dt,
        steps=n_steps,
        sample_count=n_obs,
    )
    stable_1 = _integrate_spin(
        ref,
        omega0=(omega, nudge, 0.0),
        i1=i1,
        i2=i2,
        i3=i3,
        dt=dt,
        steps=n_steps,
        sample_count=n_obs,
    )
    stable_3 = _integrate_spin(
        ref,
        omega0=(0.0, nudge, omega),
        i1=i1,
        i2=i2,
        i3=i3,
        dt=dt,
        steps=n_steps,
        sample_count=n_obs,
    )

    printed_lambda = float(ref.VIDEO_LAMBDA_ROUNDED_S_INV)
    printed_flip = float(ref.VIDEO_FLIP_INTERVAL_S)
    mean_flip = intermediate["mean_flip_interval_s"]
    conservation_ok = (
        intermediate["max_l_error"] <= DEFAULT_L_TOL
        and intermediate["max_ke_error"] <= DEFAULT_KE_TOL
        and stable_1["max_l_error"] <= DEFAULT_L_TOL
        and stable_1["max_ke_error"] <= DEFAULT_KE_TOL
        and stable_3["max_l_error"] <= DEFAULT_L_TOL
        and stable_3["max_ke_error"] <= DEFAULT_KE_TOL
    )
    return {
        "i1_kg_m2": i1,
        "i2_kg_m2": i2,
        "i3_kg_m2": i3,
        "omega_rad_s": omega,
        "spin_turns_per_s": float(ref.VIDEO_SPIN_TURNS_PER_S),
        "dt_s": dt,
        "steps": n_steps,
        "nudge_fraction": nudge_frac,
        "nudge_rad_s": nudge,
        "nudge_is_model_parameter": True,
        "nudge_printed_on_video": False,
        "axis_map": AXIS_MAP,
        "mapped_axis2": axis_map,
        "lambda_s_inv": growth,
        "printed_lambda_s_inv": printed_lambda,
        "lambda_vs_printed": abs(growth - printed_lambda),
        "stability": stability,
        "axis1_stable": stability[1]["stable"] == 1.0,
        "axis2_unstable": stability[2]["unstable"] == 1.0,
        "axis3_stable": stability[3]["stable"] == 1.0,
        "intermediate": intermediate,
        "stable_1": stable_1,
        "stable_3": stable_3,
        "l_tolerance": DEFAULT_L_TOL,
        "ke_tolerance": DEFAULT_KE_TOL,
        "conservation_accepted": conservation_ok,
        "max_l_error": max(
            intermediate["max_l_error"], stable_1["max_l_error"], stable_3["max_l_error"]
        ),
        "max_ke_error": max(
            intermediate["max_ke_error"],
            stable_1["max_ke_error"],
            stable_3["max_ke_error"],
        ),
        "omega2_reversed": intermediate["omega2_reversed"],
        "axis2_max_tilt_deg": intermediate["max_tilt_deg"][2],
        "axis2_flipped": intermediate["max_tilt_deg"][2] >= DEFAULT_FLIP_TILT_DEG,
        "stable_tilt_tolerance_deg": DEFAULT_STABLE_TILT_DEG,
        "axis1_max_tilt_deg": stable_1["max_tilt_deg"][1],
        "axis3_max_tilt_deg": stable_3["max_tilt_deg"][3],
        "stable_axes_near_initial": (
            stable_1["max_tilt_deg"][1] <= DEFAULT_STABLE_TILT_DEG
            and stable_3["max_tilt_deg"][3] <= DEFAULT_STABLE_TILT_DEG
        ),
        "mean_flip_interval_s": mean_flip,
        "printed_flip_interval_s": printed_flip,
        "flip_vs_printed_s": (
            abs(mean_flip - printed_flip) if mean_flip is not None else None
        ),
        "ssis_source": str(getattr(ref, "__file__", "")),
        "rigid_source": str(RIGID_VENDOR_PATH),
    }


def omega_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of intermediate-axis spin rate versus time."""
    data = res if res is not None else simulate_tennis_racket(sample_count=0)
    path = data["intermediate"]["path"]
    stride = max(1, data["steps"] // 40)
    points = [(row["time_s"], row["omega2_rad_s"]) for row in path[::stride]]
    if points[-1] != (path[-1]["time_s"], path[-1]["omega2_rad_s"]):
        points.append((path[-1]["time_s"], path[-1]["omega2_rad_s"]))
    return {
        "title": "中間軸の自転角速度",
        "x_title": "t / s",
        "y_title": "ω2 / rad s⁻¹",
        "anchors": {"始点": points[0], "終点": points[-1]},
        "elements": [{"type": "polyline", "name": "omega2", "points": points}],
    }


def tilt_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of axis-2 tilt versus the conserved L direction."""
    data = res if res is not None else simulate_tennis_racket(sample_count=0)
    path = data["intermediate"]["path"]
    stride = max(1, data["steps"] // 40)
    points = [(row["time_s"], row["tilt2_deg"]) for row in path[::stride]]
    if points[-1] != (path[-1]["time_s"], path[-1]["tilt2_deg"]):
        points.append((path[-1]["time_s"], path[-1]["tilt2_deg"]))
    return {
        "title": "中間軸の傾き",
        "x_title": "t / s",
        "y_title": "tilt2 / deg",
        "anchors": {"始点": points[0], "終点": points[-1]},
        "elements": [{"type": "polyline", "name": "tilt2", "points": points}],
    }
