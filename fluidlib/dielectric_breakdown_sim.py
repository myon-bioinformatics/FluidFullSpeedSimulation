"""Discrete dielectric-breakdown acceptance against the empty-gap closed form.

The empty cloud-to-ground gap is solved on a model grid and compared with the
vendored SSIS potential and field. Growth uses the vendored weights
``|∇φ|^η``. The grid, seed, and random walk are a model: the video prints no
lattice size. This is a still solve, not an animation.
"""

from __future__ import annotations

import math
import random
from typing import Any

from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_NX = 21
DEFAULT_NY = 31
DEFAULT_HEIGHT = 1.0
DEFAULT_PHI_GROUND = 0.0
DEFAULT_PHI_CLOUD = 1.0
DEFAULT_ETA = 1.6
DEFAULT_STEPS = 24
DEFAULT_SEED = 7
DEFAULT_JACOBI = 400
EMPTY_GAP_TOL = 2e-3
PRINTED_ETA = (0.5, 1.0, 1.6, 2.0, 4.0)


def _ref():
    return load_ssis_reference("dielectric_breakdown")


def _grid_shape(nx: int, ny: int) -> tuple[int, int]:
    nx = validate_positive_int(nx, "nx")
    ny = validate_positive_int(ny, "ny")
    if nx < 5 or ny < 5:
        raise ValueError("nx and ny must be at least 5")
    return nx, ny


def solve_potential(
    *,
    nx: int = DEFAULT_NX,
    ny: int = DEFAULT_NY,
    phi_ground: float = DEFAULT_PHI_GROUND,
    phi_cloud: float = DEFAULT_PHI_CLOUD,
    channel: set[tuple[int, int]] | None = None,
    iterations: int = DEFAULT_JACOBI,
) -> list[list[float]]:
    """Jacobi solve of ``∇²φ = 0`` with Neumann side walls.

    Row 0 is the ground. Row ``ny - 1`` is the cloud. Channel cells, if any,
    stay at the cloud potential. The physical domain is square, so horizontal
    and vertical spacings differ when nx != ny.
    """
    nx, ny = _grid_shape(nx, ny)
    ground = validate_finite(phi_ground, "phi_ground")
    cloud = validate_finite(phi_cloud, "phi_cloud")
    iterations = validate_positive_int(iterations, "iterations")
    held = set(channel or ())
    # The field uses dx = height / (nx - 1) and dy = height / (ny - 1).
    # Height cancels in the normalized Jacobi coefficients.
    wx = (nx - 1) ** 2
    wy = (ny - 1) ** 2
    denominator = 2 * (wx + wy)
    phi = [[ground + (cloud - ground) * y / (ny - 1) for _x in range(nx)] for y in range(ny)]
    for _ in range(iterations):
        nxt = [row[:] for row in phi]
        for y in range(1, ny - 1):
            for x in range(nx):
                if (x, y) in held:
                    nxt[y][x] = cloud
                    continue
                left = phi[y][x + 1] if x == 0 else phi[y][x - 1]
                right = phi[y][x - 1] if x == nx - 1 else phi[y][x + 1]
                nxt[y][x] = (wx * (left + right) + wy * (phi[y - 1][x] + phi[y + 1][x])) / denominator
        for x in range(nx):
            nxt[0][x] = ground
            nxt[ny - 1][x] = cloud
        phi = nxt
    return phi


def field_magnitude(phi: list[list[float]], x: int, y: int, dx: float, dy: float) -> float:
    ny = len(phi)
    nx = len(phi[0])
    if x == 0:
        dphidx = (phi[y][x + 1] - phi[y][x]) / dx
    elif x == nx - 1:
        dphidx = (phi[y][x] - phi[y][x - 1]) / dx
    else:
        dphidx = (phi[y][x + 1] - phi[y][x - 1]) / (2.0 * dx)
    if y == 0:
        dphidy = (phi[y + 1][x] - phi[y][x]) / dy
    elif y == ny - 1:
        dphidy = (phi[y][x] - phi[y - 1][x]) / dy
    else:
        dphidy = (phi[y + 1][x] - phi[y - 1][x]) / (2.0 * dy)
    return math.hypot(dphidx, dphidy)


def _candidates(channel: set[tuple[int, int]], nx: int, ny: int) -> list[tuple[int, int]]:
    found = []
    for x, y in channel:
        for nx_, ny_ in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx_ < nx and 0 < ny_ < ny - 1 and (nx_, ny_) not in channel:
                found.append((nx_, ny_))
    return sorted(set(found))


def simulate_dielectric_breakdown(
    *,
    nx: int = DEFAULT_NX,
    ny: int = DEFAULT_NY,
    height: float = DEFAULT_HEIGHT,
    eta: float = DEFAULT_ETA,
    steps: int = DEFAULT_STEPS,
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    """Accept the empty gap, then grow one model channel."""
    ref = _ref()
    nx, ny = _grid_shape(nx, ny)
    height = validate_finite(height, "height", positive=True)
    eta = validate_finite(eta, "eta", nonnegative=True)
    steps = validate_positive_int(steps, "steps")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    dx = height / (nx - 1)
    dy = height / (ny - 1)
    empty = solve_potential(nx=nx, ny=ny)
    worst_phi = 0.0
    worst_field = 0.0
    closed_field = ref.empty_gap_field_magnitude(height, DEFAULT_PHI_GROUND, DEFAULT_PHI_CLOUD)
    for y in range(ny):
        level = height * y / (ny - 1)
        closed = ref.empty_gap_potential(level, height, DEFAULT_PHI_GROUND, DEFAULT_PHI_CLOUD)
        for x in range(nx):
            worst_phi = max(worst_phi, abs(empty[y][x] - closed))
            if 0 < y < ny - 1:
                worst_field = max(
                    worst_field,
                    abs(field_magnitude(empty, x, y, dx, dy) - closed_field),
                )

    channel = {(nx // 2, ny - 2)}
    rng = random.Random(seed)
    grown = []
    concentration = {}
    for step in range(steps):
        phi = solve_potential(nx=nx, ny=ny, channel=channel, iterations=120)
        spots = _candidates(channel, nx, ny)
        if not spots:
            break
        weights = [
            ref.growth_weight(field_magnitude(phi, x, y, dx, dy), eta)
            for x, y in spots
        ]
        probs = ref.growth_probabilities(weights)
        if step == 0:
            for printed in PRINTED_ETA:
                printed_weights = [
                    ref.growth_weight(field_magnitude(phi, x, y, dx, dy), printed)
                    for x, y in spots
                ]
                printed_probs = ref.growth_probabilities(printed_weights)
                concentration[str(printed)] = ref.half_odds_site_fraction(printed_probs)
        pick = rng.random()
        cursor = 0.0
        chosen = spots[-1]
        for spot, prob in zip(spots, probs):
            cursor += prob
            if pick <= cursor:
                chosen = spot
                break
        channel.add(chosen)
        grown.append({"step": step + 1, "x": chosen[0], "y": chosen[1], "spots": len(spots)})
        if chosen[1] == 1:
            break

    channel_phi = solve_potential(nx=nx, ny=ny, channel=channel, iterations=160)
    mid_y = ny // 2
    mid_closed = ref.empty_gap_potential(
        height * mid_y / (ny - 1), height, DEFAULT_PHI_GROUND, DEFAULT_PHI_CLOUD
    )
    channel_gap = abs(channel_phi[mid_y][nx // 2] - mid_closed)
    facts = ref.dielectric_breakdown_display_facts()
    return {
        "nx": nx,
        "ny": ny,
        "height": height,
        "eta": eta,
        "steps_grown": len(grown),
        "empty_phi_error": worst_phi,
        "empty_field_error": worst_field,
        "closed_field": closed_field,
        "empty_gap_accepted": worst_phi < EMPTY_GAP_TOL and worst_field < 5e-2,
        "channel_leaves_closed_form": channel_gap > 1e-3,
        "channel_mid_gap": channel_gap,
        "half_odds_fraction": concentration,
        "eta4_more_concentrated": concentration.get("4.0", 1.0) < concentration.get("0.5", 0.0),
        "grown": grown,
        "reached_ground": any(item["y"] == 1 for item in grown),
        "animation_played": False,
        "video_prints_grid": False,
        "printed_laplace": facts["printed_laplace"],
        "printed_odds": facts["printed_odds"],
        "vendor_path": str(ssis_vendor_path("dielectric_breakdown_reference")),
        "model_note": "格子と種は模型。動画は格子寸法を印刷しない。",
    }
