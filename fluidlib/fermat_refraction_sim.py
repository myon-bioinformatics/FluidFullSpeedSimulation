"""Discrete gradient-descent relaxation for Fermat's principle & Snell's law."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_fermat_ray_descent(
    iterations: int = 200,
    *,
    n1: float = 1.0,
    n2: float = 1.5,
    y1_m: float = 1.0,
    y2_m: float = 1.0,
    dx_m: float = 1.5,
    x_init_m: float = 0.2,
    step_size: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Minimize Fermat optical path length via projected gradient descent."""
    n_iter = validate_positive_int(iterations, "iterations")
    idx1 = validate_finite(n1, "n1", positive=True)
    idx2 = validate_finite(n2, "n2", positive=True)
    y1 = validate_finite(y1_m, "y1_m", positive=True)
    y2 = validate_finite(y2_m, "y2_m", positive=True)
    dx = validate_finite(dx_m, "dx_m", positive=True)
    x = validate_finite(x_init_m, "x_init_m", nonnegative=True)
    if x > dx:
        raise ValueError("x_init_m must be <= dx_m")
    alpha = validate_finite(step_size, "step_size", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    def _metrics(px: float) -> tuple[float, float]:
        l1 = math.hypot(px, y1)
        l2 = math.hypot(dx - px, y2)
        opl = idx1 * l1 + idx2 * l2
        grad = idx1 * (px / l1) - idx2 * ((dx - px) / l2)
        return opl, grad

    sample_idx = sample_indices(n_iter, n_samples)
    samples: list[dict[str, float]] = []
    opl0, grad0 = _metrics(x)
    if 0 in sample_idx:
        samples.append(
            {
                "iteration": 0.0,
                "x_interface_m": x,
                "optical_path_m": opl0,
                "snell_residual": abs(grad0),
            }
        )

    for it in range(1, n_iter + 1):
        _, grad = _metrics(x)
        x = max(0.0, min(dx, x - alpha * grad))
        opl, grad_new = _metrics(x)
        if it in sample_idx:
            samples.append(
                {
                    "iteration": float(it),
                    "x_interface_m": x,
                    "optical_path_m": opl,
                    "snell_residual": abs(grad_new),
                }
            )

    opl_f, grad_f = _metrics(x)
    return {
        "iterations": n_iter,
        "x_interface_m": x,
        "optical_path_m": opl_f,
        "snell_residual": abs(grad_f),
        "samples": numbered_observations(samples),
    }
