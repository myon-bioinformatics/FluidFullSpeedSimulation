"""Discrete-time Vicsek model: self-propelled particles align with neighbours under angular noise."""

import math
import random
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _order_parameter(headings: list[float]) -> tuple[float, float]:
    """Return (phi, mean heading): phi = |sum of unit velocities| / N, 1 = aligned, ~1/sqrt(N) = disordered."""
    sum_cos = math.fsum(math.cos(theta) for theta in headings)
    sum_sin = math.fsum(math.sin(theta) for theta in headings)
    return math.hypot(sum_cos, sum_sin) / len(headings), math.atan2(sum_sin, sum_cos)


def simulate_vicsek_flocking(
    duration_s: float = 200.0,
    steps: int = 200,
    *,
    particle_count: int = 120,
    box_length_m: float = 4.0,
    interaction_radius_m: float = 1.0,
    speed_m_s: float = 0.03,
    noise_width_rad: float = 0.4,
    seed: int = 0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Run the Vicsek model in a periodic square box.

    Each step, every particle takes the direction of the vector sum of the unit velocities of all
    particles within ``interaction_radius_m`` (itself included, minimum-image distance), adds a
    uniform angle in [-noise_width/2, +noise_width/2], then moves ``speed * dt`` along the new heading.
    """
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    count = validate_positive_int(particle_count, "particle_count")
    box = validate_finite(box_length_m, "box_length_m", positive=True)
    radius = validate_finite(interaction_radius_m, "interaction_radius_m", positive=True)
    speed = validate_finite(speed_m_s, "speed_m_s", nonnegative=True)
    noise = validate_finite(noise_width_rad, "noise_width_rad", nonnegative=True)
    if noise > 2.0 * math.pi:
        raise ValueError("noise_width_rad must be <= 2*pi")
    seed_value = validate_nonnegative_int(seed, "seed")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    stride = speed * dt
    if stride > 0.5 * box:
        raise ValueError("speed_m_s * dt must be <= box_length_m / 2")

    rng = random.Random(seed_value)
    xs = [rng.uniform(0.0, box) for _ in range(count)]
    ys = [rng.uniform(0.0, box) for _ in range(count)]
    headings = [rng.uniform(-math.pi, math.pi) for _ in range(count)]

    radius_sq = radius * radius
    half_box = 0.5 * box
    cells = int(box // radius)
    use_cells = cells >= 3  # fewer cells: the 3x3 neighbourhood would visit a cell twice
    cell_size = box / cells if use_cells else box

    def _neighbour_sum(index: int, buckets: dict[tuple[int, int], list[int]] | None) -> tuple[float, float]:
        x, y = xs[index], ys[index]
        if buckets is None:
            candidates: Any = range(count)
        else:
            cx, cy = int(x / cell_size) % cells, int(y / cell_size) % cells
            candidates = [
                other
                for dx in (-1, 0, 1)
                for dy in (-1, 0, 1)
                for other in buckets.get(((cx + dx) % cells, (cy + dy) % cells), ())
            ]
        sum_cos = 0.0
        sum_sin = 0.0
        for other in candidates:
            dx = abs(xs[other] - x)
            dy = abs(ys[other] - y)
            if dx > half_box:
                dx = box - dx
            if dy > half_box:
                dy = box - dy
            if dx * dx + dy * dy <= radius_sq:
                sum_cos += cos_cache[other]
                sum_sin += sin_cache[other]
        return sum_cos, sum_sin

    initial_phi, initial_mean = _order_parameter(headings)
    phi, mean_heading = initial_phi, initial_mean
    min_phi = max_phi = initial_phi
    late_phi: list[float] = []
    max_stride_error_m = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "order_parameter": phi, "mean_heading_rad": mean_heading})

    for step in range(1, n_steps + 1):
        if dt == 0.0:  # no time passes: nothing aligns or moves, the samples repeat the initial state
            late_phi.append(phi)
            if step in sample_idx:
                samples.append({"time_s": 0.0, "order_parameter": phi, "mean_heading_rad": mean_heading})
            continue
        cos_cache = [math.cos(theta) for theta in headings]
        sin_cache = [math.sin(theta) for theta in headings]
        buckets: dict[tuple[int, int], list[int]] | None = None
        if use_cells:
            buckets = {}
            for index in range(count):
                key = (int(xs[index] / cell_size) % cells, int(ys[index] / cell_size) % cells)
                buckets.setdefault(key, []).append(index)

        new_headings: list[float] = []
        for index in range(count):
            sum_cos, sum_sin = _neighbour_sum(index, buckets)
            norm = math.hypot(sum_cos, sum_sin)
            # Exactly opposed neighbours leave no mean direction: keep the particle's own heading.
            base = math.atan2(sum_sin, sum_cos) if norm > 1e-12 else headings[index]
            new_headings.append(base + rng.uniform(-0.5 * noise, 0.5 * noise))

        for index in range(count):
            theta = new_headings[index]
            step_x = stride * math.cos(theta)
            step_y = stride * math.sin(theta)
            max_stride_error_m = max(max_stride_error_m, abs(math.hypot(step_x, step_y) - stride))
            xs[index] = (xs[index] + step_x) % box
            ys[index] = (ys[index] + step_y) % box
            if xs[index] >= box:  # float modulo can return the modulus itself
                xs[index] = 0.0
            if ys[index] >= box:
                ys[index] = 0.0
        headings = new_headings

        phi, mean_heading = _order_parameter(headings)
        min_phi = min(min_phi, phi)
        max_phi = max(max_phi, phi)
        if 2 * step > n_steps:
            late_phi.append(phi)
        if step in sample_idx:
            samples.append({"time_s": step * dt, "order_parameter": phi, "mean_heading_rad": mean_heading})

    return {
        "order_parameter": phi,
        "mean_heading_rad": mean_heading,
        "initial_order_parameter": initial_phi,
        "initial_mean_heading_rad": initial_mean,
        "late_mean_order_parameter": math.fsum(late_phi) / len(late_phi),
        "min_order_parameter": min_phi,
        "max_order_parameter": max_phi,
        "max_stride_error_m": max_stride_error_m,
        "number_density_m2": count / (box * box),
        "x_m": xs,
        "y_m": ys,
        "heading_rad": headings,
        "samples": numbered_observations(samples),
    }
