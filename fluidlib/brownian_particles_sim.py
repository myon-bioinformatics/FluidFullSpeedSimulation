"""Seeded 2D Brownian particles, and the diffusion coefficient estimated back from them.

Each step adds independent Gaussians of variance 2 D dt per axis, so the mean
square displacement follows 4 D t. ``estimated_d`` is the least-squares slope
through the origin divided by 4, which is how D is read from observed tracks.
"""

import math
import random
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_brownian_particles(
    duration_s: float = 3.0,
    steps: int = 60,
    *,
    particles: int = 300,
    d_um2_per_s: float = 1.0,
    seed: int = 11,
) -> dict[str, Any]:
    """Walk every particle from the origin; one sample and one frame of positions per step."""
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    count = validate_positive_int(particles, "particles")
    diffusivity = validate_finite(d_um2_per_s, "d_um2_per_s", positive=True)
    rng = random.Random(validate_nonnegative_int(seed, "seed"))
    if n_steps * count > 1_000_000:
        raise ValueError("too many moves; use fewer particles or steps")
    dt = t_end / n_steps
    spread = math.sqrt(2.0 * diffusivity * dt)
    x, y = [0.0] * count, [0.0] * count
    samples: list[dict[str, float]] = []
    frames: list[dict[str, list[float]]] = []
    for step in range(n_steps + 1):
        if step:
            x = [value + rng.gauss(0.0, spread) for value in x]
            y = [value + rng.gauss(0.0, spread) for value in y]
        t = step * dt
        samples.append({
            "time_s": t,
            "msd_um2": sum(a * a + b * b for a, b in zip(x, y)) / count,
            "theory_um2": 4.0 * diffusivity * t,
        })
        frames.append({"x": [round(v, 4) for v in x], "y": [round(v, 4) for v in y]})
    slope = (sum(row["time_s"] * row["msd_um2"] for row in samples)
             / sum(row["time_s"] ** 2 for row in samples))
    return {
        "estimated_d": slope / 4.0,
        "reach_um": max(max(map(abs, x)), max(map(abs, y))),
        "samples": numbered_observations(samples),
        "frames": frames,
    }
