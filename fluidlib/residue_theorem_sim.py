"""Discrete circular-contour acceptance checks for the residue theorem.

Verifies Cauchy's integral theorem, simple-pole residues, Laurent term
selection (only n=-1 survives), and the multi-pole residue theorem on a
positively oriented circle. Standard library only; no animation.
"""

from __future__ import annotations

import cmath
import math
from typing import Any, Callable

from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

TWO_PI = 2.0 * math.pi
DEFAULT_POLES = (0.25 + 0.0j, -0.3 + 0.2j, 0.1 - 0.35j)
DEFAULT_RESIDUES = (1.0, 1.0, 2.0)


def _as_complex(value: complex | float | int, name: str) -> complex:
    if isinstance(value, complex):
        validate_finite(value.real, f"{name}.real")
        validate_finite(value.imag, f"{name}.imag")
        return value
    return complex(validate_finite(value, name))


def circle_polyline(center: complex = 0j, radius: float = 1.0, samples: int = 64) -> list[tuple[float, float]]:
    """Closed polyline samples on a positively oriented circle (last = first)."""
    c = _as_complex(center, "center")
    r = validate_finite(radius, "radius", positive=True)
    n = validate_positive_int(samples, "samples")
    if n < 3:
        raise ValueError("samples must be >= 3")
    points = []
    for k in range(n):
        z = c + r * cmath.exp(1j * TWO_PI * (k / n))
        points.append((z.real, z.imag))
    points.append(points[0])
    return points


def contour_integral(
    f: Callable[[complex], complex],
    *,
    center: complex = 0j,
    radius: float = 1.0,
    samples: int = 256,
) -> complex:
    """Angular midpoint rule for ∮ f(z) dz on a positively oriented circle.

    Samples lie on the circle (θ midpoints). Chord midpoints are avoided so
    that f(z)=1/z recovers 2πi up to floating-point noise.
    """
    c = _as_complex(center, "center")
    r = validate_finite(radius, "radius", positive=True)
    n = validate_positive_int(samples, "samples")
    if n < 8:
        raise ValueError("samples must be >= 8")
    dtheta = TWO_PI / n
    total = 0j
    for k in range(n):
        theta = TWO_PI * (k + 0.5) / n
        z = c + r * cmath.exp(1j * theta)
        dz_dtheta = 1j * (z - c)
        total += f(z) * dz_dtheta * dtheta
    return total


def cauchy_riemann_residual(z: complex) -> float:
    """Max |CR mismatch| for f(z)=z² at one point (analytic Jacobian vs CR)."""
    # f = u+iv with u=x²−y², v=2xy → u_x=2x, u_y=-2y, v_x=2y, v_y=2x
    x, y = z.real, z.imag
    u_x, u_y = 2.0 * x, -2.0 * y
    v_x, v_y = 2.0 * y, 2.0 * x
    return max(abs(u_x - v_y), abs(u_y + v_x))


def _pole_sum_fn(poles: tuple[complex, ...], residues: tuple[float, ...]) -> Callable[[complex], complex]:
    def f(z: complex) -> complex:
        total = 0j
        for pole, res in zip(poles, residues, strict=True):
            total += res / (z - pole)
        return total

    return f


def simulate_residue_theorem(
    contour_samples: int = 256,
    *,
    radius: float = 1.0,
    poles: tuple[complex, ...] | list[complex] | None = None,
    residues: tuple[float, ...] | list[float] | None = None,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Accept the residue theorem on one outer circle that encloses every pole.

    Returns contour integrals, analytic 2πi Σ Res targets, absolute errors, a
    Laurent n-scan (only n=-1 is nonzero), Cauchy–Riemann residuals for z², and
    optional contour samples of the multi-pole integrand.
    """
    n = validate_positive_int(contour_samples, "contour_samples")
    if n < 8:
        raise ValueError("contour_samples must be >= 8")
    r = validate_finite(radius, "radius", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    pole_list = tuple(DEFAULT_POLES if poles is None else poles)
    res_list = tuple(DEFAULT_RESIDUES if residues is None else residues)
    if not pole_list:
        raise ValueError("poles must be nonempty")
    if len(pole_list) != len(res_list):
        raise ValueError("poles and residues must have the same length")
    packed_poles: list[complex] = []
    packed_res: list[float] = []
    for i, (pole, res) in enumerate(zip(pole_list, res_list, strict=True)):
        z = _as_complex(pole, f"poles[{i}]")
        coeff = validate_finite(res, f"residues[{i}]")
        if abs(z) >= r:
            raise ValueError(f"poles[{i}] must lie strictly inside the contour")
        packed_poles.append(z)
        packed_res.append(coeff)
    poles_t = tuple(packed_poles)
    residues_t = tuple(packed_res)

    holom = contour_integral(lambda z: z * z, radius=r, samples=n)
    one_over_z = contour_integral(lambda z: 1.0 / z, radius=r, samples=n)
    multi_f = _pole_sum_fn(poles_t, residues_t)
    multi = contour_integral(multi_f, radius=r, samples=n)
    expected_one = 2j * math.pi
    expected_multi = expected_one * sum(residues_t)

    laurent: dict[str, float] = {}
    for power in (-2, -1, 0, 1):
        integral = contour_integral(lambda z, p=power: z**p, radius=r, samples=n)
        target = 2j * math.pi if power == -1 else 0j
        laurent[f"n={power}"] = abs(integral - target)

    cr_points = (0.0 + 0.0j, 0.4 + 0.3j, -0.5 + 0.2j, 0.25 - 0.4j)
    cr_residual = max(cauchy_riemann_residual(z) for z in cr_points)

    sample_idx = sample_indices(n - 1, n_samples)
    samples: list[dict[str, float]] = []
    for k in sorted(sample_idx):
        theta = TWO_PI * k / n
        z = r * cmath.exp(1j * theta)
        val = multi_f(z)
        samples.append(
            {
                "theta_rad": theta,
                "re_z": z.real,
                "im_z": z.imag,
                "re_f": val.real,
                "im_f": val.imag,
                "abs_f": abs(val),
            }
        )

    return {
        "contour_samples": n,
        "radius": r,
        "pole_count": len(poles_t),
        "residue_sum": float(sum(residues_t)),
        "poles": [(z.real, z.imag) for z in poles_t],
        "residues": list(residues_t),
        "holomorphic_integral_re": holom.real,
        "holomorphic_integral_im": holom.imag,
        "holomorphic_integral_abs": abs(holom),
        "one_over_z_integral_re": one_over_z.real,
        "one_over_z_integral_im": one_over_z.imag,
        "one_over_z_error": abs(one_over_z - expected_one),
        "multi_pole_integral_re": multi.real,
        "multi_pole_integral_im": multi.imag,
        "expected_integral_re": expected_multi.real,
        "expected_integral_im": expected_multi.imag,
        "residue_theorem_error": abs(multi - expected_multi),
        "laurent_errors": laurent,
        "max_laurent_non_residue_error": max(laurent[k] for k in laurent if k != "n=-1"),
        "laurent_residue_error": laurent["n=-1"],
        "cauchy_riemann_residual": cr_residual,
        "samples": samples,
    }


def contour_spatial_record(
    *,
    radius: float = 1.0,
    poles: tuple[complex, ...] | list[complex] | None = None,
    outer_samples: int = 64,
    epsilon: float = 0.12,
) -> dict[str, Any]:
    """Still ``spatial`` figure: outer C plus small circles around each pole."""
    r = validate_finite(radius, "radius", positive=True)
    eps = validate_finite(epsilon, "epsilon", positive=True)
    if eps >= r:
        raise ValueError("epsilon must be < radius")
    pole_list = tuple(DEFAULT_POLES if poles is None else poles)
    if not pole_list:
        raise ValueError("poles must be nonempty")
    packed = [_as_complex(p, f"poles[{i}]") for i, p in enumerate(pole_list)]
    for i, z in enumerate(packed):
        if abs(z) + eps >= r:
            raise ValueError(f"poles[{i}] neighborhood must fit inside C")

    anchors = {f"a{i + 1}": (z.real, z.imag) for i, z in enumerate(packed)}
    elements = [{"type": "polyline", "name": "C", "points": circle_polyline(0j, r, outer_samples)}]
    for i, z in enumerate(packed):
        elements.append(
            {
                "type": "polyline",
                "name": f"C{i + 1}",
                "points": circle_polyline(z, eps, 24),
            }
        )
    return {
        "title": "閉路 C と内部の孤立特異点",
        "x_title": "Re z",
        "y_title": "Im z",
        "anchors": anchors,
        "elements": elements,
    }
