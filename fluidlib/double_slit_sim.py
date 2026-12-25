"""Discrete spatial Fraunhofer double-slit interference & diffraction intensity simulation."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_double_slit_profile(
    num_points: int = 201,
    *,
    slit_sep_m: float = 2.0e-4,
    slit_width_m: float = 4.0e-5,
    wavelength_nm: float = 550.0,
    screen_dist_m: float = 1.5,
    y_max_m: float = 0.015,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Evaluate normalized Fraunhofer double-slit intensity I(y) across screen positions."""
    n_pts = validate_positive_int(num_points, "num_points")
    if n_pts < 3:
        raise ValueError("num_points must be >= 3")
    d = validate_finite(slit_sep_m, "slit_sep_m", positive=True)
    a = validate_finite(slit_width_m, "slit_width_m", positive=True)
    if a >= d:
        raise ValueError("slit_width_m must be < slit_sep_m")
    wl_m = validate_finite(wavelength_nm, "wavelength_nm", positive=True) * 1.0e-9
    dist = validate_finite(screen_dist_m, "screen_dist_m", positive=True)
    y_max = validate_finite(y_max_m, "y_max_m", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    intensities: list[float] = []
    sample_idx = sample_indices(n_pts - 1, n_samples)
    samples: list[dict[str, float]] = []

    for i in range(n_pts):
        y = -y_max + (2.0 * y_max) * (i / (n_pts - 1))
        sin_th = y / math.hypot(y, dist)
        alpha = (math.pi * a * sin_th) / wl_m
        beta = (math.pi * d * sin_th) / wl_m
        env = 1.0 if abs(alpha) < 1e-12 else (math.sin(alpha) / alpha) ** 2
        intensity = (math.cos(beta) ** 2) * env
        intensities.append(intensity)
        if i in sample_idx:
            samples.append({"y_m": y, "intensity": intensity})

    local_maxima = sum(
        1
        for i in range(1, n_pts - 1)
        if intensities[i] > intensities[i - 1] and intensities[i] > intensities[i + 1] and intensities[i] > 0.05
    )
    return {
        "num_points": n_pts,
        "max_intensity": max(intensities),
        "bright_fringe_count": local_maxima,
        "samples": numbered_observations(samples),
    }
