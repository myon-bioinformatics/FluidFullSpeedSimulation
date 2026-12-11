"""Discrete-time RK4 simulation for the SIR epidemic compartmental model."""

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


def simulate_sir_epidemic(
    duration_s: float = 60.0,
    steps: int = 2400,
    *,
    population: float = 1000.0,
    beta: float = 0.4,
    gamma: float = 0.1,
    s0: float = 990.0,
    i0: float = 10.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate SIR epidemic dynamics and verify population & first-integral invariants."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    n_pop = _validate_finite(population, "population", positive=True)
    b_rate = _validate_finite(beta, "beta", positive=True)
    g_rate = _validate_finite(gamma, "gamma", positive=True)
    s = _validate_finite(s0, "s0", positive=True)
    i = _validate_finite(i0, "i0", positive=True)
    if s + i > n_pop + 1e-9:
        raise ValueError("s0 + i0 must not exceed population")
    r = n_pop - s - i
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    s_thresh = n_pop * g_rate / b_rate

    def _deriv(ss: float, si: float) -> tuple[float, float, float]:
        inf_rate = b_rate * ss * si / n_pop
        rec_rate = g_rate * si
        return -inf_rate, inf_rate - rec_rate, rec_rate

    def _invariant(ss: float, si: float) -> float:
        return si + ss - s_thresh * math.log(ss)

    c0 = _invariant(s, i)
    max_pop_error = 0.0
    max_inv_error = 0.0
    peak_infected = i

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "susceptible": s,
                "infected": i,
                "recovered": r,
                "invariant_c": c0,
            }
        )

    for step in range(1, n_steps + 1):
        d1 = _deriv(s, i)
        d2 = _deriv(s + 0.5 * dt * d1[0], i + 0.5 * dt * d1[1])
        d3 = _deriv(s + 0.5 * dt * d2[0], i + 0.5 * dt * d2[1])
        d4 = _deriv(s + dt * d3[0], i + dt * d3[1])

        s += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        i += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        r += (dt / 6.0) * (d1[2] + 2.0 * d2[2] + 2.0 * d3[2] + d4[2])

        peak_infected = max(peak_infected, i)
        max_pop_error = max(max_pop_error, abs((s + i + r) - n_pop))
        inv = _invariant(s, i)
        max_inv_error = max(max_inv_error, abs(inv - c0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "susceptible": s,
                    "infected": i,
                    "recovered": r,
                    "invariant_c": inv,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "susceptible": s,
        "infected": i,
        "recovered": r,
        "peak_infected": peak_infected,
        "max_population_error": max_pop_error,
        "max_invariant_error": max_inv_error,
        "samples": samples,
    }
