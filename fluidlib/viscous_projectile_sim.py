"""Discrete-time RK4 simulation for projectile motion with linear viscous drag."""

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


def simulate_viscous_projectile(
    duration_s: float = 2.0,
    steps: int = 2000,
    *,
    mass_kg: float = 1.0,
    drag_coeff: float = 0.2,
    g_mps2: float = 9.8,
    vx0_mps: float = 10.0,
    vy0_mps: float = 12.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 2D projectile motion with F_drag = -b * v via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    b = _validate_finite(drag_coeff, "drag_coeff", positive=True)
    g = _validate_finite(g_mps2, "g_mps2", positive=True)
    vx = _validate_finite(vx0_mps, "vx0_mps")
    vy = _validate_finite(vy0_mps, "vy0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    x = 0.0
    y = 0.0
    drag_work = 0.0
    e0 = 0.5 * m * (vx * vx + vy * vy)
    max_energy_error = 0.0

    def _deriv(svx: float, svy: float) -> tuple[float, float, float, float, float]:
        ax = -(b / m) * svx
        ay = -g - (b / m) * svy
        dw = b * (svx * svx + svy * svy)
        return svx, svy, ax, ay, dw

    def _metrics(sy: float, svx: float, svy: float, dw: float) -> tuple[float, float, float]:
        ke = 0.5 * m * (svx * svx + svy * svy)
        pe = m * g * sy
        total = ke + pe + dw
        return ke, pe, total

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        ke0, pe0, tot0 = _metrics(y, vx, vy, drag_work)
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "y_m": y,
                "vx_mps": vx,
                "vy_mps": vy,
                "kinetic_energy_j": ke0,
                "potential_energy_j": pe0,
                "drag_dissipated_j": drag_work,
                "total_energy_j": tot0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(vx, vy)
        k2 = _deriv(vx + 0.5 * dt * k1[2], vy + 0.5 * dt * k1[3])
        k3 = _deriv(vx + 0.5 * dt * k2[2], vy + 0.5 * dt * k2[3])
        k4 = _deriv(vx + dt * k3[2], vy + dt * k3[3])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        vx += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        vy += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
        drag_work += (dt / 6.0) * (k1[4] + 2.0 * k2[4] + 2.0 * k3[4] + k4[4])

        ke, pe, tot = _metrics(y, vx, vy, drag_work)
        max_energy_error = max(max_energy_error, abs(tot - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "kinetic_energy_j": ke,
                    "potential_energy_j": pe,
                    "drag_dissipated_j": drag_work,
                    "total_energy_j": tot,
                }
            )

    ke_f, pe_f, tot_f = _metrics(y, vx, vy, drag_work)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "kinetic_energy_j": ke_f,
        "potential_energy_j": pe_f,
        "drag_dissipated_j": drag_work,
        "initial_energy_j": e0,
        "total_energy_j": tot_f,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
