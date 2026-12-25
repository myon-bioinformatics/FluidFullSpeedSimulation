"""Discrete swing-pump acceptance (still, no animation).

The rider stands at the bottom and crouches at the turning point. Closed
forms come from the vendored SSIS ``swing_pump_reference``. Each cycle is
one named state. There is no interpolated swing and no animation.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from .ssis_fresnel_afir_bind import bind_ssis_package_imports

ROOT = Path(__file__).resolve().parents[1]
VENDOR_PATH = ROOT / "vendor/ssis_swing_pump_reference.py"

DEFAULT_LENGTH_M = 2.0
DEFAULT_DELTA_M = 0.2
DEFAULT_THETA0_RAD = 0.15
DEFAULT_CYCLES = 5


def _ssis():
    bind_ssis_package_imports()
    gravity_name = "ssislib.archimedes_buoyancy_reference"
    if gravity_name not in sys.modules:
        gravity = types.ModuleType(gravity_name)
        gravity.STANDARD_GRAVITY_MPS2 = 9.80665
        sys.modules[gravity_name] = gravity
    return load_cli_args().load_vendored("ffss_ssis_swing_pump", VENDOR_PATH)


def simulate_swing_pump(
    *,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float = DEFAULT_DELTA_M,
    theta0_rad: float = DEFAULT_THETA0_RAD,
    cycles: int = DEFAULT_CYCLES,
) -> dict[str, Any]:
    """Stand at the bottom once per cycle and record the turning amplitude."""
    ref = _ssis()
    if type(cycles) is not int or cycles < 1:
        raise ValueError("cycles must be an integer >= 1")
    amplitude = float(theta0_rad)
    frames = []
    max_speed_error = 0.0
    max_angle_error = 0.0
    for cycle in range(1, cycles + 1):
        bottom = float(ref.pendulum_speed(0.0, amplitude, length_m=length_m))
        stood = float(ref.stand_speed(bottom, length_m, delta_length_m))
        expect_stood = bottom * float(ref.length_ratio(length_m, delta_length_m))
        max_speed_error = max(max_speed_error, abs(stood - expect_stood))
        turning = float(ref.small_angle_turning(
            amplitude, 0.0, length_m=length_m, delta_length_m=delta_length_m))
        closed = float(ref.amplitude_after_cycles(
            cycle, theta0_rad=theta0_rad, length_m=length_m, delta_length_m=delta_length_m))
        max_angle_error = max(max_angle_error, abs(turning - closed))
        # Crouching at the turning point leaves the angle and restores the length.
        amplitude = turning
        frames.append({
            "cycle": cycle,
            "bottom_speed_mps": bottom,
            "stood_speed_mps": stood,
            "amplitude_rad": amplitude,
        })
    top_stand = float(ref.small_angle_turning(
        theta0_rad, theta0_rad, length_m=length_m, delta_length_m=delta_length_m))
    return {
        "length_m": length_m,
        "delta_length_m": delta_length_m,
        "theta0_rad": theta0_rad,
        "cycles": cycles,
        "frames": frames,
        "amplitude_rad": amplitude,
        "amplitude_ratio": amplitude / theta0_rad,
        "max_speed_error": max_speed_error,
        "max_angle_error": max_angle_error,
        "top_stand_amplitude_rad": top_stand,
        "top_stand_unchanged": abs(top_stand - theta0_rad) < 1e-12,
        "doubled": amplitude >= 2.0 * theta0_rad,
        "cycles_to_exceed_double": int(ref.cycles_to_exceed_double(
            theta0_rad=theta0_rad, length_m=length_m, delta_length_m=delta_length_m)),
    }
