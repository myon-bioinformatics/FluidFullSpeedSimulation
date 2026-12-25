"""Optical-fiber propagation closed forms (stdlib only).

A uniform medium of refractive index ``n`` carries light at

    ``v = c / n``,

and a path of length ``L`` takes

    ``τ = L / v = n L / c``.

``c`` is the vacuum speed from ``maxwell_vacuum_reference``. This module
does not trace a ray, solve a waveguide mode, or separate group index from
phase index. The shorts print neither ``n`` nor ``L``.

The model pair ``n = 1.468`` and ``L = 8000 m`` is a labeled reproduction
value, not a measurement from the video and not a carrier calibration.
Wi-Fi hops, UTF-8, and message sealing are not optical closed forms.
"""

from __future__ import annotations

import math

from ssislib.maxwell_vacuum_reference import vacuum_light_speed_mps
from ssislib.vacuum_validation import _finite

MODEL_FIBER_INDEX = 1.468
MODEL_FIBER_LENGTH_M = 8000.0
SOURCE_LINE = "https://youtube.com/shorts/BijD7oEl7HM"


def _finite_result(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def medium_light_speed_mps(refractive_index: float, *, c_mps: float | None = None) -> float:
    """Return ``v = c / n`` [m/s]. ``n`` must be at least 1."""
    index = _finite(refractive_index, "refractive_index", positive=True)
    if index < 1.0:
        raise ValueError("refractive_index must be at least 1 for a material medium")
    speed = vacuum_light_speed_mps() if c_mps is None else _finite(c_mps, "c_mps", positive=True)
    velocity = _finite_result(speed / index, "medium_light_speed_mps")
    if velocity <= 0.0:
        raise ValueError("medium light speed must be representable as positive")
    return velocity


def propagation_delay_s(
    length_m: float,
    refractive_index: float,
    *,
    c_mps: float | None = None,
) -> float:
    """Return ``τ = n L / c`` [s] for a uniform path."""
    length = _finite(length_m, "length_m", nonnegative=True)
    speed = medium_light_speed_mps(refractive_index, c_mps=c_mps)
    delay = _finite_result(length / speed, "propagation_delay_s")
    if length > 0.0 and delay <= 0.0:
        raise ValueError("positive propagation delay is too small to represent")
    return delay


def propagation_rate_per_s(
    length_m: float,
    refractive_index: float,
    *,
    c_mps: float | None = None,
) -> float:
    """Return ``1 / τ = c / (n L)`` [1/s]. A zero-length path has no rate."""
    delay = propagation_delay_s(length_m, refractive_index, c_mps=c_mps)
    if delay <= 0.0:
        raise ValueError("propagation rate requires a positive path length")
    return _finite_result(1.0 / delay, "propagation_rate_per_s")


def model_fiber_delay_s() -> float:
    """Return the labeled model delay for ``n = 1.468`` and ``L = 8000 m``."""
    return propagation_delay_s(MODEL_FIBER_LENGTH_M, MODEL_FIBER_INDEX)


def model_fiber_rate_per_s() -> float:
    """Return ``1 / τ`` for the labeled model fiber hop."""
    return propagation_rate_per_s(MODEL_FIBER_LENGTH_M, MODEL_FIBER_INDEX)


def fiber_propagation_display_facts() -> dict[str, str | bool | float]:
    """Return the short's optical wording, labeled as display facts."""
    return {
        "source": SOURCE_LINE,
        "video_prints_fiber_length": False,
        "video_prints_refractive_index": False,
        "model_fiber_index": MODEL_FIBER_INDEX,
        "model_fiber_length_m": MODEL_FIBER_LENGTH_M,
        "separates_group_index": False,
        "ssis_owns_message_walk": False,
    }
