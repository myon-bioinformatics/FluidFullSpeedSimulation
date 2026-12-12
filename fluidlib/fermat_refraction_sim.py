"""Discrete gradient-descent relaxation for Fermat's principle & Snell's law."""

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
    n_iter = _validate_positive_int(iterations, "iterations")
    idx1 = _validate_finite(n1, "n1", positive=True)
    idx2 = _validate_finite(n2, "n2", positive=True)
    y1 = _validate_finite(y1_m, "y1_m", positive=True)
    y2 = _validate_finite(y2_m, "y2_m", positive=True)
    dx = _validate_finite(dx_m, "dx_m", positive=True)
    x = _validate_finite(x_init_m, "x_init_m", nonnegative=True)
    if x > dx:
        raise ValueError("x_init_m must be <= dx_m")
    alpha = _validate_finite(step_size, "step_size", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    def _metrics(px: float) -> tuple[float, float]:
        l1 = math.hypot(px, y1)
        l2 = math.hypot(dx - px, y2)
        opl = idx1 * l1 + idx2 * l2
        grad = idx1 * (px / l1) - idx2 * ((dx - px) / l2)
        return opl, grad

    sample_idx = _sample_indices(n_iter, n_samples)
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
        "samples": samples,
    }
