"""Discrete square-wave partial sums and heat-mode decay (no animation).

Samples the odd-harmonic square-wave sum and compares the existing 1D heat
simulator with the vendored sine-series closed form. The anniversary clip is
not replayed.
"""

from __future__ import annotations

import math
from typing import Any

from .heat_diffusion_1d_sim import simulate_heat_diffusion_1d
from .ssis_fresnel_afir_bind import load_heat_diffusion_reference


def square_partial(theta: float, terms: int) -> float:
    total = 0.0
    for k in range(terms):
        odd = 2 * k + 1
        total += math.sin(odd * theta) / odd
    return 4.0 * total / math.pi


def simulate_fourier_square() -> dict[str, Any]:
    heat = load_heat_diffusion_reference()
    partials = []
    for terms in (1, 2, 4, 8):
        partials.append({
            "terms": terms,
            "midpoint": square_partial(math.pi / 2.0, terms),
        })
    sim1 = simulate_heat_diffusion_1d(duration_s=20.0, steps=400, mode_n=1, t_amp_k=1.0)
    sim2 = simulate_heat_diffusion_1d(duration_s=20.0, steps=400, mode_n=2, t_amp_k=1.0)
    closed1 = heat.heat_diffusion_1d_series(20.0, 0.5, ((1, 1.0),))
    closed2 = heat.heat_diffusion_1d_series(20.0, 0.25, ((2, 1.0),))
    return {
        "partials": partials,
        "forty_term_midpoint": square_partial(math.pi / 2.0, 40),
        "mode1_peak": sim1["peak_temperature_k"],
        "mode2_peak": sim2["peak_temperature_k"],
        "mode1_closed": closed1,
        "mode2_closed": closed2,
        "mode1_error": abs(sim1["peak_temperature_k"] - closed1),
        "mode2_error": abs(sim2["peak_temperature_k"] - closed2),
        "mode2_smaller": sim2["peak_temperature_k"] < sim1["peak_temperature_k"],
        "animation_played": False,
    }
