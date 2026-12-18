"""Independent Bernoulli + inviscid cylinder potential-flow reference (stdlib only).

Closed-form identities for steady incompressible flow along a streamline and
for the classical 2-D potential flow around a circular cylinder (with optional
circulation). These functions do not run, fit or validate a particular
simulation engine. Viscous wake drag and real airfoil boundary-layer
separation are out of scope — d'Alembert's paradox is reported explicitly.
"""

from __future__ import annotations

import math


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value


def bernoulli_head(
    pressure_pa: float,
    speed_mps: float,
    height_m: float = 0.0,
    *,
    density_kg_m3: float = 1.225,
    g_mps2: float = 9.80665,
) -> float:
    """Return H = p + ½ρ|v|² + ρgh [Pa] for one state on a streamline."""
    p = _finite(pressure_pa, "pressure_pa")
    v = _finite(speed_mps, "speed_mps", nonnegative=True)
    h = _finite(height_m, "height_m")
    rho = _finite(density_kg_m3, "density_kg_m3", positive=True)
    g = _finite(g_mps2, "g_mps2", positive=True)
    return p + 0.5 * rho * v * v + rho * g * h


def pressure_from_bernoulli(
    head_pa: float,
    speed_mps: float,
    height_m: float = 0.0,
    *,
    density_kg_m3: float = 1.225,
    g_mps2: float = 9.80665,
) -> float:
    """Invert Bernoulli for static pressure [Pa] given H, |v| and height."""
    head = _finite(head_pa, "head_pa")
    v = _finite(speed_mps, "speed_mps", nonnegative=True)
    h = _finite(height_m, "height_m")
    rho = _finite(density_kg_m3, "density_kg_m3", positive=True)
    g = _finite(g_mps2, "g_mps2", positive=True)
    return head - 0.5 * rho * v * v - rho * g * h


def pressure_coefficient(speed_mps: float, freestream_mps: float) -> float:
    """Cp = 1 − (v/U)² for incompressible Bernoulli (same height)."""
    v = _finite(speed_mps, "speed_mps", nonnegative=True)
    u = _finite(freestream_mps, "freestream_mps", positive=True)
    ratio = v / u
    return 1.0 - ratio * ratio


def cylinder_surface_speed(
    theta_rad: float,
    *,
    freestream_mps: float = 1.0,
    radius_m: float = 1.0,
    circulation_m2_s: float = 0.0,
) -> float:
    """Tangential speed on the cylinder surface for potential flow with Γ.

    v_θ(a, θ) = −2 U sin θ − Γ/(2π a). The returned value is |v_θ|.
    """
    theta = _finite(theta_rad, "theta_rad")
    u = _finite(freestream_mps, "freestream_mps", positive=True)
    a = _finite(radius_m, "radius_m", positive=True)
    gamma = _finite(circulation_m2_s, "circulation_m2_s")
    return abs(-2.0 * u * math.sin(theta) - gamma / (2.0 * math.pi * a))


def cylinder_surface_cp(
    theta_rad: float,
    *,
    freestream_mps: float = 1.0,
    radius_m: float = 1.0,
    circulation_m2_s: float = 0.0,
) -> float:
    """Surface pressure coefficient for potential flow past a cylinder."""
    speed = cylinder_surface_speed(
        theta_rad,
        freestream_mps=freestream_mps,
        radius_m=radius_m,
        circulation_m2_s=circulation_m2_s,
    )
    return pressure_coefficient(speed, freestream_mps)


def cylinder_force_coefficients(
    *,
    freestream_mps: float = 1.0,
    radius_m: float = 1.0,
    circulation_m2_s: float = 0.0,
    samples: int = 256,
) -> dict[str, float]:
    """Integrate surface Cp to Cd and Cl (trapezoid on θ ∈ [0, 2π)).

    Without circulation both coefficients vanish (d'Alembert). With Γ the
    Kutta–Joukowski lift Cl = Γ/(U a) is recovered; Cd remains zero.
    """
    u = _finite(freestream_mps, "freestream_mps", positive=True)
    a = _finite(radius_m, "radius_m", positive=True)
    gamma = _finite(circulation_m2_s, "circulation_m2_s")
    n = samples
    if type(n) is not int or n < 8:
        raise ValueError("samples must be an integer >= 8")
    dtheta = 2.0 * math.pi / n
    fx = 0.0
    fy = 0.0
    for k in range(n):
        theta = (k + 0.5) * dtheta
        cp = cylinder_surface_cp(
            theta,
            freestream_mps=u,
            radius_m=a,
            circulation_m2_s=gamma,
        )
        # Outward normal: (cos θ, sin θ). Force ~ −∮ Cp n a dθ / (½ρ U² · 2a).
        fx -= cp * math.cos(theta) * dtheta
        fy -= cp * math.sin(theta) * dtheta
    # Normalize by diameter reference 2a → divide by 2 after ∮ Cp n dθ.
    cd = fx / 2.0
    cl = fy / 2.0
    return {
        "drag_coefficient": cd,
        "lift_coefficient": cl,
        "kutta_joukowski_cl": gamma / (u * a) if gamma != 0.0 else 0.0,
        "samples": float(n),
    }


def kutta_joukowski_lift(
    *,
    freestream_mps: float = 1.0,
    circulation_m2_s: float = 1.0,
    density_kg_m3: float = 1.225,
) -> float:
    """Lift per unit span L' = ρ U Γ [N/m] (2-D Kutta–Joukowski)."""
    u = _finite(freestream_mps, "freestream_mps", positive=True)
    gamma = _finite(circulation_m2_s, "circulation_m2_s")
    rho = _finite(density_kg_m3, "density_kg_m3", positive=True)
    return rho * u * gamma


def cylinder_surface_samples(
    *,
    freestream_mps: float = 1.0,
    radius_m: float = 1.0,
    circulation_m2_s: float = 0.0,
    samples: int = 16,
) -> list[dict[str, float]]:
    """Even θ samples of surface speed and Cp for still spatial/compare panels."""
    u = _finite(freestream_mps, "freestream_mps", positive=True)
    a = _finite(radius_m, "radius_m", positive=True)
    gamma = _finite(circulation_m2_s, "circulation_m2_s")
    n = samples
    if type(n) is not int or n < 3:
        raise ValueError("samples must be an integer >= 3")
    rows: list[dict[str, float]] = []
    for k in range(n):
        theta = 2.0 * math.pi * k / n
        speed = cylinder_surface_speed(
            theta, freestream_mps=u, radius_m=a, circulation_m2_s=gamma
        )
        rows.append(
            {
                "theta_rad": theta,
                "x_m": a * math.cos(theta),
                "y_m": a * math.sin(theta),
                "speed_mps": speed,
                "cp": pressure_coefficient(speed, u),
            }
        )
    return rows


def streamline_head_residual(
    states: list[dict[str, float]],
    *,
    density_kg_m3: float = 1.225,
    g_mps2: float = 9.80665,
) -> float:
    """Max |H − H0| along a list of {pressure_pa, speed_mps, height_m} samples."""
    if not states:
        raise ValueError("states must be nonempty")
    heads = [
        bernoulli_head(
            row["pressure_pa"],
            row["speed_mps"],
            row.get("height_m", 0.0),
            density_kg_m3=density_kg_m3,
            g_mps2=g_mps2,
        )
        for row in states
    ]
    h0 = heads[0]
    return max(abs(h - h0) for h in heads)
