"""Shared fixed-step simulation input checks and observation-grid selection.

Transferred from FluidFullSpeedSimulation 315e82800b9ee3ed60a2a8852befdd8534db5ae7.
MIT (see LICENSE.ffss-MIT). Models own their physical constraints.
"""

import math
from typing import Any


def validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def sample_indices(steps: int, sample_count: int, *, ties: str = "even") -> set[int]:
    """Select existing indices in [0, steps]. A single observation is the last.

    Use nearest-even for simulation samples, nearest-up for presentation
    keyframes. Never interpolate values or duplicate an observation.
    """
    validate_nonnegative_int(steps, "steps")
    validate_nonnegative_int(sample_count, "sample_count")
    if ties not in ("even", "up"):
        raise ValueError("ties must be even or up")
    if sample_count == 0:
        return set()
    if sample_count == 1:
        return {steps}
    if sample_count >= steps + 1:
        return set(range(steps + 1))
    spans = sample_count - 1
    indices = set()
    for i in range(sample_count):
        left, remainder = divmod(i * steps, spans)
        if 2 * remainder > spans or (2 * remainder == spans and (ties == "up" or left % 2)):
            left += 1
        indices.add(left)
    return indices
