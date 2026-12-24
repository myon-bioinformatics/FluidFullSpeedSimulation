"""Discrete lattice random-walk acceptance (stdlib, no animation).

Walkers start at the origin of Z^d. Each step moves one lattice unit
along one axis. A walker that returns to the origin after leaving is
counted once and then removed from the remaining count, matching the
video's decreasing counter. The mean square used for acceptance keeps
every walker walking, because removal conditions the survivors.

Exact return probabilities live in Aoi. The mean-square and diffusion
closed forms live in SciSeqInfSuites. This module checks the discrete
walk, the return count and the conservation
remaining + returned = walkers.
"""

from __future__ import annotations

import random

from fluidlib.simulation_inputs import validate_nonnegative_int, validate_positive_int


DIMENSIONS = (1, 2, 3)


def _dimension(value: int) -> int:
    axes = validate_positive_int(value, "dimension")
    if axes not in DIMENSIONS:
        raise ValueError("dimension must be 1, 2 or 3")
    return axes


def _seed(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("seed must be a nonnegative integer")
    return value


def _step(position: list[int], axes: int, rng: random.Random) -> None:
    axis = rng.randrange(axes)
    position[axis] += -1 if rng.randrange(2) == 0 else 1


def simulate_lattice_walk(
    *,
    dimension: int = 2,
    walkers: int = 100,
    steps: int = 20,
    seed: int = 11,
) -> dict:
    """Walk ``walkers`` particles and record the remaining count after each step."""
    axes = _dimension(dimension)
    count = validate_positive_int(walkers, "walkers")
    horizon = validate_nonnegative_int(steps, "steps")
    rng = random.Random(_seed(seed))

    positions = [[0] * axes for _ in range(count)]
    active = [True] * count
    returned = 0
    frames = [{
        "step": 0,
        "remaining": count,
        "returned": 0,
        "mean_square_m2": 0.0,
    }]
    square_sum = 0.0
    for step in range(1, horizon + 1):
        square_sum = 0.0
        for index, position in enumerate(positions):
            _step(position, axes, rng)
            square_sum += sum(coord * coord for coord in position)
            if active[index] and all(coord == 0 for coord in position):
                active[index] = False
                returned += 1
        remaining = count - returned
        frames.append({
            "step": step,
            "remaining": remaining,
            "returned": returned,
            "mean_square_m2": square_sum / count,
        })

    conservation_ok = all(
        frame["remaining"] + frame["returned"] == count for frame in frames
    )
    return {
        "schema": "lattice-walk/v1",
        "dimension": axes,
        "walkers": count,
        "steps": horizon,
        "seed": seed,
        "remaining": frames[-1]["remaining"],
        "returned": returned,
        "mean_square_m2": frames[-1]["mean_square_m2"],
        "conservation_ok": conservation_ok,
        "frames": frames,
    }


def compare_dimensions(*, walkers: int = 100, steps: int = 20, seed: int = 11) -> dict:
    """Run the same walker count in 2D and 3D and keep both still records."""
    plane = simulate_lattice_walk(dimension=2, walkers=walkers, steps=steps, seed=seed)
    space = simulate_lattice_walk(dimension=3, walkers=walkers, steps=steps, seed=seed)
    return {
        "schema": "lattice-walk-compare/v1",
        "plane": plane,
        "space": space,
        "plane_returns_more": plane["returned"] > space["returned"],
        "conservation_ok": plane["conservation_ok"] and space["conservation_ok"],
    }
