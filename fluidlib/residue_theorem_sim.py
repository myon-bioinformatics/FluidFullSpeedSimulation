"""Discrete circular-contour acceptance checks for the residue theorem.

Verifies Cauchy's integral theorem, simple-pole residues, Laurent term
selection (only n=-1 survives), and the multi-pole residue theorem on a
positively oriented circle. Standard library only; no animation.

Near-contour poles: the angular midpoint rule converges like ρ**n for a pole
at |a|=ρ·radius. ``contour_focus`` clusters nodes with a disk automorphism
(rate ≈ 1−√(2(1−ρ)) for one pole) and ``contour_samples_for`` selects a
bounded node count; the integral stays an independent numerical sum.
"""

from __future__ import annotations

import cmath
import math
from typing import Any, Callable

from .observation_axis import numbered_observations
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
    focus: complex | None = None,
) -> complex:
    """Angular midpoint rule for ∮ f(z) dz on a positively oriented circle.

    Samples lie on the circle (θ midpoints). Chord midpoints are avoided so
    that f(z)=1/z recovers 2πi up to floating-point noise.

    ``focus`` (strictly inside the circle) clusters the same number of nodes
    toward it with the disk automorphism u=(w+b)/(1+b̄w), b=(focus−center)/radius,
    so z=center+radius·u and dz/dφ=i(u−b)(1−b̄u)·radius/(1−|b|²). The integral is
    still the numerical midpoint sum; ``focus=None`` is the fixed rule (b=0).
    """
    c = _as_complex(center, "center")
    r = validate_finite(radius, "radius", positive=True)
    n = validate_positive_int(samples, "samples")
    if n < 8:
        raise ValueError("samples must be >= 8")
    b = 0j if focus is None else (_as_complex(focus, "focus") - c) / r
    if abs(b) >= 1.0:
        raise ValueError("focus must lie strictly inside the contour")
    b_bar = b.conjugate()
    scale = 1.0 - abs(b) ** 2
    dtheta = TWO_PI / n
    total = 0j
    for k in range(n):
        w = cmath.exp(1j * (TWO_PI * (k + 0.5) / n))
        u = (w + b) / (1.0 + b_bar * w)
        z = c + r * u
        dz_dtheta = 1j * (z - c - r * b) * (1.0 - b_bar * u) / scale
        total += f(z) * dz_dtheta * dtheta
    return total


def pseudo_hyperbolic_distance(a: complex, b: complex) -> float:
    """|a−b|/|1−b̄a| in the unit disk: |w| of a after the automorphism centred at b."""
    return abs(a - b) / abs(1.0 - b.conjugate() * a)


def contour_focus(
    poles: tuple[complex, ...] | list[complex],
    *,
    center: complex = 0j,
    radius: float = 1.0,
) -> tuple[complex, float]:
    """Pick a pole-aware ``focus`` and its geometric midpoint-rule rate.

    After the automorphism centred at b the integrand keeps each pole at
    pseudo-hyperbolic distance d(a_k, b) and gains one singularity at 1/|b|, so
    the midpoint error decays like ``rate**samples`` with
    rate = max(|b|, max_k d(a_k, b)). Candidates are b=0 (fixed rule) and the
    hyperbolic midpoint between 0 and each pole, |b| = ρ/(1+√(1−ρ²)), which is
    the exact optimum for one pole (rate ≈ 1−√(2(1−ρ)) instead of ρ). Returns
    (focus in z coordinates, rate) for the smallest rate; ties keep b=0.
    """
    c = _as_complex(center, "center")
    r = validate_finite(radius, "radius", positive=True)
    scaled = [(_as_complex(p, f"poles[{i}]") - c) / r for i, p in enumerate(poles)]
    if not scaled:
        raise ValueError("poles must be nonempty")
    for i, a in enumerate(scaled):
        if abs(a) >= 1.0:
            raise ValueError(f"poles[{i}] must lie strictly inside the contour")

    def rate(b: complex) -> float:
        return max(abs(b), *(pseudo_hyperbolic_distance(a, b) for a in scaled))

    best_b, best_rate = 0j, rate(0j)
    for a in scaled:
        rho = abs(a)
        if rho == 0.0:
            continue
        b = a / rho * (rho / (1.0 + math.sqrt((1.0 - rho) * (1.0 + rho))))
        candidate = rate(b)
        if candidate < best_rate:
            best_b, best_rate = b, candidate
    return c + r * best_b, best_rate


def contour_samples_for(rate: float, *, tolerance: float = 1e-13, max_samples: int = 65536) -> int:
    """Bounded resolution selection: least multiple of 8 (≥ 8) with rate**n ≤ tolerance.

    Raises instead of returning a silently inaccurate grid when more than
    ``max_samples`` nodes would be needed (e.g. two antipodal near-contour poles).
    """
    q = validate_finite(rate, "rate")
    tol = validate_finite(tolerance, "tolerance", positive=True)
    cap = validate_positive_int(max_samples, "max_samples")
    if not 0.0 <= q < 1.0:
        raise ValueError("rate must lie in [0, 1)")
    if not tol < 1.0:
        raise ValueError("tolerance must be < 1")
    needed = 1 if q == 0.0 else math.ceil(math.log(tol) / math.log(q))
    n = max(8, -(-needed // 8) * 8)
    if n > cap:
        raise ValueError(f"rate {q:.6g} needs {n} samples > max_samples={cap}")
    return n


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
    contour_samples: int | None = 256,
    *,
    radius: float = 1.0,
    poles: tuple[complex, ...] | list[complex] | None = None,
    residues: tuple[float, ...] | list[float] | None = None,
    sample_count: int = 0,
    pole_aware: bool = True,
) -> dict[str, Any]:
    """Accept the residue theorem on one outer circle that encloses every pole.

    Returns contour integrals, analytic 2πi Σ Res targets, absolute errors, a
    Laurent n-scan (only n=-1 is nonzero), Cauchy–Riemann residuals for z², and
    optional contour samples of the multi-pole integrand.

    With ``pole_aware`` the multi-pole integral clusters its nodes toward
    :func:`contour_focus`; the fixed midpoint value is kept beside it for
    comparison. ``contour_samples=None`` picks the node count with
    :func:`contour_samples_for` from the convergence rate (bounded).
    """
    if type(pole_aware) is not bool:
        raise ValueError("pole_aware must be a bool")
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

    fixed_rate = max(abs(z) for z in poles_t) / r
    focus, rate = contour_focus(poles_t, radius=r) if pole_aware else (None, fixed_rate)
    n = contour_samples_for(rate) if contour_samples is None else validate_positive_int(contour_samples, "contour_samples")
    if n < 8:
        raise ValueError("contour_samples must be >= 8")

    holom = contour_integral(lambda z: z * z, radius=r, samples=n)
    one_over_z = contour_integral(lambda z: 1.0 / z, radius=r, samples=n)
    multi_f = _pole_sum_fn(poles_t, residues_t)
    calls = [0]

    def counted(z: complex) -> complex:
        calls[0] += 1
        return multi_f(z)

    multi = contour_integral(counted, radius=r, samples=n, focus=focus)
    fixed = multi if focus is None else contour_integral(multi_f, radius=r, samples=n)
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
        "quadrature": "pole_aware" if pole_aware else "midpoint",
        "focus": (0.0, 0.0) if focus is None else (focus.real, focus.imag),
        "convergence_rate": rate,
        "fixed_convergence_rate": fixed_rate,
        "fixed_midpoint_error": abs(fixed - expected_multi),
        "multi_pole_evaluations": calls[0],
        "laurent_errors": laurent,
        "max_laurent_non_residue_error": max(laurent[k] for k in laurent if k != "n=-1"),
        "laurent_residue_error": laurent["n=-1"],
        "cauchy_riemann_residual": cr_residual,
        "samples": numbered_observations(samples),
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
