"""Discrete quantum-walk simulation on C_N rings and unitary orbit simulation on C^d (stdlib only).

Reuses ``fluidlib.rk4.rk4_step``, ``fluidlib.observation_axis.numbered_observations``, and
``fluidlib.simulation_inputs``:
- ``simulate_cyclic_quantum_walk``: RK4 Schrödinger evolution on a C_N tight-binding ring
  (N=4 square 90°, N=6 benzene 60°, general 3<=N<=32) cross-checked against exact Bloch/DFT evolution.
- ``simulate_complex_monomial_orbit``: iterates unitary monomial action U in C_m ≀ S_d on C^d,
  tracking Hermitian norm conservation and numerical vector first-return period.
"""

from __future__ import annotations

import cmath
import math
from collections.abc import Sequence
from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int

__all__ = (
    "simulate_cyclic_quantum_walk",
    "simulate_complex_monomial_orbit",
)


def _check_int_range(value: object, name: str, *, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}], got {value!r}")
    return value


def _bloch_state(n: int, j0: int, hopping: float, t: float) -> list[complex]:
    energies = [-2.0 * hopping * math.cos(math.tau * k / n) for k in range(n)]
    state: list[complex] = []
    for j in range(n):
        amp = sum(
            cmath.rect(1.0, -energies[k] * t + math.tau * k * (j - j0) / n)
            for k in range(n)
        ) / n
        state.append(amp)
    return state


def simulate_cyclic_quantum_walk(
    sites: int = 6,
    duration_s: float = 4.0,
    steps: int = 400,
    *,
    hopping_rate: float = 1.0,
    initial_site: int = 0,
    sample_count: int = 40,
) -> dict[str, Any]:
    """Integrate ``i dψ/dt = -J (ψ_{j-1} + ψ_{j+1})`` on a C_N ring via RK4 vs Bloch/DFT exact solution."""
    n = _check_int_range(sites, "sites", low=3, high=32)
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    hopping = validate_finite(hopping_rate, "hopping_rate")
    j0 = _check_int_range(initial_site, "initial_site", low=0, high=n - 1)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    y = [0.0] * (2 * n)
    y[2 * j0] = 1.0
    state: tuple[float, ...] = tuple(y)

    def _deriv(_t: float, vec: tuple[float, ...]) -> tuple[float, ...]:
        out = [0.0] * (2 * n)
        for j in range(n):
            l_idx = (j - 1) % n
            r_idx = (j + 1) % n
            sum_re = vec[2 * l_idx] + vec[2 * r_idx]
            sum_im = vec[2 * l_idx + 1] + vec[2 * r_idx + 1]
            # dψ/dt = i * J * (ψ_{j-1} + ψ_{j+1}) => Re' = -J * sum_im, Im' = J * sum_re
            out[2 * j] = -hopping * sum_im
            out[2 * j + 1] = hopping * sum_re
        return tuple(out)

    sample_idx = sample_indices(n_steps, n_samples)
    observations: list[dict[str, Any]] = []
    max_norm_error = 0.0
    max_bloch_error = 0.0

    def _record(step_num: int, t_cur: float, vec: tuple[float, ...]) -> None:
        nonlocal max_norm_error, max_bloch_error
        exact = _bloch_state(n, j0, hopping, t_cur)
        rk4_probs = [vec[2 * j] ** 2 + vec[2 * j + 1] ** 2 for j in range(n)]
        norm_err = abs(sum(rk4_probs) - 1.0)
        bloch_err = max(abs(complex(vec[2 * j], vec[2 * j + 1]) - exact[j]) for j in range(n))
        max_norm_error = max(max_norm_error, norm_err)
        max_bloch_error = max(max_bloch_error, bloch_err)
        if step_num in sample_idx:
            observations.append(
                {
                    "time_s": t_cur,
                    "probabilities": rk4_probs,
                    "norm_error": norm_err,
                    "bloch_error": bloch_err,
                }
            )

    _record(0, 0.0, state)
    for step in range(1, n_steps + 1):
        state = rk4_step(_deriv, (step - 1) * dt, state, dt)
        _record(step, step * dt, state)

    final_probs = [state[2 * j] ** 2 + state[2 * j + 1] ** 2 for j in range(n)]
    bloch_energies = [-2.0 * hopping * math.cos(math.tau * k / n) for k in range(n)]
    return {
        "model": "cyclic_ring_quantum_walk",
        "sites": n,
        "angle_step_deg": 360.0 / n,
        "duration_s": t_end,
        "steps": n_steps,
        "hopping_rate": hopping,
        "bloch_energies": bloch_energies,
        "final_probabilities": final_probs,
        "max_norm_error": max_norm_error,
        "max_bloch_error": max_bloch_error,
        "observations": numbered_observations(observations),
    }


def _validate_perm(perm: Sequence[int], dim: int) -> tuple[int, ...]:
    if isinstance(perm, (str, bytes)) or not isinstance(perm, Sequence) or len(perm) != dim:
        raise ValueError(f"perm must be a permutation sequence of length {dim}")
    seen = [False] * dim
    out: list[int] = []
    for idx, val in enumerate(perm):
        if type(val) is not int or val < 0 or val >= dim or seen[val]:
            raise ValueError(f"perm[{idx}] invalid for bijection on 0..{dim - 1}: {tuple(perm)!r}")
        seen[val] = True
        out.append(val)
    return tuple(out)


def _same_rotated_coordinate(source: complex, target: complex, phase: complex) -> bool:
    # Normalize before multiplication to avoid underflow even for subnormal
    # coordinates. A large stationary coordinate cannot mask a tiny moving one.
    scale = max(abs(source.real), abs(source.imag), abs(target.real), abs(target.imag))
    if scale == 0.0:
        return True
    return abs(phase * (source / scale) - target / scale) <= 1e-9


def simulate_complex_monomial_orbit(
    m: int = 6,
    dimension: int = 2,
    steps: int = 24,
    *,
    perm: Sequence[int] = (1, 0),
    phases: Sequence[int] = (1, 2),
    z0: Sequence[tuple[float, float]] = ((1.0, 0.0), (0.0, 0.5)),
    sample_count: int = 0,
) -> dict[str, Any]:
    """Iterate a unitary monomial action, tracking norm and vector first return.

    The return test is relative to each coordinate (tolerance 1e-9), not
    the operator order or an absolute distance in C^d.
    """
    order_m = _check_int_range(m, "m", low=1, high=128)
    dim = _check_int_range(dimension, "dimension", low=1, high=16)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    p = _validate_perm(perm, dim)
    if isinstance(phases, (str, bytes)) or not isinstance(phases, Sequence) or len(phases) != dim:
        raise ValueError(f"phases must be a sequence of {dim} integers")
    ph = tuple(
        _check_int_range(val, f"phases[{i}]", low=-10_000, high=10_000) % order_m
        for i, val in enumerate(phases)
    )
    if isinstance(z0, (str, bytes)) or not isinstance(z0, Sequence) or len(z0) != dim:
        raise ValueError(f"z0 must be a sequence of {dim} (re, im) pairs")
    init_vec: list[complex] = []
    for i, pair in enumerate(z0):
        if isinstance(pair, (str, bytes)) or not isinstance(pair, Sequence) or len(pair) != 2:
            raise ValueError(f"z0[{i}] must be a (re, im) pair")
        re = validate_finite(pair[0], f"z0[{i}][0]")
        im = validate_finite(pair[1], f"z0[{i}][1]")
        init_vec.append(complex(re, im))

    p_inv = [0] * dim
    for i, target in enumerate(p):
        p_inv[target] = i
    phase_factors = [cmath.rect(1.0, math.tau * k / order_m) for k in range(order_m)]
    sources = list(range(dim))
    phase_indices = [0] * dim

    try:
        norm0_sq = sum(abs(v) ** 2 for v in init_vec)
    except OverflowError as exc:
        raise ValueError("z0 norm squared must be finite") from exc
    if not math.isfinite(norm0_sq):
        raise ValueError("z0 norm squared must be finite")
    cur = list(init_vec)
    max_norm_error = 0.0
    return_step: int | None = None

    sample_idx = sample_indices(n_steps, n_samples) if n_samples > 0 else set(range(n_steps + 1))
    records: list[dict[str, Any]] = []
    if 0 in sample_idx:
        records.append(
            {
                "step": 0,
                "z": [[v.real, v.imag] for v in cur],
                "norm_sq": norm0_sq,
                "norm_error": 0.0,
            }
        )

    for step in range(1, n_steps + 1):
        # Accumulate exact phase indices before projecting to floating coordinates.
        sources = [sources[p_inv[i]] for i in range(dim)]
        phase_indices = [(ph[i] + phase_indices[p_inv[i]]) % order_m for i in range(dim)]
        cur = [phase_factors[k] * init_vec[j] for j, k in zip(sources, phase_indices, strict=True)]
        norm_sq = sum(abs(v) ** 2 for v in cur)
        norm_err = abs(norm_sq - norm0_sq)
        max_norm_error = max(max_norm_error, norm_err)
        if return_step is None and all(
            _same_rotated_coordinate(init_vec[j], target, phase_factors[k])
            for j, k, target in zip(sources, phase_indices, init_vec, strict=True)
        ):
            return_step = step
        if step in sample_idx:
            records.append(
                {
                    "step": step,
                    "z": [[v.real, v.imag] for v in cur],
                    "norm_sq": norm_sq,
                    "norm_error": norm_err,
                }
            )

    return {
        "model": "complex_monomial_orbit",
        "m": order_m,
        "dimension": dim,
        "steps": n_steps,
        "perm": list(p),
        "phases": list(ph),
        "initial_norm_sq": norm0_sq,
        "max_norm_error": max_norm_error,
        "return_step": return_step,
        "observations": numbered_observations(records),
    }
