"""Discrete-time RK4 simulation for 3D charged particle motion in crossed E and B fields."""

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


def simulate_charged_particle_em(
    duration_s: float = 4.0,
    steps: int = 2000,
    *,
    mass_kg: float = 1.0,
    charge_c: float = 1.0,
    bz_tesla: float = 2.0,
    ey_v_per_m: float = 1.0,
    vx0_mps: float = 1.0,
    vy0_mps: float = 0.0,
    vz0_mps: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 3D Lorentz force motion in uniform E=(0,Ey,0), B=(0,0,Bz) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    q = _validate_finite(charge_c, "charge_c")
    if q == 0.0:
        raise ValueError("charge_c must be non-zero")
    bz = _validate_finite(bz_tesla, "bz_tesla")
    if bz == 0.0:
        raise ValueError("bz_tesla must be non-zero")
    ey = _validate_finite(ey_v_per_m, "ey_v_per_m")
    vx = _validate_finite(vx0_mps, "vx0_mps")
    vy = _validate_finite(vy0_mps, "vy0_mps")
    vz = _validate_finite(vz0_mps, "vz0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    x = 0.0
    y = 0.0
    z = 0.0
    e_work = 0.0
    k0 = 0.5 * m * (vx * vx + vy * vy + vz * vz)
    max_energy_error = 0.0

    def _deriv(svx: float, svy: float, svz: float) -> tuple[float, float, float, float, float, float]:
        ax = (q * svy * bz) / m
        ay = (q * (ey - svx * bz)) / m
        dw = q * ey * svy
        return svx, svy, svz, ax, ay, dw

    def _metrics(svx: float, svy: float, svz: float, ew: float) -> tuple[float, float]:
        ke = 0.5 * m * (svx * svx + svy * svy + svz * svz)
        return ke, ke - ew

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        ke0, bal0 = _metrics(vx, vy, vz, e_work)
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "y_m": y,
                "z_m": z,
                "vx_mps": vx,
                "vy_mps": vy,
                "vz_mps": vz,
                "kinetic_energy_j": ke0,
                "electric_work_j": e_work,
                "energy_balance_j": bal0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(vx, vy, vz)
        k2 = _deriv(vx + 0.5 * dt * k1[3], vy + 0.5 * dt * k1[4], vz)
        k3 = _deriv(vx + 0.5 * dt * k2[3], vy + 0.5 * dt * k2[4], vz)
        k4 = _deriv(vx + dt * k3[3], vy + dt * k3[4], vz)

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        z += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        vx += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
        vy += (dt / 6.0) * (k1[4] + 2.0 * k2[4] + 2.0 * k3[4] + k4[4])
        e_work += (dt / 6.0) * (k1[5] + 2.0 * k2[5] + 2.0 * k3[5] + k4[5])

        ke, bal = _metrics(vx, vy, vz, e_work)
        max_energy_error = max(max_energy_error, abs(bal - k0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "z_m": z,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "vz_mps": vz,
                    "kinetic_energy_j": ke,
                    "electric_work_j": e_work,
                    "energy_balance_j": bal,
                }
            )

    ke_f, bal_f = _metrics(vx, vy, vz, e_work)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "z_m": z,
        "vx_mps": vx,
        "vy_mps": vy,
        "vz_mps": vz,
        "kinetic_energy_j": ke_f,
        "electric_work_j": e_work,
        "initial_energy_j": k0,
        "energy_balance_j": bal_f,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
