"""Discrete acceptance for six explainer stills (no animation)."""

from __future__ import annotations

import math
from typing import Any


TWO_PI = 2.0 * math.pi


def _simpson(fn, lo: float, hi: float, steps: int) -> float:
    width = (hi - lo) / steps
    total = fn(lo) + fn(hi)
    for index in range(1, steps):
        weight = 4.0 if index % 2 else 2.0
        total += weight * fn(lo + index * width)
    return total * width / 3.0


def _rim_circulation(samples: int = 2000) -> float:
    total = 0.0
    step = TWO_PI / samples
    for index in range(samples):
        angle = (index + 0.5) * step
        x = math.cos(angle)
        y = math.sin(angle)
        total += (0.0 - y ** 3) * (-math.sin(angle)) + x * math.cos(angle)
    return total * step


def _triangle(t: float, terms: int) -> float:
    total = 0.0
    for k in range(terms):
        odd = 2 * k + 1
        total += math.cos(odd * TWO_PI * t) / (odd * odd)
    return 8.0 * total / (math.pi * math.pi)


def simulate_six_posts() -> dict[str, Any]:
    stokes = 7.0 * math.pi / 4.0
    gauss = 44.0 * math.pi / 15.0
    laplace = _simpson(lambda x: math.cos(x) / (1.0 + x * x), -80.0, 80.0, 12000)
    return {
        "rim_circulation": _rim_circulation(),
        "stokes_exact": stokes,
        "stokes_printed": round(stokes, 3),
        "stokes_clip": 5.491,
        "gauss_exact": gauss,
        "gauss_printed": round(gauss, 3),
        "gauss_clip": 9.215,
        "stokes_field_divergence": 0.0,
        "laplace": laplace,
        "laplace_exact": math.pi / math.e,
        "triangle_peak": _triangle(0.0, 200),
        "guide_vanes_caption": 12,
        "runner_blades_caption": 20,
        "aeolipile_nozzles": 2,
        "eisach_pots": 8,
        "root_chambers": 2,
        "guide_vanes_drawn": False,
        "supination_flexion": "contract",
        "pronation_flexion": "relax",
        "animation_played": False,
    }
