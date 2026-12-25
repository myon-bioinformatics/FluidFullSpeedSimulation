"""Discrete Jacobian / Hessian / Newton acceptance on one bowl (stdlib only).

Bowl ``f(x, y) = x⁴/24 + x² − 2xy + (5/2)y²``. Finite differences of the
gradient and Hessian are compared with the analytic derivatives at a
documented point. ``H_f`` is checked against the Jacobian of ``∇f``. Newton
and gradient-descent paths stay on those discrete iterates. No animation.

Math propositions belong to Aoi. This module records discrete residuals
and still polylines only. The Jacobian-vs-Hessian short prints one matrix
pair; those printed numbers are observations, not a reconstructed field.
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    validate_finite,
    validate_positive_int,
)

# Documented FD evaluation point and steps (not a video measurement).
DEFAULT_FD_X = 1.2
DEFAULT_FD_Y = 0.5
DEFAULT_GRAD_STEP = 1e-6
DEFAULT_HESS_STEP = 1e-4

# Model Newton / GD start. The Hessian short prints no coordinates.
DEFAULT_MODEL_START_X = 1.6
DEFAULT_MODEL_START_Y = 1.1
DEFAULT_NEWTON_STEPS = 4
DEFAULT_GD_STEPS = 8
DEFAULT_GD_ALPHA = 0.12
NEWTON_BOTTOM_GRAD_TOL = 1e-4

# One still from the Jacobian vs Hessian short (printed, not inverted).
PRINTED_H_AT_P = ((0.11, 0.15), (0.15, 0.15))
PRINTED_J_GRAD_AT_P = ((0.11, 0.15), (0.15, 0.15))
PRINTED_SADDLE_LAMBDA1 = -0.03
PRINTED_SADDLE_LAMBDA2 = 0.28
PRINTED_DET_J = 0.40
PRINTED_AREA_RATIO = 0.45

# Hessian short prints this 2×2 at one still; p itself is not printed.
PRINTED_BOWL_HESSIAN = ((4.0, -2.0), (-2.0, 5.0))


def bowl(x: float, y: float) -> float:
    """Return the documented bowl value."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    return x ** 4 / 24.0 + x * x - 2.0 * x * y + 2.5 * y * y


def analytic_gradient(x: float, y: float) -> tuple[float, float]:
    """Analytic ∇f of the bowl (acceptance oracle for finite differences)."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    return (x ** 3 / 6.0 + 2.0 * x - 2.0 * y, -2.0 * x + 5.0 * y)


def analytic_hessian(x: float, y: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """Analytic Hessian of the bowl. Mixed partials are −2."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    fxx = 0.5 * x * x + 2.0
    return ((fxx, -2.0), (-2.0, 5.0))


def _max_abs_matrix(
    left: tuple[tuple[float, float], tuple[float, float]],
    right: tuple[tuple[float, float], tuple[float, float]],
) -> float:
    return max(
        abs(left[0][0] - right[0][0]),
        abs(left[0][1] - right[0][1]),
        abs(left[1][0] - right[1][0]),
        abs(left[1][1] - right[1][1]),
    )


def finite_difference_gradient(
    x: float,
    y: float,
    *,
    step: float = DEFAULT_GRAD_STEP,
) -> tuple[float, float]:
    """Central differences of the bowl."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    h = validate_finite(step, "step", positive=True)
    dfdx = (bowl(x + h, y) - bowl(x - h, y)) / (2.0 * h)
    dfdy = (bowl(x, y + h) - bowl(x, y - h)) / (2.0 * h)
    return (dfdx, dfdy)


def finite_difference_hessian(
    x: float,
    y: float,
    *,
    step: float = DEFAULT_HESS_STEP,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Central second differences of the bowl."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    h = validate_finite(step, "step", positive=True)
    f00 = bowl(x, y)
    fxx = (bowl(x + h, y) - 2.0 * f00 + bowl(x - h, y)) / (h * h)
    fyy = (bowl(x, y + h) - 2.0 * f00 + bowl(x, y - h)) / (h * h)
    fxy = (
        bowl(x + h, y + h)
        - bowl(x + h, y - h)
        - bowl(x - h, y + h)
        + bowl(x - h, y - h)
    ) / (4.0 * h * h)
    return ((fxx, fxy), (fxy, fyy))


def jacobian_of_gradient(
    x: float,
    y: float,
    *,
    step: float = DEFAULT_GRAD_STEP,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Jacobian of the analytic gradient by central differences."""
    x = validate_finite(x, "x")
    y = validate_finite(y, "y")
    h = validate_finite(step, "step", positive=True)
    gx_xp, gy_xp = analytic_gradient(x + h, y)
    gx_xm, gy_xm = analytic_gradient(x - h, y)
    gx_yp, gy_yp = analytic_gradient(x, y + h)
    gx_ym, gy_ym = analytic_gradient(x, y - h)
    return (
        ((gx_xp - gx_xm) / (2.0 * h), (gx_yp - gx_ym) / (2.0 * h)),
        ((gy_xp - gy_xm) / (2.0 * h), (gy_yp - gy_ym) / (2.0 * h)),
    )


def _solve_2x2(
    matrix: tuple[tuple[float, float], tuple[float, float]],
    rhs: tuple[float, float],
) -> tuple[float, float]:
    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    if abs(det) <= 1e-15:
        raise ValueError("Hessian is singular")
    return ((d * rhs[0] - b * rhs[1]) / det, (-c * rhs[0] + a * rhs[1]) / det)


def newton_step(x: float, y: float) -> tuple[float, float]:
    """One Newton step ``x ← x − H⁻¹ ∇f``."""
    g = analytic_gradient(x, y)
    dx, dy = _solve_2x2(analytic_hessian(x, y), g)
    return (x - dx, y - dy)


def gradient_descent_step(
    x: float,
    y: float,
    *,
    alpha: float = DEFAULT_GD_ALPHA,
) -> tuple[float, float]:
    """One gradient-descent step ``x ← x − α ∇f``."""
    step = validate_finite(alpha, "alpha", positive=True)
    gx, gy = analytic_gradient(x, y)
    return (x - step * gx, y - step * gy)


def _path_row(step: int, x: float, y: float) -> dict[str, float]:
    gx, gy = analytic_gradient(x, y)
    return {
        "step": float(step),
        "x": x,
        "y": y,
        "f": bowl(x, y),
        "grad_norm": math.hypot(gx, gy),
    }


def simulate_jacobian_hessian(
    *,
    fd_x: float = DEFAULT_FD_X,
    fd_y: float = DEFAULT_FD_Y,
    grad_step: float = DEFAULT_GRAD_STEP,
    hess_step: float = DEFAULT_HESS_STEP,
    start_x: float = DEFAULT_MODEL_START_X,
    start_y: float = DEFAULT_MODEL_START_Y,
    newton_steps: int = DEFAULT_NEWTON_STEPS,
    gd_steps: int = DEFAULT_GD_STEPS,
    gd_alpha: float = DEFAULT_GD_ALPHA,
) -> dict[str, Any]:
    """Accept FD derivatives, H = J_∇f, and model Newton / GD paths."""
    px = validate_finite(fd_x, "fd_x")
    py = validate_finite(fd_y, "fd_y")
    h_grad = validate_finite(grad_step, "grad_step", positive=True)
    h_hess = validate_finite(hess_step, "hess_step", positive=True)
    x0 = validate_finite(start_x, "start_x")
    y0 = validate_finite(start_y, "start_y")
    n_newton = validate_positive_int(newton_steps, "newton_steps")
    n_gd = validate_positive_int(gd_steps, "gd_steps")
    alpha = validate_finite(gd_alpha, "gd_alpha", positive=True)

    analytic_g = analytic_gradient(px, py)
    fd_g = finite_difference_gradient(px, py, step=h_grad)
    analytic_h = analytic_hessian(px, py)
    fd_h = finite_difference_hessian(px, py, step=h_hess)
    jac_g = jacobian_of_gradient(px, py, step=h_grad)

    newton_path = [_path_row(0, x0, y0)]
    x, y = x0, y0
    for step in range(1, n_newton + 1):
        x, y = newton_step(x, y)
        newton_path.append(_path_row(step, x, y))

    gd_path = [_path_row(0, x0, y0)]
    x, y = x0, y0
    for step in range(1, n_gd + 1):
        x, y = gradient_descent_step(x, y, alpha=alpha)
        gd_path.append(_path_row(step, x, y))

    newton_after_three = newton_path[min(3, n_newton)]
    printed_h = PRINTED_H_AT_P
    printed_j = PRINTED_J_GRAD_AT_P
    printed_pair_error = _max_abs_matrix(printed_h, printed_j)

    return {
        "fd_x": px,
        "fd_y": py,
        "grad_step": h_grad,
        "hess_step": h_hess,
        "analytic_gradient": analytic_g,
        "fd_gradient": fd_g,
        "grad_error": max(abs(fd_g[0] - analytic_g[0]), abs(fd_g[1] - analytic_g[1])),
        "analytic_hessian": analytic_h,
        "fd_hessian": fd_h,
        "hess_error": _max_abs_matrix(fd_h, analytic_h),
        "jacobian_of_gradient": jac_g,
        "hessian_vs_jacobian_error": _max_abs_matrix(jac_g, analytic_h),
        "model_start": (x0, y0),
        "model_start_is_video_measurement": False,
        "newton_path": numbered_observations(newton_path),
        "gd_path": numbered_observations(gd_path),
        "newton_steps": n_newton,
        "gd_steps": n_gd,
        "gd_alpha": alpha,
        "newton_after_three_grad_norm": newton_after_three["grad_norm"],
        "newton_after_three_near_bottom": newton_after_three["grad_norm"] < NEWTON_BOTTOM_GRAD_TOL,
        "newton_final": newton_path[-1],
        "gd_final": gd_path[-1],
        "printed_h_at_p": printed_h,
        "printed_j_grad_at_p": printed_j,
        "printed_pair_error": printed_pair_error,
        "printed_saddle_lambda1": PRINTED_SADDLE_LAMBDA1,
        "printed_saddle_lambda2": PRINTED_SADDLE_LAMBDA2,
        "printed_det_j": PRINTED_DET_J,
        "printed_area_ratio": PRINTED_AREA_RATIO,
        "printed_det_vs_area_gap": abs(PRINTED_DET_J - PRINTED_AREA_RATIO),
        "printed_bowl_hessian": PRINTED_BOWL_HESSIAN,
        "origin_hessian": analytic_hessian(0.0, 0.0),
    }


def newton_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of the model Newton iterates."""
    data = res if res is not None else simulate_jacobian_hessian()
    points = [(row["x"], row["y"]) for row in data["newton_path"]]
    return {
        "title": "Newton 反復（模型の始点）",
        "x_title": "x",
        "y_title": "y",
        "anchors": {
            "模型始点": points[0],
            "3歩後": (data["newton_path"][min(3, data["newton_steps"])]["x"],
                     data["newton_path"][min(3, data["newton_steps"])]["y"]),
        },
        "elements": [
            {"type": "polyline", "name": "Newton", "points": points},
        ],
    }


def descent_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polylines of model Newton and gradient descent."""
    data = res if res is not None else simulate_jacobian_hessian()
    newton = [(row["x"], row["y"]) for row in data["newton_path"]]
    descent = [(row["x"], row["y"]) for row in data["gd_path"]]
    return {
        "title": "Newton と勾配降下（模型の始点）",
        "x_title": "x",
        "y_title": "y",
        "anchors": {
            "模型始点": newton[0],
            "Newton 終点": newton[-1],
            "勾配降下の終点": descent[-1],
        },
        "elements": [
            {"type": "polyline", "name": "Newton", "points": newton},
            {"type": "polyline", "name": "勾配降下", "points": descent},
        ],
    }
