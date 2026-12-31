"""Discrete electron-by-electron Pauli/Hund/Madelung shell filling simulation (stdlib only).

Explicitly occupies quantum-number microstates ``(n, l, m_l, m_s)`` across ``Z = 1..max_atomic_number``
to verify Pauli exclusion (``pauli_violations == 0``), block totals (``s=2, p=6, d=10, f=14`` per
subshell), Hund's first-rule unpaired spins, and noble-gas closures.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_nonnegative_int, validate_positive_int

_SUBSHELL_LETTERS = ("s", "p", "d", "f", "g", "h", "i")
_NOBLE_CLOSURES = frozenset((2, 10, 18, 36, 54, 86, 118))


def _check_max_z(value: object) -> int:
    if type(value) is not int or not 1 <= value <= 118:
        raise ValueError(f"max_atomic_number must be an integer in [1, 118], got {value!r}")
    return value


def _madelung_slots() -> list[tuple[int, int, int, float, str]]:
    """Ordered ``(n, l, m_l, m_s, block)`` slots following Madelung (n+l, n) and Hund's rule."""
    subshells: list[tuple[int, int]] = []
    for n_plus_l in range(1, 9):
        for n in range(1, n_plus_l + 1):
            l = n_plus_l - n
            if 0 <= l < n:
                subshells.append((n, l))

    slots: list[tuple[int, int, int, float, str]] = []
    for n, l in subshells:
        block = _SUBSHELL_LETTERS[l] if l < len(_SUBSHELL_LETTERS) else f"l{l}"
        for m_s in (0.5, -0.5):
            for m_l in range(-l, l + 1):
                slots.append((n, l, m_l, m_s, block))
    return slots


def simulate_periodic_filling(
    max_atomic_number: int = 36,
    *,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Step Z=1..max_atomic_number occupying explicit (n, l, m_l, m_s) microstates."""
    limit = _check_max_z(max_atomic_number)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    slots = _madelung_slots()

    occupied: set[tuple[int, int, int, float]] = set()
    pauli_violations = 0
    subshell_counts: dict[tuple[int, int], int] = {}
    block_counts: dict[str, int] = {"s": 0, "p": 0, "d": 0, "f": 0}
    closures_seen: list[int] = []
    transitions: list[dict[str, Any]] = []
    prev_block: str | None = None

    sample_idx = sample_indices(limit, n_samples) if n_samples > 0 else set(range(limit + 1))
    records: list[dict[str, Any]] = []

    for z in range(1, limit + 1):
        n, l, m_l, m_s, block = slots[z - 1]
        state = (n, l, m_l, m_s)
        if state in occupied:
            pauli_violations += 1
        occupied.add(state)

        key = (n, l)
        cnt = subshell_counts.get(key, 0) + 1
        subshell_counts[key] = cnt
        block_counts[block] = block_counts.get(block, 0) + 1

        orbitals = 2 * l + 1
        unpaired = cnt if cnt <= orbitals else (2 * orbitals - cnt)
        period = max(sn for sn, _ in subshell_counts)
        is_closure = z in _NOBLE_CLOSURES
        if is_closure:
            closures_seen.append(z)
        if block != prev_block:
            transitions.append({"atomic_number": z, "from_block": prev_block, "to_block": block, "subshell": f"{n}{block}"})
            prev_block = block

        if z in sample_idx or z == limit:
            records.append(
                {
                    "atomic_number": z,
                    "period": period,
                    "block": block,
                    "last_subshell": f"{n}{block}",
                    "m_l": m_l,
                    "m_s": m_s,
                    "unpaired_electrons": unpaired,
                    "spin_multiplicity": unpaired + 1,
                    "is_noble_gas_closure": is_closure,
                }
            )

    return {
        "model": "madelung_aufbau_pauli_fill",
        "max_atomic_number": limit,
        "electron_count": len(occupied),
        "pauli_violations": pauli_violations,
        "block_totals": block_counts,
        "noble_gas_closures": closures_seen,
        "block_transitions": transitions,
        "observations": numbered_observations(records),
    }
