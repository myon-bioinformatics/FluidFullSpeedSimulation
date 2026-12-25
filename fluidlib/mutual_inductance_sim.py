"""Discrete-time RK4 simulation for two mutually coupled symmetric LC circuits."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_mutual_inductance_lc(
    duration_s: float = 4.0,
    steps: int = 2000,
    *,
    inductance_h: float = 1.0,
    mutual_m_h: float = 0.2,
    capacitance_f: float = 0.25,
    q1_0_c: float = 2.0,
    q2_0_c: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two mutually coupled LC loops via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    l = validate_finite(inductance_h, "inductance_h", positive=True)
    m = validate_finite(mutual_m_h, "mutual_m_h", nonnegative=True)
    if m >= l:
        raise ValueError("mutual_m_h must be < inductance_h")
    c = validate_finite(capacitance_f, "capacitance_f", positive=True)
    q1 = validate_finite(q1_0_c, "q1_0_c")
    q2 = validate_finite(q2_0_c, "q2_0_c")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    i1 = 0.0
    i2 = 0.0
    l_plus, l_minus = l + m, l - m
    coupling = m / l_plus

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float, float, float, float]:
        sq1, sq2, si1, si2 = state
        # Apply the common-mode inverse to both charges, then correct
        # their difference. This avoids L**2 - M**2 near M=L and keeps
        # small independent signals when M=0.
        correction = coupling * (sq1 - sq2) / l_minus
        return si1, si2, -(sq1 / l_plus + correction) / c, -(sq2 / l_plus - correction) / c

    def _energy(sq1: float, sq2: float, si1: float, si2: float) -> float:
        cap_e = 0.5 * (sq1 * sq1 + sq2 * sq2) / c
        i_plus, i_minus = 0.5 * (si1 + si2), 0.5 * (si1 - si2)
        mag_e = l_plus * i_plus * i_plus + l_minus * i_minus * i_minus
        return cap_e + mag_e

    e0 = _energy(q1, q2, i1, i2)
    max_energy_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "q1_c": q1,
                "q2_c": q2,
                "i1_a": i1,
                "i2_a": i2,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        q1, q2, i1, i2 = rk4_step(_deriv, (step - 1) * dt, (q1, q2, i1, i2), dt)
        energy = _energy(q1, q2, i1, i2)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "q1_c": q1,
                    "q2_c": q2,
                    "i1_a": i1,
                    "i2_a": i2,
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "q1_c": q1,
        "q2_c": q2,
        "i1_a": i1,
        "i2_a": i2,
        "initial_energy_j": e0,
        "total_energy_j": _energy(q1, q2, i1, i2),
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
