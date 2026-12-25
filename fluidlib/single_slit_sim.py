"""Discrete Huygens wavelet summation for single-slit Fraunhofer diffraction."""

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_single_slit_profile(
    max_position_m: float = 0.02,
    steps: int = 200,
    *,
    slit_width_m: float = 1.0e-4,
    wavelength_m: float = 5.0e-7,
    screen_distance_m: float = 1.0,
    slit_points: int = 41,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Compute normalized single-slit diffraction intensity across [-max_position_m, +max_position_m]."""
    y_max = validate_finite(max_position_m, "max_position_m", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    a = validate_finite(slit_width_m, "slit_width_m", positive=True)
    lam = validate_finite(wavelength_m, "wavelength_m", positive=True)
    dist = validate_finite(screen_distance_m, "screen_distance_m", positive=True)
    n_src = validate_positive_int(slit_points, "slit_points")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if n_src < 3:
        raise ValueError("slit_points must be >= 3")

    k = 2.0 * math.pi / lam
    src_xs = [-0.5 * a + a * j / (n_src - 1) for j in range(n_src)]

    def _intensity_at(y: float) -> float:
        r0 = math.hypot(dist, y)
        sin_theta = y / r0
        re = 0.0
        im = 0.0
        for sx in src_xs:
            phase = -k * sx * sin_theta
            re += math.cos(phase)
            im += math.sin(phase)
        norm = n_src
        return (re * re + im * im) / (norm * norm)

    intensities: list[float] = []
    positions: list[float] = []
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []

    for step in range(n_steps + 1):
        y = -y_max + (2.0 * y_max * step) / n_steps
        val = _intensity_at(y)
        positions.append(y)
        intensities.append(val)
        if step in sample_idx:
            samples.append({"position_m": y, "intensity": val})

    sym_err = max(abs(intensities[i] - intensities[n_steps - i]) for i in range(n_steps // 2 + 1))
    mid = n_steps // 2
    first_min_pos = y_max
    for i in range(mid + 1, n_steps):
        if intensities[i] <= intensities[i - 1] and intensities[i] <= intensities[i + 1]:
            first_min_pos = positions[i]
            break

    return {
        "peak_intensity": max(intensities),
        "first_minimum_position_m": first_min_pos,
        "symmetry_error": sym_err,
        "samples": numbered_observations(samples),
    }
