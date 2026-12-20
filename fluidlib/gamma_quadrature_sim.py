"""Discrete Gamma quadrature acceptance (still table, no 3D |Γ| animation).

Evaluates ∫_0^∞ t^(z−1) e^(−t) dt for a few positive real z by composite
Simpson quadrature after t = u², then compares with ``math.gamma``. Records
Γ(n+1) = n! and Γ(1/2) ≈ √π. Math definitions belong to Aoi. No SSIS Gamma
module is added. Standard library only.
"""

from __future__ import annotations

import math
from functools import cache, partial
from typing import Any

from .simulation_inputs import validate_finite, validate_positive_int

DEFAULT_Z_VALUES = (0.5, 1.5, 2.5, 3.7)
DEFAULT_U_MAX = 8.0
DEFAULT_PANELS = 20000
DEFAULT_QUAD_TOL = 1e-10
DEFAULT_FACTORIAL_N = (1, 2, 3, 4, 5)
DEFAULT_HALF_TOL = 1e-12
DEFAULT_FACTORIAL_TOL = 1e-12


def gamma_integrand(t: float, z: float) -> float:
    """Euler integrand t^(z−1) e^(−t) for t > 0 and z > 0."""
    t = validate_finite(t, "t", positive=True)
    z = validate_finite(z, "z", positive=True)
    return t ** (z - 1.0) * math.exp(-t)


def _simpson_u(z: float, u_max: float, panels: int) -> float:
    """Composite Simpson of 2 ∫ u^(2z−1) e^(−u²) du, equal to the Euler integral."""
    if panels % 2:
        panels += 1
    h = u_max / panels
    power = 2.0 * z - 1.0

    def f(u: float) -> float:
        if u == 0.0:
            if power > 0.0:
                return 0.0
            if power == 0.0:
                return 2.0
            raise ValueError("quadrature needs z >= 1/2 so the u=0 integrand stays finite")
        return 2.0 * (u ** power) * math.exp(-u * u)

    total = f(0.0) + f(u_max)
    for i in range(1, panels):
        total += (4.0 if i % 2 else 2.0) * f(i * h)
    return total * h / 3.0


def quadrature_gamma(
    z: float,
    *,
    u_max: float = DEFAULT_U_MAX,
    panels: int = DEFAULT_PANELS,
) -> float:
    """Discrete quadrature of ∫ t^(z−1) e^(−t) dt."""
    z = validate_finite(z, "z", positive=True)
    if z < 0.5:
        raise ValueError("z must be at least 1/2 for this documented quadrature")
    u_max = validate_finite(u_max, "u_max", positive=True)
    panels = validate_positive_int(panels, "panels")
    if panels < 2:
        raise ValueError("panels must be at least 2")
    return _simpson_u(z, u_max, panels)


def simulate_gamma_quadrature(
    *,
    z_values: tuple[float, ...] = DEFAULT_Z_VALUES,
    u_max: float = DEFAULT_U_MAX,
    panels: int = DEFAULT_PANELS,
    factorial_n: tuple[int, ...] = DEFAULT_FACTORIAL_N,
) -> dict[str, Any]:
    """Accept Gamma quadrature stills against math.gamma and the two identities."""
    if type(z_values) not in (list, tuple) or not z_values:
        raise ValueError("z_values must be a nonempty list or tuple")
    if type(factorial_n) not in (list, tuple) or not factorial_n:
        raise ValueError("factorial_n must be a nonempty list or tuple")
    # The integration domain and panel count are fixed within one report.
    # Keep all observation rows, but integrate each normalized z only once.
    evaluate = cache(partial(quadrature_gamma, u_max=u_max, panels=panels))
    rows = []
    max_quad_error = 0.0
    for raw_z in z_values:
        z = validate_finite(raw_z, "z", positive=True)
        quad = evaluate(z)
        reference = math.gamma(z)
        err = abs(quad - reference)
        max_quad_error = max(max_quad_error, err)
        rows.append({
            "z": z,
            "quadrature": quad,
            "math_gamma": reference,
            "abs_error": err,
        })

    half_quad = evaluate(0.5)
    sqrt_pi = math.sqrt(math.pi)
    half_error = abs(half_quad - sqrt_pi)
    half_gamma_error = abs(math.gamma(0.5) - sqrt_pi)

    factorial_rows = []
    max_factorial_error = 0.0
    max_factorial_quad_error = 0.0
    for raw_n in factorial_n:
        if isinstance(raw_n, bool) or not isinstance(raw_n, int) or raw_n < 1:
            raise ValueError("factorial_n entries must be integers >= 1")
        gamma_np1 = math.gamma(raw_n + 1)
        fact = float(math.factorial(raw_n))
        quad = evaluate(raw_n + 1.0)
        id_err = abs(gamma_np1 - fact)
        quad_err = abs(quad - fact)
        max_factorial_error = max(max_factorial_error, id_err)
        max_factorial_quad_error = max(max_factorial_quad_error, quad_err)
        factorial_rows.append({
            "n": raw_n,
            "gamma_n_plus_1": gamma_np1,
            "factorial_n": fact,
            "quadrature": quad,
            "identity_error": id_err,
            "quadrature_error": quad_err,
        })

    return {
        "z_values": tuple(float(z) for z in z_values),
        "u_max": float(u_max),
        "panels": int(panels) if int(panels) % 2 == 0 else int(panels) + 1,
        "quad_tolerance": DEFAULT_QUAD_TOL,
        "rows": rows,
        "max_quad_error": max_quad_error,
        "quad_accepted": max_quad_error <= DEFAULT_QUAD_TOL,
        "half_quadrature": half_quad,
        "sqrt_pi": sqrt_pi,
        "half_error": half_error,
        "half_gamma_error": half_gamma_error,
        "half_accepted": half_error <= DEFAULT_QUAD_TOL and half_gamma_error <= DEFAULT_HALF_TOL,
        "factorial_rows": factorial_rows,
        "max_factorial_error": max_factorial_error,
        "max_factorial_quad_error": max_factorial_quad_error,
        "factorial_accepted": (
            max_factorial_error <= DEFAULT_FACTORIAL_TOL
            and max_factorial_quad_error <= DEFAULT_QUAD_TOL
        ),
        "half_tolerance": DEFAULT_HALF_TOL,
        "factorial_tolerance": DEFAULT_FACTORIAL_TOL,
    }


def gamma_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of quadrature values versus z. Not a 3D |Γ| surface."""
    data = res if res is not None else simulate_gamma_quadrature()
    points = [(row["z"], row["quadrature"]) for row in data["rows"]]
    return {
        "title": "ガンマ積分の離散標本",
        "x_title": "z",
        "y_title": "∫ t^(z−1) e^(−t) dt",
        "anchors": {"始点": points[0], "終点": points[-1]},
        "elements": [{"type": "polyline", "name": "quadrature", "points": points}],
    }
