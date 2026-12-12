"""Discrete-time RK4 simulation for two-phase Henry's law gas-liquid mass transfer."""

from typing import Any

from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_henry_partition(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    vol_gas_l: float = 2.0,
    vol_liq_l: float = 1.0,
    henry_h: float = 0.5,
    k_transfer_per_s: float = 0.4,
    c_gas_0: float = 1.0,
    c_liq_0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-phase gas-liquid mass transfer via RK4.

    Require lambda * dt <= 1 for lambda = k * (1 + Vl / (Vg * H)).
    This conservative physical-stage limit keeps each RK4 stage between the
    initial and equilibrium concentrations; it is not RK4's absolute stability
    limit or an accuracy guarantee. Increase steps to check convergence.
    Reject nonfinite or negative states instead of clipping concentrations.
    """
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    vg = validate_finite(vol_gas_l, "vol_gas_l", positive=True)
    vl = validate_finite(vol_liq_l, "vol_liq_l", positive=True)
    h = validate_finite(henry_h, "henry_h", positive=True)
    k = validate_finite(k_transfer_per_s, "k_transfer_per_s", positive=True)
    cg = validate_finite(c_gas_0, "c_gas_0", nonnegative=True)
    cl = validate_finite(c_liq_0, "c_liq_0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    m_tot = validate_finite(vg * cg + vl * cl, "total_moles", nonnegative=True)
    dt = t_end / n_steps
    max_mass_error = 0.0
    volume_ratio = 0.0
    if t_end > 0.0:
        dt = validate_finite(dt, "time step", positive=True)
        volume_ratio = validate_finite(vl / vg, "liquid/gas volume ratio")
        rate = validate_finite(k + volume_ratio * (k / h), "relaxation rate")
        relaxation_step = validate_finite(rate * dt, "RK4 relaxation step")
        if relaxation_step > 1.0:
            raise ValueError("RK4 exceeds the conservative physical-stage limit (lambda * dt <= 1); increase steps")

    def _deriv(scg: float, scl: float) -> tuple[float, float]:
        if t_end == 0.0:
            return 0.0, 0.0
        scg = validate_finite(scg, "RK4 gas concentration", nonnegative=True)
        scl = validate_finite(scl, "RK4 liquid concentration", nonnegative=True)
        flux = validate_finite(k * (scg / h - scl), "RK4 transfer flux")
        return validate_finite(-volume_ratio * flux, "RK4 gas derivative"), flux

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "c_gas": cg, "c_liq": cl})

    for step in range(1, n_steps + 1):
        d1 = _deriv(cg, cl)
        d2 = _deriv(cg + 0.5 * dt * d1[0], cl + 0.5 * dt * d1[1])
        d3 = _deriv(cg + 0.5 * dt * d2[0], cl + 0.5 * dt * d2[1])
        d4 = _deriv(cg + dt * d3[0], cl + dt * d3[1])

        cg += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        cl += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        cg = validate_finite(cg, "RK4 gas concentration", nonnegative=True)
        cl = validate_finite(cl, "RK4 liquid concentration", nonnegative=True)

        mass = validate_finite(vg * cg + vl * cl, "RK4 total_moles", nonnegative=True)
        max_mass_error = max(max_mass_error, abs(mass - m_tot))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "c_gas": cg, "c_liq": cl})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_gas": cg,
        "c_liq": cl,
        "total_moles": m_tot,
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
