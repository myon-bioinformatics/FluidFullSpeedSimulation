"""Exact discrete-time random-walk mixing simulation on symmetric group S_n (stdlib only).

Demonstrates dynamically how parity divides S_n into two cosets (A_n and odd permutations):
- Odd generators (``adjacent_transpositions``, ``all_transpositions``) mix uniformly over S_n.
- Even generators (``three_cycles``) remain strictly trapped inside A_n (``even_mass == 1.0``).
"""

from __future__ import annotations

import itertools
import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int

_VALID_GENERATORS = ("adjacent_transpositions", "three_cycles", "all_transpositions")


def _check_degree(value: object) -> int:
    if type(value) is not int or not 2 <= value <= 5:
        raise ValueError(f"degree must be an integer in [2, 5], got {value!r}")
    return value


def _is_even_perm(perm: tuple[int, ...]) -> bool:
    inversions = 0
    n = len(perm)
    for i in range(n):
        for j in range(i + 1, n):
            if perm[i] > perm[j]:
                inversions += 1
    return (inversions % 2) == 0


def _compose(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(a[b[i]] for i in range(len(a)))


def _invert(p: tuple[int, ...]) -> tuple[int, ...]:
    inv = [0] * len(p)
    for i, target in enumerate(p):
        inv[target] = i
    return tuple(inv)


def _generators(degree: int, name: str) -> list[tuple[int, ...]]:
    base = list(range(degree))
    gens: list[tuple[int, ...]] = []
    if name == "adjacent_transpositions":
        for i in range(degree - 1):
            p = list(base)
            p[i], p[i + 1] = p[i + 1], p[i]
            gens.append(tuple(p))
    elif name == "all_transpositions":
        for i in range(degree):
            for j in range(i + 1, degree):
                p = list(base)
                p[i], p[j] = p[j], p[i]
                gens.append(tuple(p))
    elif name == "three_cycles":
        if degree < 3:
            raise ValueError("three_cycles requires degree >= 3")
        for i, j, k in itertools.combinations(range(degree), 3):
            p1 = list(base)
            p1[i], p1[j], p1[k] = base[j], base[k], base[i]
            gens.append(tuple(p1))
            p2 = list(base)
            p2[i], p2[j], p2[k] = base[k], base[i], base[j]
            gens.append(tuple(p2))
    else:
        raise ValueError(f"generator_set must be one of {_VALID_GENERATORS}, got {name!r}")
    return gens


def simulate_symmetry_walk(
    degree: int = 4,
    steps: int = 40,
    *,
    generator_set: str = "adjacent_transpositions",
    lazy_prob: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Evolve the exact probability law of a lazy random walk on S_n from the identity."""
    n = _check_degree(degree)
    n_steps = validate_positive_int(steps, "steps")
    alpha = validate_finite(lazy_prob, "lazy_prob", nonnegative=True)
    if alpha >= 1.0:
        raise ValueError(f"lazy_prob must be in [0.0, 1.0), got {lazy_prob!r}")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    gens = _generators(n, generator_set)
    elements = [tuple(p) for p in itertools.permutations(range(n))]
    order = len(elements)
    index = {g: i for i, g in enumerate(elements)}
    even_mask = [_is_even_perm(g) for g in elements]
    inv_gens = [_invert(s) for s in gens]
    transitions = [[index[_compose(g, s_inv)] for s_inv in inv_gens] for g in elements]

    probs = [0.0] * order
    probs[index[tuple(range(n))]] = 1.0
    uniform = 1.0 / order
    step_weight = (1.0 - alpha) / len(gens)
    max_prob_error = 0.0

    def _stats(step_num: int, dist: list[float]) -> dict[str, float | int]:
        even_mass = sum(p for p, is_e in zip(dist, even_mask, strict=True) if is_e)
        odd_mass = sum(p for p, is_e in zip(dist, even_mask, strict=True) if not is_e)
        tv = 0.5 * sum(abs(p - uniform) for p in dist)
        entropy = -sum(p * math.log2(p) for p in dist if p > 0.0)
        return {
            "step": step_num,
            "even_mass": even_mass,
            "odd_mass": odd_mass,
            "total_variation_distance": tv,
            "shannon_entropy_bits": entropy,
        }

    sample_idx = sample_indices(n_steps, n_samples) if n_samples > 0 else {0, n_steps}
    records: list[dict[str, float | int]] = []
    if 0 in sample_idx:
        records.append(_stats(0, probs))

    for step in range(1, n_steps + 1):
        nxt = [
            alpha * probs[i] + step_weight * sum(probs[prev] for prev in transitions[i])
            for i in range(order)
        ]
        max_prob_error = max(max_prob_error, abs(sum(nxt) - 1.0))
        probs = nxt
        if step in sample_idx:
            records.append(_stats(step, probs))

    final_stats = _stats(n_steps, probs)
    support = [list(elements[i]) for i, p in enumerate(probs) if p > 1e-12]
    return {
        "model": "symmetric_group_random_walk",
        "degree": n,
        "group_order": order,
        "generator_set": generator_set,
        "lazy_prob": alpha,
        "steps": n_steps,
        "max_prob_error": max_prob_error,
        "final_even_mass": final_stats["even_mass"],
        "final_odd_mass": final_stats["odd_mass"],
        "final_tv_distance": final_stats["total_variation_distance"],
        "final_entropy_bits": final_stats["shannon_entropy_bits"],
        "support_size": len(support),
        "support": support,
        "observations": numbered_observations(records),
    }
