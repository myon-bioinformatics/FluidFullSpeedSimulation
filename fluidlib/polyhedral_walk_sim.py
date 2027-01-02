"""Discrete Cayley lazy random walks on T/O/I/2T/2O and SU(2) polyhedral spinor orbits (stdlib only).

Simulation layer paired with:
- Aoi ``grouplib.polyhedral`` (exact 2T/2O/2I -> T/O/I group definitions and spin characters)
- SciSeqInfSuites ``ssislib.crystal_field_reference`` (crystal-field splitting and SO(3)->T/O/I reductions)
- DRAgoWing ``dragolib.group_figures`` (Platonic wireframes and level SVG curves)
"""

from __future__ import annotations

import math
from collections import deque

__all__ = (
    "simulate_polyhedral_cayley_walk",
    "simulate_polyhedral_spinor_orbit",
)

_PHI = (1.0 + math.sqrt(5.0)) * 0.5
_INV_PHI = 1.0 / _PHI
_SQRT2_INV = 1.0 / math.sqrt(2.0)

Quaternion = tuple[float, float, float, float]


def _clean_float(val: float) -> float:
    return 0.0 if val == 0.0 else val


def _check_int(val: object, name: str, *, low: int, high: int) -> int:
    if type(val) is not int or not low <= val <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}], got {val!r}")
    return val


def _qmul(a: Quaternion, b: Quaternion) -> Quaternion:
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return (
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    )


def _qinv(q: Quaternion) -> Quaternion:
    w, x, y, z = q
    return (w, -x, -y, -z)


def _canon_key(q: Quaternion, *, projective: bool, digits: int = 6) -> tuple[float, ...]:
    if projective:
        for val in q:
            if abs(val) > 1e-6:
                if val < 0.0:
                    q = (-q[0], -q[1], -q[2], -q[3])
                break
    return tuple(_clean_float(round(val, digits)) for val in q)


def _build_group(group: str) -> tuple[list[Quaternion], list[Quaternion], bool, int | None]:
    projective = group in ("T", "O", "I")
    if group in ("T", "2T"):
        base_gens = [(0.5, 0.5, 0.5, 0.5), (0.0, 1.0, 0.0, 0.0)]
        expected = 12 if projective else 24
    elif group in ("O", "2O"):
        base_gens = [(0.5, 0.5, 0.5, 0.5), (_SQRT2_INV, 0.0, 0.0, _SQRT2_INV)]
        expected = 24 if projective else 48
    elif group == "I":
        base_gens = [(0.5, 0.5, 0.5, 0.5), (0.5 * _PHI, 0.5 * _INV_PHI, 0.5, 0.0)]
        expected = 60
    else:
        raise ValueError(f"unsupported group {group!r}; choose from T, O, I, 2T, 2O")

    sym_map: dict[tuple[float, ...], Quaternion] = {}
    for g in base_gens:
        for s in (g, _qinv(g)):
            k = _canon_key(s, projective=projective)
            if k not in sym_map:
                sym_map[k] = s
    sym_gens = list(sym_map.values())

    ident: Quaternion = (1.0, 0.0, 0.0, 0.0)
    ident_key = _canon_key(ident, projective=projective)
    seen: dict[tuple[float, ...], Quaternion] = {ident_key: ident}
    queue: deque[Quaternion] = deque((ident,))
    while queue:
        cur = queue.popleft()
        for g in sym_gens:
            nxt = _qmul(cur, g)
            k = _canon_key(nxt, projective=projective)
            if k not in seen:
                seen[k] = nxt
                queue.append(nxt)
    if len(seen) != expected:
        raise ValueError(f"expected order {expected} for {group}, got {len(seen)}")

    keys = [ident_key] + sorted(k for k in seen if k != ident_key)
    elements = [seen[k] for k in keys]
    minus_idx: int | None = None
    if not projective:
        mk = _canon_key((-1.0, 0.0, 0.0, 0.0), projective=False)
        minus_idx = keys.index(mk)
    return elements, sym_gens, projective, minus_idx


def simulate_polyhedral_cayley_walk(
    group: str = "O",
    steps: int = 60,
    lazy_prob: float = 0.5,
    sample_count: int = 11,
) -> dict[str, object]:
    """Run a symmetric lazy Cayley random walk on ``T, O, I, 2T, 2O``."""
    if not isinstance(group, str) or group not in ("T", "O", "I", "2T", "2O"):
        raise ValueError(f"group must be one of T, O, I, 2T, 2O; got {group!r}")
    n_steps = _check_int(steps, "steps", low=1, high=2000)
    if isinstance(lazy_prob, bool) or not isinstance(lazy_prob, (int, float)):
        raise ValueError("lazy_prob must be a finite real in [0, 1)")
    lazy = float(lazy_prob)
    if not math.isfinite(lazy) or not (0.0 <= lazy < 1.0):
        raise ValueError(f"lazy_prob must be in [0, 1), got {lazy_prob!r}")
    samples = _check_int(sample_count, "sample_count", low=2, high=n_steps + 1)

    elements, sym_gens, projective, minus_idx = _build_group(group)
    order = len(elements)
    index_of = {_canon_key(g, projective=projective): idx for idx, g in enumerate(elements)}
    transitions = [
        [index_of[_canon_key(_qmul(g, _qinv(s)), projective=projective)] for s in sym_gens]
        for g in elements
    ]
    step_weight = (1.0 - lazy) / len(sym_gens)
    uniform = 1.0 / order

    probs = [1.0 if i == 0 else 0.0 for i in range(order)]
    sample_set = {round(i * n_steps / (samples - 1)) for i in range(samples)}

    def record(step_num: int, state: list[float]) -> dict[str, object]:
        sum_err = abs(sum(state) - 1.0)
        tv = 0.5 * sum(abs(p - uniform) for p in state)
        entropy = -sum(p * math.log(p) for p in state if p > 0.0)
        return {
            "step": step_num,
            "total_variation": _clean_float(tv),
            "entropy": _clean_float(entropy),
            "identity_prob": _clean_float(state[0]),
            "minus_identity_prob": _clean_float(state[minus_idx]) if minus_idx is not None else None,
            "prob_sum_error": _clean_float(sum_err),
        }

    observations = [record(0, probs)]
    max_sum_err = float(observations[0]["prob_sum_error"])  # type: ignore[arg-type]

    for step_num in range(1, n_steps + 1):
        nxt = [
            lazy * probs[i] + step_weight * sum(probs[prev] for prev in transitions[i])
            for i in range(order)
        ]
        probs = nxt
        if step_num in sample_set:
            obs = record(step_num, probs)
            max_sum_err = max(max_sum_err, float(obs["prob_sum_error"]))  # type: ignore[arg-type]
            observations.append(obs)
        else:
            max_sum_err = max(max_sum_err, abs(sum(probs) - 1.0))

    return {
        "model": "polyhedral_cayley_walk",
        "group": group,
        "group_order": order,
        "steps": n_steps,
        "lazy_prob": lazy,
        "max_prob_sum_error": max_sum_err,
        "initial_tv": observations[0]["total_variation"],
        "final_tv": observations[-1]["total_variation"],
        "final_entropy": observations[-1]["entropy"],
        "max_entropy": _clean_float(math.log(order)),
        "observations": observations,
    }


def _su2_gate(axis: tuple[float, float, float], theta_rad: float) -> tuple[complex, complex, complex, complex]:
    ax, ay, az = axis
    norm = math.sqrt(ax * ax + ay * ay + az * az)
    nx, ny, nz = ax / norm, ay / norm, az / norm
    c = math.cos(0.5 * theta_rad)
    s = math.sin(0.5 * theta_rad)
    return (
        complex(c, -s * nz),
        complex(-s * ny, -s * nx),
        complex(s * ny, -s * nx),
        complex(c, s * nz),
    )


def _bloch_vec(a: complex, b: complex) -> tuple[float, float, float]:
    ab = a.conjugate() * b
    return (
        _clean_float(2.0 * ab.real),
        _clean_float(2.0 * ab.imag),
        _clean_float((a.real * a.real + a.imag * a.imag) - (b.real * b.real + b.imag * b.imag)),
    )


def simulate_polyhedral_spinor_orbit(
    group: str = "2T",
    axis_order: int | None = None,
) -> dict[str, object]:
    """Iterate a canonical symmetry-axis ``SU(2)`` rotation of ``2T/2O/2I`` for ``2 * axis_order`` steps."""
    if not isinstance(group, str) or group not in ("2T", "2O", "2I"):
        raise ValueError(f"group must be one of 2T, 2O, 2I; got {group!r}")
    specs: dict[str, tuple[int, tuple[float, float, float], tuple[complex, complex]]] = {
        "2T": (3, (1.0, 1.0, 1.0), (1.0 + 0.0j, 0.0j)),
        "2O": (4, (0.0, 0.0, 1.0), (complex(_SQRT2_INV, 0.0), complex(_SQRT2_INV, 0.0))),
        "2I": (5, (_INV_PHI, 1.0, 0.0), (1.0 + 0.0j, 0.0j)),
    }
    default_order, axis, (a0, b0) = specs[group]
    order = default_order if axis_order is None else _check_int(axis_order, "axis_order", low=2, high=12)

    u00, u01, u10, u11 = _su2_gate(axis, math.tau / order)
    bloch0 = _bloch_vec(a0, b0)
    a, b = a0, b0
    total_steps = 2 * order

    observations: list[dict[str, object]] = []
    max_norm_error = 0.0
    bloch_return_step: int | None = None
    spinor_flip_step: int | None = None
    spinor_return_step: int | None = None

    for step_num in range(total_steps + 1):
        norm_err = abs((a.real * a.real + a.imag * a.imag + b.real * b.real + b.imag * b.imag) - 1.0)
        max_norm_error = max(max_norm_error, norm_err)
        bloch = _bloch_vec(a, b)
        overlap = a0.conjugate() * a + b0.conjugate() * b
        observations.append(
            {
                "step": step_num,
                "spinor": [[_clean_float(a.real), _clean_float(a.imag)], [_clean_float(b.real), _clean_float(b.imag)]],
                "bloch": list(bloch),
                "overlap_re": _clean_float(overlap.real),
                "overlap_im": _clean_float(overlap.imag),
                "norm_error": _clean_float(norm_err),
            }
        )
        if step_num > 0:
            bloch_dist = max(abs(x - y) for x, y in zip(bloch, bloch0, strict=True))
            if bloch_return_step is None and bloch_dist < 1e-9:
                bloch_return_step = step_num
            if spinor_flip_step is None and abs(overlap + 1.0) < 1e-9:
                spinor_flip_step = step_num
            if spinor_return_step is None and abs(overlap - 1.0) < 1e-9:
                spinor_return_step = step_num
        if step_num < total_steps:
            a, b = u00 * a + u01 * b, u10 * a + u11 * b

    return {
        "model": "polyhedral_spinor_orbit",
        "group": group,
        "axis_order": order,
        "bloch_return_step": bloch_return_step,
        "spinor_flip_step": spinor_flip_step,
        "spinor_return_step": spinor_return_step,
        "max_norm_error": max_norm_error,
        "observations": observations,
    }
