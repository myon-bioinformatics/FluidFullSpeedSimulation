"""Discrete 2D periodic tight-binding quantum walk on square (Z[i]/C4) and triangular (Z[ω]/C6) lattices (stdlib only).

Simulation layer paired with:
- Aoi ``grouplib.cyclotomic`` and ``grouplib.representations`` (Gaussian 90° / Eisenstein 60° rotations)
- SciSeqInfSuites ``ssislib.point_group_vibrations_reference`` (closed-form 2D Bravais dispersion)
- DRAgoWing ``dragolib.group_figures`` (1st Brillouin-zone curves and SVG presentation)
"""

from __future__ import annotations

import math

__all__ = ("simulate_2d_lattice_walk",)

_SQUARE_OFFSETS = ((1, 0), (-1, 0), (0, 1), (0, -1))
_TRIANGULAR_OFFSETS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1))


def _clean_float(val: float) -> float:
    return 0.0 if val == 0.0 else val


def _check_int(value: object, name: str, *, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}], got {value!r}")
    return value


def _check_positive_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive finite real number, got {value!r}")
    out = float(value)
    if not math.isfinite(out) or out <= 0.0:
        raise ValueError(f"{name} must be positive and finite, got {value!r}")
    return out


def _torus_dist_sq(a: int, b: int, size: int, lattice: str) -> float:
    if lattice == "square":
        da = min(a, size - a)
        db = min(b, size - b)
        return float(da * da + db * db)
    best = math.inf
    for da in (a, a - size):
        for db in (b, b - size):
            norm = float(da * da - da * db + db * db)
            if norm < best:
                best = norm
    return best


def _bloch_band_bounds(lattice: str, size: int, hopping_rate: float) -> tuple[float, float, float]:
    energies: list[float] = []
    for m1 in range(size):
        k1 = math.tau * m1 / size
        for m2 in range(size):
            k2 = math.tau * m2 / size
            if lattice == "square":
                e = -2.0 * hopping_rate * (math.cos(k1) + math.cos(k2))
            else:
                e = -2.0 * hopping_rate * (math.cos(k1) + math.cos(k2) + math.cos(k1 + k2))
            energies.append(e)
    lo = _clean_float(min(energies))
    hi = _clean_float(max(energies))
    return lo, hi, _clean_float(hi - lo)


def simulate_2d_lattice_walk(
    lattice: str = "square",
    size: int = 6,
    duration_s: float = 1.5,
    steps: int = 240,
    hopping_rate: float = 1.0,
    sample_count: int = 9,
) -> dict[str, object]:
    """Evolve a localized origin wavepacket under ``i dψ/dt = -J Σ_nb ψ`` with fixed-step RK4."""
    if not isinstance(lattice, str) or lattice not in ("square", "triangular"):
        raise ValueError(f"lattice must be 'square' or 'triangular', got {lattice!r}")
    L = _check_int(size, "size", low=3, high=16)
    dur = _check_positive_real(duration_s, "duration_s")
    n_steps = _check_int(steps, "steps", low=1, high=100_000)
    rate = _check_positive_real(hopping_rate, "hopping_rate")
    samples = _check_int(sample_count, "sample_count", low=2, high=n_steps + 1)

    offsets = _SQUARE_OFFSETS if lattice == "square" else _TRIANGULAR_OFFSETS
    rot_order = 4 if lattice == "square" else 6
    n_sites = L * L

    def idx(a: int, b: int) -> int:
        return (a % L) * L + (b % L)

    neighbors = [tuple(idx(a + da, b + db) for da, db in offsets) for a in range(L) for b in range(L)]
    rot_map = [
        idx(-b, a) if lattice == "square" else idx(a - b, a)
        for a in range(L)
        for b in range(L)
    ]
    dist_sq = [_torus_dist_sq(a, b, L, lattice) for a in range(L) for b in range(L)]

    def rhs(state: list[complex]) -> list[complex]:
        return [1j * rate * sum(state[nb] for nb in neighbors[i]) for i in range(n_sites)]

    def observables(state: list[complex]) -> tuple[float, float, float, float, float]:
        probs = [z.real * z.real + z.imag * z.imag for z in state]
        norm_err = abs(sum(probs) - 1.0)
        energy = _clean_float(
            -rate * sum((state[i].conjugate() * sum(state[nb] for nb in neighbors[i])).real for i in range(n_sites))
        )
        ret_prob = _clean_float(probs[0])
        sym_err = max(abs(probs[rot_map[i]] - probs[i]) for i in range(n_sites))
        msd = _clean_float(sum(probs[i] * dist_sq[i] for i in range(n_sites)))
        return norm_err, energy, ret_prob, sym_err, msd

    dt = dur / n_steps
    psi = [1.0 + 0.0j if i == 0 else 0.0j for i in range(n_sites)]
    sample_set = {round(i * n_steps / (samples - 1)) for i in range(samples)}

    norm_err0, initial_energy, ret0, sym_err0, msd0 = observables(psi)
    observations: list[dict[str, object]] = [
        {
            "step": 0,
            "time_s": 0.0,
            "return_probability": ret0,
            "msd": msd0,
            "energy": initial_energy,
            "norm_error": norm_err0,
            "symmetry_error": sym_err0,
        }
    ]
    max_norm_error = norm_err0
    max_energy_error = 0.0
    max_symmetry_error = sym_err0

    for step in range(1, n_steps + 1):
        k1 = rhs(psi)
        y2 = [psi[i] + 0.5 * dt * k1[i] for i in range(n_sites)]
        k2 = rhs(y2)
        y3 = [psi[i] + 0.5 * dt * k2[i] for i in range(n_sites)]
        k3 = rhs(y3)
        y4 = [psi[i] + dt * k3[i] for i in range(n_sites)]
        k4 = rhs(y4)
        psi = [
            psi[i] + (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i])
            for i in range(n_sites)
        ]

        n_err, energy, ret_prob, sym_err, msd = observables(psi)
        e_err = abs(energy - initial_energy)
        max_norm_error = max(max_norm_error, n_err)
        max_energy_error = max(max_energy_error, e_err)
        max_symmetry_error = max(max_symmetry_error, sym_err)

        if step in sample_set:
            observations.append(
                {
                    "step": step,
                    "time_s": _clean_float(step * dt),
                    "return_probability": ret_prob,
                    "msd": msd,
                    "energy": energy,
                    "norm_error": n_err,
                    "symmetry_error": sym_err,
                }
            )

    min_e, max_e, bandwidth = _bloch_band_bounds(lattice, L, rate)
    return {
        "model": "lattice_2d_walk",
        "lattice": lattice,
        "size": L,
        "coordination": len(offsets),
        "rotational_order": rot_order,
        "initial_energy": initial_energy,
        "max_norm_error": max_norm_error,
        "max_energy_error": max_energy_error,
        "max_symmetry_error": max_symmetry_error,
        "min_bloch_energy": min_e,
        "max_bloch_energy": max_e,
        "bandwidth": bandwidth,
        "final_return_probability": observations[-1]["return_probability"],
        "observations": observations,
    }
