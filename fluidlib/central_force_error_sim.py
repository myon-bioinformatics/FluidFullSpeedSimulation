"""Numerical central-force orbit vs closed form: overlay error (#1114).

The FFS layer (``central_force_sim``) integrates ``-k / r**n`` motion;
the SSIS layer owns the closed forms (Kepler ellipse for ``n = 2``, the
inverse-cube spiral for ``n = 3``) and Aoi owns the generic Binet
transform ``u = 1 / r``.  This module is the numerical comparison
between the two, so the simulation workshop can overlay the integrated
trajectory on the exact ``r(theta)`` with a measured error and a
conservation monitor rather than an eyeballed one, mirroring
``dome_membrane_error_sim`` for #1118.

With specific angular momentum ``h = r0 * v_perp0`` and
``u(0) = 1 / r0``, ``u'(0) = -vr0 / h``, the Binet equation gives

- ``n = 2``: ``u'' + u = k / h**2`` (ellipse / parabola / hyperbola),
- ``n = 3``: ``u'' + (1 - k / h**2) u = 0`` (trigonometric when
  ``k < h**2``, linear at equality, hyperbolic spiral fall when
  ``k > h**2``).

Other exponents have no elementary ``r(theta)`` and stay on the purely
numerical side, so they are rejected here.  Samples where the exact
``u(theta)`` is not positive (the closed form has left through
infinity) are reported as undefined instead of being compared.
"""

import math
from typing import Any

from .central_force_sim import simulate_central_force
from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int

_MAX_SAMPLES = 4096


def _exact_u(theta: float, *, exponent: float, k: float, h: float,
             u0: float, du0: float) -> float:
    """Closed-form ``u(theta) = 1 / r(theta)`` for exponent 2 or 3."""
    if exponent == 2.0:
        centre = k / (h * h)
        return centre + (u0 - centre) * math.cos(theta) + du0 * math.sin(theta)
    c = 1.0 - k / (h * h)
    if c > 0.0:
        omega = math.sqrt(c)
        return u0 * math.cos(omega * theta) + (du0 / omega) * math.sin(omega * theta)
    if c < 0.0:
        omega = math.sqrt(-c)
        return u0 * math.cosh(omega * theta) + (du0 / omega) * math.sinh(omega * theta)
    return u0 + du0 * theta


def _compare(run: dict[str, Any], *, exponent: float, k: float, h: float,
             u0: float, du0: float) -> tuple[list[dict[str, Any]], int]:
    """Overlay rows for one integrated run; also count undefined exacts."""
    rows: list[dict[str, Any]] = []
    undefined = 0
    theta = 0.0
    previous = None
    for sample in run["samples"]:
        raw = math.atan2(sample["y_m"], sample["x_m"])
        if previous is None:
            theta = raw
        else:
            # Unwrap so multi-revolution orbits keep a monotone theta.
            theta += (raw - previous + math.pi) % (2.0 * math.pi) - math.pi
        previous = raw
        u_exact = _exact_u(theta, exponent=exponent, k=k, h=h, u0=u0, du0=du0)
        if u_exact <= 0.0:
            undefined += 1
            continue
        r_exact = 1.0 / u_exact
        r_num = sample["radius_m"]
        rows.append({
            "time_s": sample["time_s"],
            "theta_deg": math.degrees(theta),
            "numeric_radius_m": r_num,
            "exact_radius_m": r_exact,
            "radius_error_m": r_num - r_exact,
            "radius_relative_error": (r_num - r_exact) / r_exact,
            "numeric_x_m": sample["x_m"],
            "numeric_y_m": sample["y_m"],
            "exact_x_m": r_exact * math.cos(theta),
            "exact_y_m": r_exact * math.sin(theta),
        })
    return rows, undefined


def simulate_central_force_error(
    duration_s: float = 1.0,
    steps: int = 1000,
    *,
    exponent: float = 3.0,
    k: float = 1.0,
    r0_m: float = 1.0,
    vr0_mps: float = 0.0,
    v_perp0_mps: float = 0.5,
    sample_count: int = 25,
) -> dict[str, Any]:
    """Compare the integrated orbit with the exact ``r(theta)``.

    Defaults are the #1114 headline case: the same initial conditions
    that orbit for ``n = 2`` spiral inward for ``n = 3``
    (``h = 0.5``, ``k / h**2 = 4``, hyperbolic Binet solution), sampled
    before the fall.  A second run with twice the steps gives the
    step-halving convergence ratio (velocity Verlet, so roughly 4
    while the nominal step, not the near-centre adaptive cap, binds).
    """
    n = validate_finite(exponent, "exponent", positive=True)
    if n not in (2.0, 3.0):
        raise ValueError("exponent must be 2 or 3 for a closed-form r(theta)")
    kk = validate_finite(k, "k", positive=True)
    r0 = validate_finite(r0_m, "r0_m", positive=True)
    vr0 = validate_finite(vr0_mps, "vr0_mps")
    v_perp = validate_finite(v_perp0_mps, "v_perp0_mps")
    if v_perp == 0.0:
        raise ValueError("v_perp0_mps must be nonzero (theta is undefined at h = 0)")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_positive_int(sample_count, "sample_count")
    if n_samples > _MAX_SAMPLES:
        raise ValueError(f"sample_count must be <= {_MAX_SAMPLES}")

    h = r0 * v_perp
    u0 = 1.0 / r0
    du0 = -vr0 / h

    def run(step_count: int) -> dict[str, Any]:
        return simulate_central_force(
            duration_s, step_count, exponent=n, k=kk, r0_m=r0,
            vr0_mps=vr0, v_perp0_mps=v_perp, sample_count=n_samples,
        )

    coarse = run(n_steps)
    rows, undefined = _compare(coarse, exponent=n, k=kk, h=h, u0=u0, du0=du0)
    if not rows:
        raise ValueError("no sample has a defined exact radius to compare")
    fine = run(2 * n_steps)
    fine_rows, _ = _compare(fine, exponent=n, k=kk, h=h, u0=u0, du0=du0)

    max_error = max(abs(row["radius_error_m"]) for row in rows)
    fine_max_error = (
        max(abs(row["radius_error_m"]) for row in fine_rows) if fine_rows else 0.0
    )
    rms_error = math.sqrt(
        sum(row["radius_error_m"] ** 2 for row in rows) / len(rows)
    )
    if n == 2.0:
        regime = "kepler_conic"
    elif kk > h * h:
        regime = "inverse_cube_hyperbolic_spiral"
    elif kk < h * h:
        regime = "inverse_cube_trigonometric"
    else:
        regime = "inverse_cube_linear"
    return {
        "duration_s": coarse["duration_s"],
        "steps": n_steps,
        "exponent": n,
        "outcome": coarse["outcome"],
        "regime": regime,
        "specific_angular_momentum_m2_s": h,
        "initial_energy_j_per_kg": coarse["initial_energy_j_per_kg"],
        "compared_sample_count": len(rows),
        "exact_undefined_sample_count": undefined,
        "max_radius_error_m": max_error,
        "rms_radius_error_m": rms_error,
        "final_radius_error_m": rows[-1]["radius_error_m"],
        "max_radius_error_doubled_steps_m": fine_max_error,
        "convergence_ratio": (
            max_error / fine_max_error if fine_max_error > 0.0 else float("inf")
        ),
        "max_energy_error_j_per_kg": coarse["max_energy_error_j_per_kg"],
        "max_angular_momentum_error_m2_s": (
            coarse["max_angular_momentum_error_m2_s"]
        ),
        "samples": numbered_observations(rows),
    }
