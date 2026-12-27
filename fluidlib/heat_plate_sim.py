"""FTCS simulation for heat spreading in a square plate whose edge is held at 0 degC.

The centre starts hot (``initial="spot"``) or in the plate's slowest mode
(``initial="mode"``), whose decay exp(-2 pi^2 D t / L^2) is known exactly and is
what the acceptance test compares against.
"""

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_positive_int

STABLE = 0.2  # D dt / dx^2 used here; the explicit scheme needs <= 1/4


def simulate_heat_plate(
    duration_s: float = 120.0,
    *,
    cells: int = 32,
    side_cm: float = 32.0,
    diffusivity_cm2_per_s: float = 1.1,
    hot_c: float = 100.0,
    initial: str = "spot",
    sample_count: int = 61,
) -> dict[str, Any]:
    """Advance dT/dt = D (T_xx + T_yy) on ``cells`` x ``cells`` squares; keep every sampled plate."""
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n = validate_positive_int(cells, "cells")
    side = validate_finite(side_cm, "side_cm", positive=True)
    diffusivity = validate_finite(diffusivity_cm2_per_s, "diffusivity_cm2_per_s", positive=True)
    hot = validate_finite(hot_c, "hot_c", positive=True)
    n_samples = validate_positive_int(sample_count, "sample_count")
    if not 8 <= n <= 64:
        raise ValueError("cells must be 8..64")
    # Cell centres; one ring of cells outside the plate stays at 0 degC.
    dx = side / (n + 1)
    steps = max(n_samples - 1, math.ceil(diffusivity * t_end / (STABLE * dx * dx)))
    if steps * n * n > 20_000_000:
        raise ValueError("too many cell updates; use fewer cells or a shorter duration")
    ratio = diffusivity * t_end / steps / (dx * dx)
    if initial == "mode":
        wave = [math.sin(math.pi * (i + 1) / (n + 1)) for i in range(n)]
        plate = [[hot * a * b for b in wave] for a in wave]
    elif initial == "spot":
        half = max(1, round(n / 16))
        middle = range(n // 2 - half, n // 2 + half)
        plate = [[hot if i in middle and j in middle else 0.0 for j in range(n)] for i in range(n)]
    else:
        raise ValueError("initial must be spot or mode")

    wanted = sample_indices(steps, n_samples)
    cold = [0.0] * n
    keep = 1.0 - 4.0 * ratio
    samples: list[dict[str, float]] = []
    frames: list[list[list[float]]] = []
    start = sum(map(sum, plate))
    for step in range(steps + 1):
        if step:
            above = [cold, *plate[:-1]]
            below = [*plate[1:], cold]
            plate = [
                [keep * here + ratio * (up + down + left + right)
                 for here, up, down, left, right in zip(row, over, under, [0.0, *row], [*row[1:], 0.0])]
                for row, over, under in zip(plate, above, below)
            ]
        if step in wanted:
            samples.append({
                "time_s": t_end * step / steps,
                "peak_c": max(map(max, plate)),
                "mean_c": sum(map(sum, plate)) / (n * n),
                "kept_percent": 100.0 * sum(map(sum, plate)) / start,
            })
            frames.append([[round(value, 3) for value in row] for row in plate])
    return {
        "steps": steps,
        "ratio": ratio,
        "cell_cm": dx,
        "peak_c": samples[-1]["peak_c"],
        "kept_percent": samples[-1]["kept_percent"],
        "samples": numbered_observations(samples),
        "frames": frames,
    }
