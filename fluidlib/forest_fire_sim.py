"""Seeded forest-fire cellular automaton: 0 bare, 1 tree, 2 burning.

A burning cell is bare next; a tree burns when one of its four neighbours burns
or lightning strikes; a bare cell grows a tree with probability ``grow``. The
first tree in the middle is lit. The edge is open.
"""

import random
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_nonnegative_int, validate_positive_int


def _chance(value: float, name: str) -> float:
    chance = validate_finite(value, name, nonnegative=True)
    if chance > 1.0:
        raise ValueError(f"{name} must be in 0..1")
    return chance


def simulate_forest_fire(
    steps: int = 80,
    *,
    cells: int = 64,
    density: float = 0.6,
    grow: float = 0.01,
    lightning: float = 0.0001,
    seed: int = 7,
) -> dict[str, Any]:
    """Advance the forest; one sample of counts and one frame of cells per step."""
    n_steps = validate_positive_int(steps, "steps")
    n = validate_positive_int(cells, "cells")
    if not 8 <= n <= 128 or n_steps * n * n > 2_000_000:
        raise ValueError("cells must be 8..128, with at most 2,000,000 cell updates")
    planted = _chance(density, "density")
    grown = _chance(grow, "grow")
    struck = _chance(lightning, "lightning")
    draw = random.Random(validate_nonnegative_int(seed, "seed")).random
    forest = [[1 if draw() < planted else 0 for _ in range(n)] for _ in range(n)]
    forest[n // 2][n // 2] = 2
    open_edge = [0] * n
    samples: list[dict[str, float]] = []
    frames: list[list[list[int]]] = []
    burnt = 0
    for step in range(n_steps + 1):
        if step:
            following = []
            for row, over, under in zip(forest, [open_edge, *forest[:-1]], [*forest[1:], open_edge]):
                following.append([
                    0 if here == 2
                    else (2 if 2 in (up, down, left, right) or draw() < struck else 1) if here
                    else (1 if draw() < grown else 0)
                    for here, up, down, left, right in zip(row, over, under, [0, *row], [*row[1:], 0])
                ])
            forest = following
        trees = sum(row.count(1) for row in forest)
        fires = sum(row.count(2) for row in forest)
        burnt += fires
        samples.append({
            "step": step,
            "trees_percent": 100.0 * trees / (n * n),
            "fires_percent": 100.0 * fires / (n * n),
            "bare_percent": 100.0 * (n * n - trees - fires) / (n * n),
        })
        frames.append(forest)
    return {
        "burnt_cells": burnt,
        "samples": numbered_observations(samples),
        "frames": frames,
    }
