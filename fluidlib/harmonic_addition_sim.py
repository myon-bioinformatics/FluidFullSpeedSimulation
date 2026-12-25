"""Discrete ferris-wheel heights and tone cancellation (stdlib, no animation).

The wheel angle starts at the right horizontal. Red height is sin, blue
height is cos, and the sampled sum is accepted only when its peak is
√2 rather than 2. A 3-and-4 pair is accepted at peak 5. Equal tones a
half period apart are accepted when every sampled residual is zero.
The identities live in Aoi. The pressure closed forms live in
SciSeqInfSuites. This module keeps the discrete samples.
"""

from __future__ import annotations

import math

from fluidlib.simulation_inputs import validate_positive_int


def simulate_harmonic_addition(*, samples: int = 360, tone_samples: int = 64) -> dict:
    count = validate_positive_int(samples, "samples")
    if count < 36:
        raise ValueError("samples must be >= 36")
    tones = validate_positive_int(tone_samples, "tone_samples")
    if tones < 8:
        raise ValueError("tone_samples must be >= 8")

    red = []
    blue = []
    total = []
    weighted = []
    mixed = []
    for index in range(count):
        theta = 2.0 * math.pi * index / count
        red_height = math.sin(theta)
        blue_height = math.cos(theta)
        red.append(red_height)
        blue.append(blue_height)
        total.append(red_height + blue_height)
        weighted.append(3.0 * red_height + 4.0 * blue_height)
        mixed.append(math.sin(theta) + math.cos(2.0 * theta))

    peak = max(total)
    peak_index = total.index(peak)
    peak_angle_deg = 360.0 * peak_index / count
    weighted_peak = max(weighted)
    weighted_peak_angle_deg = 360.0 * weighted.index(weighted_peak) / count
    residuals = []
    for index in range(tones):
        phase = 2.0 * math.pi * index / tones
        residuals.append(math.sin(phase) + math.sin(phase + math.pi))
    residual_peak = max(abs(value) for value in residuals)
    mixed_gap = max(
        abs(mixed[index] - math.sqrt(2.0) * math.sin(2.0 * math.pi * index / count + math.pi / 4.0))
        for index in range(count)
    )
    return {
        "schema": "harmonic-addition/v1",
        "samples": count,
        "peak": peak,
        "peak_angle_deg": peak_angle_deg,
        "peak_is_root_two": abs(peak - math.sqrt(2.0)) < 1e-3,
        "peak_below_two": peak < 1.5,
        "weighted_peak": weighted_peak,
        "weighted_peak_angle_deg": weighted_peak_angle_deg,
        "weighted_is_five": abs(weighted_peak - 5.0) < 1e-3,
        "mixed_gap": mixed_gap,
        "mixed_differs": mixed_gap > 0.2,
        "tone_samples": tones,
        "residual_peak_pa": residual_peak,
        "cancellation_ok": residual_peak < 1e-12,
        "animation_played": False,
    }
