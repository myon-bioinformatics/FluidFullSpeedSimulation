"""Euler-spiral Fresnel integrals and knife-edge intensity (stdlib only).

On-screen normalization
-----------------------
``C(t) + i S(t) = ∫_0^t exp(i π u² / 2) du → (1 + i) / 2`` as ``t → +∞``.

``C`` and ``S`` are evaluated with ``ssislib.calculus.integrate_simpson``.
No second Simpson integrator is written here.

Curvature of the Euler spiral / clothoid is ``κ = π t``. The road form is
``κ = π s``.

Knife-edge intensity uses the printed chord rule ``I = 1/2 |chord|²``.
The chord runs from ``(C(t), S(t))`` to the opposite asymptotic eye
``(−1/2, −1/2)``. Under that choice:

- geometric shadow edge ``t = 0``: ``I = 1/4``
- open light ``t → +∞``: ``I → 1``
- first intensity peak near ``t ≈ 1.22``: ``I ≈ 1.370``

Also recorded: ``∫_0^∞ sin(x²) dx = √(π/8) ≈ 0.6267``.

Video display values (not the caption wording)
---------------------------------------------
Source: https://x.com/matheorems/status/2134241447981527490
The video prints the first intensity peak as ``1.37``. The caption says
37 percent brighter; those words are not printed on the video.
"""

from __future__ import annotations

import math

from ssislib.calculus import integrate_simpson
from ssislib.vacuum_validation import _finite

SPIRAL_LIMIT_C = 0.5
SPIRAL_LIMIT_S = 0.5
OPPOSITE_EYE_C = -0.5
OPPOSITE_EYE_S = -0.5
SHADOW_EDGE_INTENSITY = 0.25
OPEN_LIGHT_INTENSITY = 1.0
VIDEO_FIRST_PEAK_LABEL = 1.37
VIDEO_CAPTION_SAYS_37_PERCENT_BRIGHTER = True
VIDEO_PRINTS_WORDS_37_PERCENT = False
DEFAULT_SIMPSON_STEPS = 400
DEFAULT_OPEN_LIGHT_T = 20.0
PEAK_SCAN_T_MAX = 2.0
PEAK_SCAN_STEP = 0.001


def _simpson_steps(t: float, steps: int | None) -> int:
    if steps is None:
        # Phase π u² / 2 oscillates faster as |u| grows; keep an even grid
        # with a step count that scales with t².
        needed = max(DEFAULT_SIMPSON_STEPS, int(math.ceil(abs(t) * abs(t) * 20.0)))
        if needed % 2:
            needed += 1
        return needed
    if type(steps) is not int or steps < 2 or steps % 2 != 0:
        raise ValueError("steps must be a positive even integer")
    return steps


def fresnel_cosine_integral(t: float, *, steps: int | None = None) -> float:
    """Return ``C(t) = ∫_0^t cos(π u² / 2) du`` via ``integrate_simpson``."""
    upper = _finite(t, "t")
    if upper == 0.0:
        return 0.0
    return integrate_simpson(
        lambda u: math.cos(0.5 * math.pi * u * u),
        0.0,
        upper,
        steps=_simpson_steps(upper, steps),
    )


def fresnel_sine_integral(t: float, *, steps: int | None = None) -> float:
    """Return ``S(t) = ∫_0^t sin(π u² / 2) du`` via ``integrate_simpson``."""
    upper = _finite(t, "t")
    if upper == 0.0:
        return 0.0
    return integrate_simpson(
        lambda u: math.sin(0.5 * math.pi * u * u),
        0.0,
        upper,
        steps=_simpson_steps(upper, steps),
    )


def euler_spiral_point(t: float, *, steps: int | None = None) -> dict[str, float]:
    """Return the Euler-spiral point ``(C(t), S(t))`` and curvature ``κ = π t``."""
    upper = _finite(t, "t")
    cosine = fresnel_cosine_integral(upper, steps=steps)
    sine = fresnel_sine_integral(upper, steps=steps)
    return {
        "t": upper,
        "c": cosine,
        "s": sine,
        "curvature": euler_spiral_curvature(upper),
    }


def euler_spiral_curvature(t: float) -> float:
    """Return Euler-spiral curvature ``κ = π t``."""
    return math.pi * _finite(t, "t")


def road_clothoid_curvature(s: float) -> float:
    """Return road / clothoid curvature ``κ = π s``."""
    return math.pi * _finite(s, "s")


def fresnel_knife_edge_intensity(t: float, *, steps: int | None = None) -> dict[str, float]:
    """Return knife-edge intensity ``I = 1/2 |chord|²`` at Fresnel parameter ``t``."""
    point = euler_spiral_point(t, steps=steps)
    dc = point["c"] - OPPOSITE_EYE_C
    ds = point["s"] - OPPOSITE_EYE_S
    chord_squared = dc * dc + ds * ds
    intensity = 0.5 * chord_squared
    return {
        "t": point["t"],
        "c": point["c"],
        "s": point["s"],
        "chord_squared": chord_squared,
        "intensity": intensity,
        "curvature": point["curvature"],
    }


def fresnel_first_intensity_peak(
    *,
    t_max: float = PEAK_SCAN_T_MAX,
    scan_step: float = PEAK_SCAN_STEP,
    steps: int | None = None,
) -> dict[str, float]:
    """Return the first illuminated-side intensity peak on a uniform ``t`` scan."""
    tmax = _finite(t_max, "t_max", positive=True)
    dt = _finite(scan_step, "scan_step", positive=True)
    if dt >= tmax:
        raise ValueError("scan_step must be smaller than t_max")
    prev_t = 0.0
    prev_i = fresnel_knife_edge_intensity(0.0, steps=steps)["intensity"]
    rising = False
    t = dt
    while t <= tmax + 0.5 * dt:
        intensity = fresnel_knife_edge_intensity(t, steps=steps)["intensity"]
        if intensity > prev_i:
            rising = True
        elif rising and intensity < prev_i:
            peak = fresnel_knife_edge_intensity(prev_t, steps=steps)
            peak.update(
                {
                    "peak_t": prev_t,
                    "peak_intensity": peak["intensity"],
                    "video_first_peak_label": VIDEO_FIRST_PEAK_LABEL,
                }
            )
            return peak
        prev_t = t
        prev_i = intensity
        t += dt
    raise ValueError("no intensity peak found on the scan interval")


def fresnel_sine_square_infinite_integral() -> float:
    """Return the closed form ``∫_0^∞ sin(x²) dx = √(π/8)``."""
    return math.sqrt(math.pi / 8.0)


def fresnel_shadow_edge_and_open_light(
    *,
    open_light_t: float = DEFAULT_OPEN_LIGHT_T,
    steps: int | None = None,
) -> dict[str, float]:
    """Return edge intensity, a finite open-light sample, and the infinite sine integral.

    Open light is the limit ``I → 1`` as ``t → +∞``. A finite ``open_light_t``
    still sits on the slowly decaying spiral oscillation about that limit.
    """
    edge = fresnel_knife_edge_intensity(0.0, steps=steps)
    open_t = _finite(open_light_t, "open_light_t", positive=True)
    opened = fresnel_knife_edge_intensity(open_t, steps=steps)
    sine_inf = fresnel_sine_square_infinite_integral()
    return {
        "shadow_edge_intensity": edge["intensity"],
        "open_light_intensity_limit": OPEN_LIGHT_INTENSITY,
        "open_light_t": open_t,
        "open_light_intensity": opened["intensity"],
        "sine_square_infinite_integral": sine_inf,
        "video_first_peak_label": VIDEO_FIRST_PEAK_LABEL,
        "video_prints_words_37_percent": VIDEO_PRINTS_WORDS_37_PERCENT,
        "caption_says_37_percent_brighter": VIDEO_CAPTION_SAYS_37_PERCENT_BRIGHTER,
    }
