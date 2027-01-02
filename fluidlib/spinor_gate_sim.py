"""Discrete SU(2) cyclic spinor gate-orbit simulation on C^2 (stdlib only).

Reuses ``fluidlib.observation_axis.numbered_observations`` and ``fluidlib.simulation_inputs``:
Iterates a ``360°/n`` SU(2) rotation gate over ``cycles * n`` steps and records
norm conservation, Bloch-vector return period (``n`` for non-eigenstates, 360°),
spinor sign-flip step (``ψ_k ≈ -ψ_0`` at ``n``), and full spinor revival (``2n``, 720°).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int

__all__ = ("simulate_spinor_cyclic_orbit",)


def _check_int_range(value: object, name: str, *, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}], got {value!r}")
    return value


def _bloch(a: complex, b: complex) -> tuple[float, float, float]:
    ab = a.conjugate() * b
    return (
        2.0 * ab.real,
        2.0 * ab.imag,
        (a.real * a.real + a.imag * a.imag) - (b.real * b.real + b.imag * b.imag),
    )


def simulate_spinor_cyclic_orbit(
    n: int = 6,
    cycles: int = 2,
    *,
    axis: Sequence[float] = (0.0, 0.0, 1.0),
    initial_spinor: Sequence[tuple[float, float]] = ((1.0, 0.0), (1.0, 0.0)),
    sample_count: int = 0,
) -> dict[str, Any]:
    """Iterate ``U(axis, 2π/n) ∈ SU(2)`` on C^2 across ``cycles * n`` discrete steps."""
    order = _check_int_range(n, "n", low=2, high=64)
    n_cycles = _check_int_range(cycles, "cycles", low=1, high=8)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if isinstance(axis, (str, bytes)) or not isinstance(axis, Sequence) or len(axis) != 3:
        raise ValueError("axis must be a 3-sequence of finite real numbers")
    ax = validate_finite(axis[0], "axis[0]")
    ay = validate_finite(axis[1], "axis[1]")
    az = validate_finite(axis[2], "axis[2]")
    anorm = math.sqrt(ax * ax + ay * ay + az * az)
    if anorm <= 1e-15:
        raise ValueError("axis must be non-zero")
    nx, ny, nz = ax / anorm, ay / anorm, az / anorm

    if isinstance(initial_spinor, (str, bytes)) or not isinstance(initial_spinor, Sequence) or len(initial_spinor) != 2:
        raise ValueError("initial_spinor must be a sequence of two (re, im) pairs")
    comps: list[complex] = []
    for i, pair in enumerate(initial_spinor):
        if isinstance(pair, (str, bytes)) or not isinstance(pair, Sequence) or len(pair) != 2:
            raise ValueError(f"initial_spinor[{i}] must be a (re, im) pair")
        comps.append(complex(validate_finite(pair[0], f"initial_spinor[{i}][0]"), validate_finite(pair[1], f"initial_spinor[{i}][1]")))
    snorm = math.sqrt(sum(abs(c) ** 2 for c in comps))
    if snorm <= 1e-15:
        raise ValueError("initial_spinor must be non-zero")
    a0, b0 = comps[0] / snorm, comps[1] / snorm
    bloch0 = _bloch(a0, b0)

    half_angle = math.pi / order
    c = math.cos(half_angle)
    s = math.sin(half_angle)
    u00 = complex(c, -s * nz)
    u01 = complex(-s * ny, -s * nx)
    u10 = complex(s * ny, -s * nx)
    u11 = complex(c, s * nz)

    total_steps = n_cycles * order
    sample_idx = sample_indices(total_steps, n_samples) if n_samples > 0 else set(range(total_steps + 1))

    a, b = a0, b0
    max_norm_error = 0.0
    bloch_return_step: int | None = None
    spinor_flip_step: int | None = None
    spinor_return_step: int | None = None
    observations: list[dict[str, Any]] = []

    def _row(step_num: int, sa: complex, sb: complex, norm_err: float) -> dict[str, Any]:
        bl = _bloch(sa, sb)
        ov = a0.conjugate() * sa + b0.conjugate() * sb
        return {
            "step": step_num,
            "angle_deg": 360.0 * step_num / order,
            "spinor": [[sa.real, sa.imag], [sb.real, sb.imag]],
            "bloch": [bl[0], bl[1], bl[2]],
            "overlap_real": ov.real,
            "overlap_imag": ov.imag,
            "norm_error": norm_err,
        }

    if 0 in sample_idx:
        observations.append(_row(0, a, b, 0.0))

    for step in range(1, total_steps + 1):
        a, b = u00 * a + u01 * b, u10 * a + u11 * b
        norm_err = abs((a.real * a.real + a.imag * a.imag + b.real * b.real + b.imag * b.imag) - 1.0)
        max_norm_error = max(max_norm_error, norm_err)
        bl = _bloch(a, b)
        if bloch_return_step is None and max(abs(bl[i] - bloch0[i]) for i in range(3)) <= 1e-9:
            bloch_return_step = step
        if spinor_flip_step is None and max(abs(a + a0), abs(b + b0)) <= 1e-9:
            spinor_flip_step = step
        if spinor_return_step is None and max(abs(a - a0), abs(b - b0)) <= 1e-9:
            spinor_return_step = step
        if step in sample_idx:
            observations.append(_row(step, a, b, norm_err))

    return {
        "model": "su2_spinor_cyclic_orbit",
        "n": order,
        "cycles": n_cycles,
        "angle_step_deg": 360.0 / order,
        "total_steps": total_steps,
        "axis": [nx, ny, nz],
        "max_norm_error": max_norm_error,
        "bloch_return_step": bloch_return_step,
        "spinor_flip_step": spinor_flip_step,
        "spinor_return_step": spinor_return_step,
        "observations": numbered_observations(observations),
    }
