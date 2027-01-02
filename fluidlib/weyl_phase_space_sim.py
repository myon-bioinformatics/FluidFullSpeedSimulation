"""Discrete Weyl-Heisenberg holonomy loop and RK4 qudit Harper-walk simulation (stdlib only).

Simulation layer paired with:
- Aoi ``grouplib.heisenberg`` (exact Z_d^3 group law and commutation residuals)
- SciSeqInfSuites ``ssislib.weyl_phase_space_reference`` (closed-form Peierls phase and Harper moments)
"""

from __future__ import annotations

import cmath
import math
from collections.abc import Sequence

__all__ = (
    "simulate_weyl_holonomy_loop",
    "simulate_qudit_harper_walk",
)


def _clean_float(val: float) -> float:
    return 0.0 if val == 0.0 else val


def _check_int(value: object, name: str, *, low: int | None = None, high: int | None = None) -> int:
    if type(value) is not int:
        raise ValueError(f"{name} must be an integer, got {value!r}")
    if low is not None and value < low:
        raise ValueError(f"{name} must be >= {low}, got {value}")
    if high is not None and value > high:
        raise ValueError(f"{name} must be <= {high}, got {value}")
    return value


def _check_positive_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive finite real number, got {value!r}")
    out = float(value)
    if not math.isfinite(out) or out <= 0.0:
        raise ValueError(f"{name} must be positive and finite, got {value!r}")
    return out


def _wrap_angle_diff(a: float, b: float) -> float:
    diff = (a - b + math.pi) % math.tau - math.pi
    return abs(diff)


def _normalize_state(d: int, initial_state: Sequence[Sequence[float]] | None) -> list[complex]:
    if initial_state is None:
        amp = 1.0 / math.sqrt(d)
        return [complex(amp, 0.0) for _ in range(d)]
    if isinstance(initial_state, (str, bytes)) or not isinstance(initial_state, Sequence):
        raise ValueError("initial_state must be a sequence of (re, im) pairs")
    if len(initial_state) != d:
        raise ValueError(f"initial_state length {len(initial_state)} must equal d={d}")
    vec: list[complex] = []
    for idx, pair in enumerate(initial_state):
        if isinstance(pair, (str, bytes)) or not isinstance(pair, Sequence) or len(pair) != 2:
            raise ValueError(f"initial_state[{idx}] must be a (re, im) pair")
        re, im = pair[0], pair[1]
        if isinstance(re, bool) or isinstance(im, bool) or not isinstance(re, (int, float)) or not isinstance(im, (int, float)):
            raise ValueError(f"initial_state[{idx}] entries must be finite reals")
        re_f, im_f = float(re), float(im)
        if not (math.isfinite(re_f) and math.isfinite(im_f)):
            raise ValueError(f"initial_state[{idx}] entries must be finite")
        vec.append(complex(re_f, im_f))
    norm_sq = sum(z.real * z.real + z.imag * z.imag for z in vec)
    if not math.isfinite(norm_sq) or norm_sq <= 0.0:
        raise ValueError("initial_state must have positive finite norm")
    inv_norm = 1.0 / math.sqrt(norm_sq)
    return [z * inv_norm for z in vec]


def _apply_shift(psi: list[complex], shift: int) -> list[complex]:
    d = len(psi)
    out = [0.0j] * d
    for j, amp in enumerate(psi):
        out[(j + shift) % d] = amp
    return out


def _apply_clock(psi: list[complex], power: int) -> list[complex]:
    d = len(psi)
    return [amp * cmath.rect(1.0, math.tau * ((power * j) % d) / d) for j, amp in enumerate(psi)]


def _norm_error(psi: list[complex]) -> float:
    return abs(sum(z.real * z.real + z.imag * z.imag for z in psi) - 1.0)


def _format_psi(psi: list[complex]) -> list[list[float]]:
    return [[_clean_float(z.real), _clean_float(z.imag)] for z in psi]


def simulate_weyl_holonomy_loop(
    d: int,
    a: int = 1,
    b: int = 1,
    initial_state: Sequence[Sequence[float]] | None = None,
) -> dict[str, object]:
    """Simulate the discrete gate loop ``Z^{-b} X^{-a} Z^b X^a`` and measure its Aharonov-Bohm phase."""
    dim = _check_int(d, "d", low=2, high=64)
    shift_a = _check_int(a, "a")
    clock_b = _check_int(b, "b")

    psi0 = _normalize_state(dim, initial_state)
    psi1 = _apply_shift(psi0, shift_a)
    psi2 = _apply_clock(psi1, clock_b)
    psi3 = _apply_shift(psi2, -shift_a)
    psi4 = _apply_clock(psi3, -clock_b)

    stages = (
        (0, "init", psi0),
        (1, "X^a", psi1),
        (2, "Z^b", psi2),
        (3, "X^-a", psi3),
        (4, "Z^-b", psi4),
    )
    observations: list[dict[str, object]] = []
    max_norm_error = 0.0
    for step, gate, state in stages:
        err = _norm_error(state)
        max_norm_error = max(max_norm_error, err)
        observations.append(
            {
                "step": step,
                "gate": gate,
                "psi": _format_psi(state),
                "norm_error": err,
            }
        )

    overlap = sum(p0.conjugate() * p4 for p0, p4 in zip(psi0, psi4, strict=True))
    raw_phase = math.atan2(overlap.imag, overlap.real) % math.tau
    if abs(raw_phase - math.tau) < 1e-12:
        raw_phase = 0.0
    holonomy_phase_rad = _clean_float(raw_phase)
    expected_phase_rad = _clean_float(math.tau * ((shift_a * clock_b) % dim) / dim)
    phase_error = _wrap_angle_diff(holonomy_phase_rad, expected_phase_rad)

    return {
        "model": "weyl_holonomy_loop",
        "dimension": dim,
        "shift_a": shift_a,
        "clock_b": clock_b,
        "observations": observations,
        "overlap": [_clean_float(overlap.real), _clean_float(overlap.imag)],
        "holonomy_phase_rad": holonomy_phase_rad,
        "expected_phase_rad": expected_phase_rad,
        "phase_error": phase_error,
        "max_norm_error": max_norm_error,
    }


def _harper_rhs(psi: list[complex], coupling_rate: float) -> list[complex]:
    d = len(psi)
    out = [0.0j] * d
    for j in range(d):
        diag = 2.0 * math.cos(math.tau * j / d) * psi[j]
        h_psi = -coupling_rate * (psi[(j - 1) % d] + psi[(j + 1) % d] + diag)
        out[j] = -1j * h_psi
    return out


def _harper_observables(psi: list[complex], coupling_rate: float) -> tuple[list[float], float, float, float]:
    d = len(psi)
    probs = [_clean_float(z.real * z.real + z.imag * z.imag) for z in psi]
    mean_cos_z = _clean_float(sum(p * math.cos(math.tau * j / d) for j, p in enumerate(probs)))
    mean_cos_x = _clean_float(sum((psi[j].conjugate() * psi[(j + 1) % d]).real for j in range(d)))
    energy = _clean_float(-2.0 * coupling_rate * (mean_cos_x + mean_cos_z))
    return probs, mean_cos_z, mean_cos_x, energy


def simulate_qudit_harper_walk(
    d: int,
    duration_s: float = 2.0,
    steps: int = 400,
    coupling_rate: float = 1.0,
    initial_site: int = 0,
    sample_count: int = 9,
) -> dict[str, object]:
    """Evolve ``i dψ/dt = -J (X + X† + Z + Z†) ψ`` on ``C^d`` with fixed-step RK4."""
    dim = _check_int(d, "d", low=2, high=32)
    dur = _check_positive_real(duration_s, "duration_s")
    n_steps = _check_int(steps, "steps", low=1, high=200_000)
    rate = _check_positive_real(coupling_rate, "coupling_rate")
    site = _check_int(initial_site, "initial_site", low=0, high=dim - 1)
    samples = _check_int(sample_count, "sample_count", low=2, high=n_steps + 1)

    dt = dur / n_steps
    psi = [1.0 + 0.0j if j == site else 0.0j for j in range(dim)]
    sample_steps = sorted({round(i * n_steps / (samples - 1)) for i in range(samples)})
    sample_set = set(sample_steps)

    probs0, mz0, mx0, initial_energy = _harper_observables(psi, rate)
    observations: list[dict[str, object]] = [
        {
            "step": 0,
            "time_s": 0.0,
            "probabilities": probs0,
            "norm_error": _norm_error(psi),
            "mean_cos_z": mz0,
            "mean_cos_x": mx0,
            "energy": initial_energy,
        }
    ]
    max_norm_error = _norm_error(psi)
    max_energy_error = 0.0

    for step in range(1, n_steps + 1):
        k1 = _harper_rhs(psi, rate)
        y2 = [psi[j] + 0.5 * dt * k1[j] for j in range(dim)]
        k2 = _harper_rhs(y2, rate)
        y3 = [psi[j] + 0.5 * dt * k2[j] for j in range(dim)]
        k3 = _harper_rhs(y3, rate)
        y4 = [psi[j] + dt * k3[j] for j in range(dim)]
        k4 = _harper_rhs(y4, rate)
        psi = [
            psi[j] + (dt / 6.0) * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j])
            for j in range(dim)
        ]

        n_err = _norm_error(psi)
        probs, mz, mx, energy = _harper_observables(psi, rate)
        e_err = abs(energy - initial_energy)
        max_norm_error = max(max_norm_error, n_err)
        max_energy_error = max(max_energy_error, e_err)

        if step in sample_set:
            observations.append(
                {
                    "step": step,
                    "time_s": _clean_float(step * dt),
                    "probabilities": probs,
                    "norm_error": n_err,
                    "mean_cos_z": mz,
                    "mean_cos_x": mx,
                    "energy": energy,
                }
            )

    final_probs = observations[-1]["probabilities"]
    return {
        "model": "qudit_harper_walk",
        "dimension": dim,
        "duration_s": dur,
        "steps": n_steps,
        "coupling_rate": rate,
        "initial_site": site,
        "initial_energy": initial_energy,
        "max_norm_error": max_norm_error,
        "max_energy_error": max_energy_error,
        "final_probabilities": final_probs,
        "observations": observations,
    }
