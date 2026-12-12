"""Discrete-time RK4 simulation for carrier-mediated facilitated membrane transport."""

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


def simulate_facilitated_transport(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    vol_out_l: float = 1.0,
    vol_in_l: float = 1.0,
    c_out_0: float = 2.0,
    c_in_0: float = 0.0,
    j_max: float = 0.5,
    k_t: float = 0.4,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-compartment carrier-mediated facilitated diffusion via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    v_out = _validate_finite(vol_out_l, "vol_out_l", positive=True)
    v_in = _validate_finite(vol_in_l, "vol_in_l", positive=True)
    cout = _validate_finite(c_out_0, "c_out_0", nonnegative=True)
    cin = _validate_finite(c_in_0, "c_in_0", nonnegative=True)
    jmax = _validate_finite(j_max, "j_max", positive=True)
    kt = _validate_finite(k_t, "k_t", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    m_tot = v_out * cout + v_in * cin
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _flux(so: float, si: float) -> float:
        so_c = max(so, 0.0)
        si_c = max(si, 0.0)
        return jmax * ((so_c / (kt + so_c)) - (si_c / (kt + si_c)))

    def _deriv(so: float, si: float) -> tuple[float, float]:
        j = _flux(so, si)
        return -j / v_out, j / v_in

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "c_out": cout, "c_in": cin, "net_flux": _flux(cout, cin)})

    for step in range(1, n_steps + 1):
        d1 = _deriv(cout, cin)
        d2 = _deriv(cout + 0.5 * dt * d1[0], cin + 0.5 * dt * d1[1])
        d3 = _deriv(cout + 0.5 * dt * d2[0], cin + 0.5 * dt * d2[1])
        d4 = _deriv(cout + dt * d3[0], cin + dt * d3[1])

        cout += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        cin += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])

        max_mass_error = max(max_mass_error, abs((v_out * cout + v_in * cin) - m_tot))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "c_out": cout,
                    "c_in": cin,
                    "net_flux": _flux(cout, cin),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_out": cout,
        "c_in": cin,
        "net_flux": _flux(cout, cin),
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
