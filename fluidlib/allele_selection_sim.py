"""Discrete-generation simulation for diploid natural selection."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_allele_selection(
    generations: int = 50,
    *,
    p0: float = 0.1,
    w_aa: float = 1.0,
    w_ab: float = 1.0,
    w_bb: float = 0.8,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Simulate discrete-generation allele frequency evolution under selection."""
    n_gen = validate_positive_int(generations, "generations")
    p = validate_finite(p0, "p0", nonnegative=True)
    if p > 1.0:
        raise ValueError("p0 must be <= 1")
    waa = validate_finite(w_aa, "w_aa", nonnegative=True)
    wab = validate_finite(w_ab, "w_ab", nonnegative=True)
    wbb = validate_finite(w_bb, "w_bb", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    def _mean_fitness(pv: float) -> float:
        qv = 1.0 - pv
        return pv * pv * waa + 2.0 * pv * qv * wab + qv * qv * wbb

    w0 = _mean_fitness(p)
    if w0 <= 0.0:
        raise ValueError("initial mean fitness must be > 0")

    sample_idx = sample_indices(n_gen, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"generation": 0.0, "p": p, "q": 1.0 - p, "mean_fitness": w0})

    for gen in range(1, n_gen + 1):
        q = 1.0 - p
        w_bar = _mean_fitness(p)
        p = (p * p * waa + p * q * wab) / w_bar
        w_next = _mean_fitness(p)
        if gen in sample_idx:
            samples.append(
                {
                    "generation": float(gen),
                    "p": p,
                    "q": 1.0 - p,
                    "mean_fitness": w_next,
                }
            )

    return {
        "generations": n_gen,
        "p": p,
        "q": 1.0 - p,
        "initial_mean_fitness": w0,
        "mean_fitness": _mean_fitness(p),
        "samples": numbered_observations(samples),
    }
