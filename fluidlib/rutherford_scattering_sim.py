"""Discrete-time Velocity Verlet simulation for Rutherford Coulomb scattering."""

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
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    k = _validate_finite(k_c, "k_c", positive=True)
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    v_inf = _validate_finite(v_inf_mps, "v_inf_mps", positive=True)
    b = _validate_finite(impact_param_m, "impact_param_m", positive=True)
    x = _validate_finite(x_start_m, "x_start_m")
    if x >= 0.0:
        raise ValueError("x_start_m must be < 0")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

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

    sample_idx = _sample_indices(n_steps, n_samples)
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
