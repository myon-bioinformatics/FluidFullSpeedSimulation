"""Leapfrog simulation for three stars started on Lagrange's triangle (G = 1, side 1).

With equal masses, no tilt and speed 1 the triangle turns rigidly: that exact
motion and the conserved energy are what the acceptance test compares against.
Pulls are softened by ``SOFTENING`` so a close pass stays finite.
"""

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_positive_int

SOFTENING = 0.05
_PAIRS = ((0, 1), (0, 2), (1, 2))


def simulate_three_body(
    duration: float = 9.6,
    steps: int = 9600,
    *,
    mass3: float = 1.0,
    speed: float = 1.0,
    tilt_deg: float = 10.0,
    sample_count: int = 121,
) -> dict[str, Any]:
    """Integrate the stars; samples hold every position, the energy drift and the closest pair."""
    t_end = validate_finite(duration, "duration", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    masses = (1.0, 1.0, validate_finite(mass3, "mass3", positive=True))
    pace = validate_finite(speed, "speed", nonnegative=True)
    tilt = math.radians(validate_finite(tilt_deg, "tilt_deg"))
    n_samples = validate_positive_int(sample_count, "sample_count")
    total = sum(masses)
    soft2 = SOFTENING * SOFTENING

    def centred(rows: list[list[float]]) -> list[list[float]]:
        drift = [sum(m * row[k] for m, row in zip(masses, rows)) / total for k in range(3)]
        return [[row[k] - drift[k] for k in range(3)] for row in rows]

    angles = [math.pi / 2 + 2 * math.pi * i / 3 for i in range(3)]
    x = centred([[math.cos(a) / math.sqrt(3), math.sin(a) / math.sqrt(3), 0.0] for a in angles])
    # The turning rate that keeps a unit triangle rigid under the softened pull.
    omega = math.sqrt(total / (1.0 + soft2) ** 1.5) * pace
    v = centred([
        [-omega * r[1] * math.cos(tilt), omega * r[0] * math.cos(tilt),
         omega * math.hypot(r[0], r[1]) * math.sin(tilt) * (-1 if i == 1 else 1)]
        for i, r in enumerate(x)
    ])

    def pulls() -> list[list[float]]:
        a = [[0.0] * 3 for _ in range(3)]
        for i, j in _PAIRS:
            d = [x[j][k] - x[i][k] for k in range(3)]
            r2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] + soft2
            f = 1.0 / (r2 * math.sqrt(r2))
            for k in range(3):
                a[i][k] += f * masses[j] * d[k]
                a[j][k] -= f * masses[i] * d[k]
        return a

    def energy() -> float:
        moving = sum(0.5 * m * sum(c * c for c in row) for m, row in zip(masses, v))
        return moving - sum(masses[i] * masses[j] / math.sqrt(math.dist(x[i], x[j]) ** 2 + soft2) for i, j in _PAIRS)

    dt = t_end / n_steps
    wanted = sample_indices(n_steps, n_samples)
    first = energy()
    worst = 0.0
    samples: list[dict[str, float]] = []
    a = pulls()
    for step in range(n_steps + 1):
        if step:
            for i in range(3):
                for k in range(3):
                    v[i][k] += 0.5 * dt * a[i][k]
                    x[i][k] += dt * v[i][k]
            a = pulls()
            for i in range(3):
                for k in range(3):
                    v[i][k] += 0.5 * dt * a[i][k]
        if step in wanted:
            off = abs(energy() - first)
            worst = max(worst, off)
            row = {"t": step * dt}
            for i in range(3):
                row |= {f"{axis}{i + 1}": x[i][k] for k, axis in enumerate("xyz")}
            row["closest"] = min(math.dist(x[i], x[j]) for i, j in _PAIRS)
            samples.append(row)
    return {
        "omega": omega,
        "initial_energy": first,
        "max_energy_error": worst,
        "relative_energy_error_percent": 100.0 * worst / abs(first),
        "samples": numbered_observations(samples),
    }
