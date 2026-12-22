"""Discrete hydrogen-orbital slices for the twenty-tile figure (no animation).

Samples the vendored real orbitals on the equatorial plane and counts radial
nodes of (4, 1, 0). Odd l-m states must stay blank on that plane. The cutting
plane is not animated.
"""

from __future__ import annotations

import math
from typing import Any

from .ssis_fresnel_afir_bind import load_hydrogen_orbital_reference


def _hydrogen():
    return load_hydrogen_orbital_reference()


def _radial_nodes(hydrogen, n: int, l: int) -> int:
    previous = hydrogen.radial_wavefunction(n, l, 1.0e-4)
    changes = 0
    for i in range(1, 8000):
        current = hydrogen.radial_wavefunction(n, l, i * 0.01)
        if current == 0.0:
            continue
        if previous * current < 0.0:
            changes += 1
        previous = current
    return changes


def simulate_hydrogen_orbitals() -> dict[str, Any]:
    hydrogen = _hydrogen()
    blank_max = 0.0
    kept_min = math.inf
    blank_count = 0
    kept_count = 0
    for n, l, m in hydrogen.FIGURE_STATES:
        peak = 0.0
        for i in range(1, 25):
            radius = 0.4 * i
            for j in range(8):
                phi = j * math.pi / 4.0
                peak = max(peak, abs(hydrogen.hydrogen_wavefunction(n, l, m, radius, math.pi / 2.0, phi)))
        if hydrogen.equatorial_blank(n, l, m):
            blank_count += 1
            blank_max = max(blank_max, peak)
        else:
            kept_count += 1
            kept_min = min(kept_min, peak)
    nodes_410 = _radial_nodes(hydrogen, 4, 1)
    nodes_433 = _radial_nodes(hydrogen, 4, 3)
    return {
        "figure_state_count": len(hydrogen.FIGURE_STATES),
        "blank_count": blank_count,
        "kept_count": kept_count,
        "equatorial_blank_max": blank_max,
        "equatorial_kept_min": kept_min,
        "radial_nodes_410": nodes_410,
        "radial_nodes_433": nodes_433,
        "equator_separates_states": blank_max < 1.0e-12 and kept_min > 1.0e-6,
        "animation_played": False,
    }
