"""Rutherford Coulomb scattering: Verlet trajectory + still yield lattice.

Keeps the existing Velocity Verlet integrator for exam-science conservation
checks, and adds a closed-form impact-parameter → angle lattice that accepts
forward dominance of N ∝ 1/sin⁴(θ/2) against the SSIS reference (no animation).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports


def simulate_rutherford_scattering(
    duration_s: float = 4.0,
    steps: int = 4000,
    *,
    k_c: float = 1.0,
    mass_kg: float = 1.0,
    v_inf_mps: float = 2.0,
    impact_param_m: float = 0.5,
    x_start_m: float = -4.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 2D repulsive Coulomb scattering trajectory via Velocity Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    k = validate_finite(k_c, "k_c", positive=True)
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    v_inf = validate_finite(v_inf_mps, "v_inf_mps", positive=True)
    b = validate_finite(impact_param_m, "impact_param_m", positive=True)
    x = validate_finite(x_start_m, "x_start_m")
    if x >= 0.0:
        raise ValueError("x_start_m must be < 0")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    y = b
    vx = v_inf
    vy = 0.0
    dt = t_end / n_steps

    def _accel(px: float, py: float) -> tuple[float, float]:
        r_sq = px * px + py * py
        r = math.sqrt(r_sq)
        if r == 0.0:
            raise ValueError("scattering radius collapsed to zero")
        factor = k / (m * r_sq * r)
        return factor * px, factor * py

    def _metrics(px: float, py: float, pvx: float, pvy: float) -> tuple[float, float, float]:
        r = math.hypot(px, py)
        energy = 0.5 * m * (pvx * pvx + pvy * pvy) + k / r
        lz = m * (px * pvy - py * pvx)
        return r, energy, lz

    r0, e0, l0 = _metrics(x, y, vx, vy)
    r_min_seen = r0
    max_energy_error = 0.0
    max_lz_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "y_m": y,
                "vx_mps": vx,
                "vy_mps": vy,
                "radius_m": r0,
                "total_energy_j": e0,
                "angular_momentum_z_kg_m2_s": l0,
            }
        )

    ax, ay = _accel(x, y)
    for step in range(1, n_steps + 1):
        x = x + vx * dt + 0.5 * ax * dt * dt
        y = y + vy * dt + 0.5 * ay * dt * dt
        ax_new, ay_new = _accel(x, y)
        vx = vx + 0.5 * (ax + ax_new) * dt
        vy = vy + 0.5 * (ay + ay_new) * dt
        ax, ay = ax_new, ay_new

        r, energy, lz = _metrics(x, y, vx, vy)
        r_min_seen = min(r_min_seen, r)
        max_energy_error = max(max_energy_error, abs(energy - e0))
        max_lz_error = max(max_lz_error, abs(lz - l0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "radius_m": r,
                    "total_energy_j": energy,
                    "angular_momentum_z_kg_m2_s": lz,
                }
            )

    r_f, e_f, l_f = _metrics(x, y, vx, vy)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "r_min_m": r_min_seen,
        "initial_energy_j": e0,
        "total_energy_j": e_f,
        "max_energy_error_j": max_energy_error,
        "angular_momentum_z_kg_m2_s": l_f,
        "max_angular_momentum_error_kg_m2_s": max_lz_error,
        "samples": samples,
    }


def _ssis():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_rutherford_scattering",
        Path(__file__).resolve().parents[1] / "vendor/ssis_rutherford_scattering_reference.py",
    )


def simulate_rutherford_scatter(
    *,
    samples: int = 32,
    b_min_m: float = 10.0,
    b_max_m: float = 5000.0,
) -> dict[str, Any]:
    """Map a log-spaced impact-parameter grid to scattering angles and yields.

    Defaults use didactic SSIS units (k·qα·qAu, KE) with a wide b span so the
    lattice includes both large-angle and forward (<30°) scatters.
    """
    n = validate_positive_int(samples, "samples")
    if n < 4:
        raise ValueError("samples must be >= 4")
    b0 = validate_finite(b_min_m, "b_min_m", positive=True)
    b1 = validate_finite(b_max_m, "b_max_m", positive=True)
    if b1 <= b0:
        raise ValueError("b_max_m must be > b_min_m")
    ref = _ssis()
    ratios = []
    thetas = []
    yields = []
    for i in range(n):
        t = i / (n - 1)
        b = b0 * (b1 / b0) ** t
        row = ref.scattering_angle_from_impact_parameter(b)
        theta = row["scattering_angle_rad"]
        # Skip singular endpoints for the 1/sin⁴ yield.
        if not 1e-6 < theta < math.pi - 1e-6:
            continue
        y = ref.relative_yield(theta)
        ratios.append(b)
        thetas.append(row["scattering_angle_deg"])
        yields.append(y["relative_yield"])
    if len(thetas) < 4:
        raise ValueError("impact-parameter grid produced too few interior angles")
    fwd = ref.forward_dominance()
    bounced = sum(1 for th in thetas if th >= 90.0)
    straight = sum(1 for th in thetas if th < 30.0)
    return {
        "impact_parameter_m": ratios,
        "theta_deg": thetas,
        "relative_n": yields,
        "straight_count": straight,
        "bounced_count": bounced,
        "forward_ratio": fwd["forward_over_backward_yield"],
        "forward_dominant": bool(fwd["mostly_forward"]),
        "mostly_forward": straight >= bounced,
    }
