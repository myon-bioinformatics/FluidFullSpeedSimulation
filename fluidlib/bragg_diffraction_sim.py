"""Discrete multi-plane interference simulation for Bragg X-ray diffraction."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


def simulate_bragg_pattern(
    num_angles: int = 180,
    *,
    num_planes: int = 12,
    lattice_d_nm: float = 0.282,
    wavelength_nm: float = 0.154,
    theta_min_deg: float = 5.0,
    theta_max_deg: float = 85.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Compute multi-plane coherent interference intensity I(theta) across angles."""
    n_ang = _validate_positive_int(num_angles, "num_angles")
    if n_ang < 2:
        raise ValueError("num_angles must be >= 2")
    n_planes = _validate_positive_int(num_planes, "num_planes")
    d = _validate_finite(lattice_d_nm, "lattice_d_nm", positive=True)
    wl = _validate_finite(wavelength_nm, "wavelength_nm", positive=True)
    th_min = _validate_finite(theta_min_deg, "theta_min_deg", positive=True)
    th_max = _validate_finite(theta_max_deg, "theta_max_deg", positive=True)
    if th_max <= th_min or th_max >= 90.0:
        raise ValueError("theta_min_deg < theta_max_deg < 90 required")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    peak_theta = th_min
    peak_intensity = -1.0
    sample_idx = _sample_indices(n_ang - 1, n_samples)
    samples: list[dict[str, float]] = []

    for i in range(n_ang):
        th_deg = th_min + (th_max - th_min) * (i / (n_ang - 1))
        phi = (4.0 * math.pi * d * math.sin(math.radians(th_deg))) / wl
        re_sum = 0.0
        im_sum = 0.0
        for k in range(n_planes):
            re_sum += math.cos(k * phi)
            im_sum += math.sin(k * phi)
        intensity = re_sum * re_sum + im_sum * im_sum
        if intensity > peak_intensity:
            peak_intensity = intensity
            peak_theta = th_deg
        if i in sample_idx:
            samples.append({"theta_deg": th_deg, "intensity": intensity})

    return {
        "num_angles": n_ang,
        "num_planes": n_planes,
        "peak_theta_deg": peak_theta,
        "peak_intensity": peak_intensity,
        "max_theoretical_intensity": float(n_planes * n_planes),
        "samples": samples,
    }
