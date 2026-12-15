"""Articulated 2D link-chain (snake-block / LEGO chain) kinematic solver.

Follows a head trajectory with N rigid links of fixed length L and bounded
joint bend angle |theta| <= max_bend_deg, preserving segment lengths and
reporting the maximum observed joint bend.
"""

from __future__ import annotations

import math
from typing import Sequence


def snake_wave_path(
    *,
    steps: int = 16,
    dx: float = 0.45,
    amplitude: float = 1.2,
    cycles: float = 1.5,
) -> list[tuple[float, float]]:
    """Generate a smooth S-wave head path for articulated chain demonstrations."""
    if type(steps) is not int or not (2 <= steps <= 240):
        raise ValueError("steps must be an integer in 2..240")
    if not (math.isfinite(dx) and dx > 0 and math.isfinite(amplitude) and amplitude >= 0 and math.isfinite(cycles) and cycles > 0):
        raise ValueError("dx, amplitude, and cycles must be finite and valid")
    return [
        (i * dx, amplitude * math.sin(2.0 * math.pi * cycles * i / (steps - 1)))
        for i in range(steps)
    ]


def _clamp_angle_diff(prev_angle: float, next_angle: float, max_rad: float) -> float:
    diff = (next_angle - prev_angle + math.pi) % (2.0 * math.pi) - math.pi
    if diff > max_rad:
        return prev_angle + max_rad
    if diff < -max_rad:
        return prev_angle - max_rad
    return next_angle


def simulate_link_chain(
    head_path: Sequence[Sequence[float]],
    *,
    n_links: int = 6,
    link_length: float = 1.0,
    max_bend_deg: float = 45.0,
) -> dict:
    """Simulate an N-node articulated chain following ``head_path``."""
    if type(n_links) is not int or not (2 <= n_links <= 64):
        raise ValueError("n_links must be an integer in 2..64")
    if not (math.isfinite(link_length) and link_length > 0):
        raise ValueError("link_length must be positive and finite")
    if not (math.isfinite(max_bend_deg) and 0 < max_bend_deg <= 180.0):
        raise ValueError("max_bend_deg must be in (0, 180]")
    if len(head_path) < 2:
        raise ValueError("head_path must contain at least 2 points")

    parsed_head: list[tuple[float, float]] = []
    for pt in head_path:
        if len(pt) != 2:
            raise ValueError("each head_path point must be (x, y)")
        x, y = float(pt[0]), float(pt[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError("head_path coordinates must be finite")
        parsed_head.append((x, y))

    max_bend_rad = math.radians(max_bend_deg)
    x0, y0 = parsed_head[0]
    nodes: list[tuple[float, float]] = [(x0 - k * link_length, y0) for k in range(n_links)]

    frames = []
    max_observed_bend_deg = 0.0
    max_length_error = 0.0

    for step, (hx, hy) in enumerate(parsed_head):
        # A held input is still an observation. Re-projecting an already
        # constrained pose can move it by a few ulps on every idle tick.
        if step and (hx, hy) == nodes[0]:
            frames.append({"step": step, "nodes": [list(point) for point in nodes]})
            continue
        nodes[0] = (hx, hy)
        seg_angles: list[float] = []
        for k in range(1, n_links):
            px, py = nodes[k - 1]
            cx, cy = nodes[k]
            vx, vy = cx - px, cy - py
            dist = math.hypot(vx, vy)
            if dist == 0.0:
                angle = seg_angles[-1] if seg_angles else math.pi
            else:
                angle = math.atan2(vy, vx)
            if k >= 2 and max_bend_deg < 180.0:
                angle = _clamp_angle_diff(seg_angles[-1], angle, max_bend_rad)
            seg_angles.append(angle)
            nx = px + link_length * math.cos(angle)
            ny = py + link_length * math.sin(angle)
            nodes[k] = (nx, ny)
            max_length_error = max(max_length_error, abs(math.hypot(nx - px, ny - py) - link_length))
            if k >= 2:
                diff = abs((seg_angles[-1] - seg_angles[-2] + math.pi) % (2.0 * math.pi) - math.pi)
                max_observed_bend_deg = max(max_observed_bend_deg, math.degrees(diff))

        # Consumers need the same coordinates used to measure link error.
        frames.append({
            "step": step,
            "nodes": [[nx, ny] for nx, ny in nodes],
        })

    return {
        "n_links": n_links,
        "link_length": link_length,
        "max_bend_deg": max_bend_deg,
        "max_observed_bend_deg": round(max_observed_bend_deg, 6),
        "max_length_error": max_length_error,
        "frames": frames,
    }
