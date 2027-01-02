"""Approach/hold/retreat gap cycle with snap hysteresis (github.io #1103).

Phase 2 of the MagSafe workshop topic: a case between phone and
charger opens a z-direction gap ``g``.  The generic mathematics --
the attenuation family ``A(g) = (g0 / (g0 + g)) ** p`` and the
capture/release threshold semantics -- is Aoi's layer
(``triglib/magsafe_gap.py``); the in-plane snap dynamics are the
frozen ``magsafe_sim``.  This module is the discrete-time side only:
it drives the gap through one approach, hold, and retreat cycle at
constant speed per phase and records when the state captures and
releases, so the workshop can draw the hysteresis loop as a time
series instead of two static branches.

The point the cycle makes: inside the band between the capture and
release gaps the same gap is free on the way in and snapped on the
way out.  The attenuation curve itself is single-valued, so the
approach and retreat work integrals of the model force
``F(g) = peak_force_n * A(g)`` cancel; the history dependence lives
in the thresholds, not in ``A(g)``.  Defaults (``g0 = 2 mm``,
``p = 3``, capture ``2 mm``, release ``4 mm``, peak force ``10 N``)
match Aoi's illustrative scales and are not measured or specified
values for any product.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_magsafe_gap_cycle(
    duration_s: float = 4.0,
    steps: int = 4000,
    *,
    gap_start_mm: float = 8.0,
    gap_min_mm: float = 0.0,
    approach_fraction: float = 0.4,
    hold_fraction: float = 0.2,
    reference_gap_mm: float = 2.0,
    exponent: float = 3.0,
    capture_gap_mm: float = 2.0,
    release_gap_mm: float = 4.0,
    peak_force_n: float = 10.0,
    sample_count: int = 81,
) -> dict[str, Any]:
    """Run one approach/hold/retreat gap cycle with hysteresis state.

    The gap moves linearly from ``gap_start_mm`` to ``gap_min_mm``
    over the approach fraction of the duration, holds, then returns
    linearly over the remaining fraction.  State follows Aoi's
    threshold semantics: free until ``gap <= capture_gap_mm``,
    snapped until ``gap > release_gap_mm``.  ``capture_time_s`` /
    ``release_time_s`` are the first step times at which the state
    flips (``None`` when the cycle never captures or never
    releases), resolved to one step.
    """
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    gap_start = validate_finite(gap_start_mm, "gap_start_mm", nonnegative=True)
    gap_min = validate_finite(gap_min_mm, "gap_min_mm", nonnegative=True)
    approach = validate_finite(
        approach_fraction, "approach_fraction", positive=True)
    hold = validate_finite(hold_fraction, "hold_fraction", nonnegative=True)
    if approach + hold >= 1.0:
        raise ValueError("approach_fraction + hold_fraction must be < 1")
    if gap_min > gap_start:
        raise ValueError("gap_min_mm must be <= gap_start_mm")
    g0 = validate_finite(reference_gap_mm, "reference_gap_mm", positive=True)
    power = validate_finite(exponent, "exponent", positive=True)
    capture = validate_finite(capture_gap_mm, "capture_gap_mm", nonnegative=True)
    release = validate_finite(release_gap_mm, "release_gap_mm", nonnegative=True)
    if release < capture:
        raise ValueError(
            "release_gap_mm must be >= capture_gap_mm "
            "(a narrower release threshold is not hysteresis)")
    peak = validate_finite(peak_force_n, "peak_force_n", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    t_approach_end = approach * t_end
    t_hold_end = (approach + hold) * t_end

    def gap_at(time_s: float) -> float:
        if time_s <= t_approach_end:
            fraction = time_s / t_approach_end if t_approach_end else 1.0
            return gap_start + (gap_min - gap_start) * fraction
        if time_s <= t_hold_end:
            return gap_min
        fraction = (time_s - t_hold_end) / (t_end - t_hold_end)
        return gap_min + (gap_start - gap_min) * fraction

    def attenuation(gap_mm: float) -> float:
        return (g0 / (g0 + gap_mm)) ** power

    snapped = gap_start <= capture
    capture_time: float | None = 0.0 if snapped else None
    release_time: float | None = None
    snapped_steps = 0
    band_free_steps = 0
    band_snapped_steps = 0
    approach_work_j = 0.0
    retreat_work_j = 0.0
    previous_gap = gap_start
    previous_force = peak * attenuation(gap_start)
    sample_idx = sample_indices(n_steps, n_samples)
    observations: list[dict[str, float | str]] = []

    def row(time_s: float, gap_mm: float, is_snapped: bool) -> dict[str, float | str]:
        att = attenuation(gap_mm)
        return {
            "time_s": time_s,
            "gap_mm": gap_mm,
            "attenuation": att,
            "force_n": peak * att,
            "snapped": 1 if is_snapped else 0,
            "state": "snapped" if is_snapped else "free",
            "in_hysteresis_band": 1 if capture < gap_mm <= release else 0,
        }

    if 0 in sample_idx:
        observations.append(row(0.0, gap_start, snapped))

    for step in range(1, n_steps + 1):
        time_s = step * dt
        gap = gap_at(time_s)
        force = peak * attenuation(gap)
        # Trapezoid work of the attractive force over the gap change:
        # closing the gap (dg < 0) is work done by the magnet.
        work_j = -0.5 * (previous_force + force) * (gap - previous_gap) / 1000.0
        if time_s <= t_approach_end:
            approach_work_j += work_j
        elif time_s > t_hold_end:
            retreat_work_j += work_j
        previous_gap, previous_force = gap, force

        was_snapped = snapped
        snapped = gap <= release if was_snapped else gap <= capture
        if snapped and not was_snapped and capture_time is None:
            capture_time = time_s
        if was_snapped and not snapped and release_time is None:
            release_time = time_s
        if snapped:
            snapped_steps += 1
        if capture < gap <= release:
            if snapped:
                band_snapped_steps += 1
            else:
                band_free_steps += 1
        if step in sample_idx:
            observations.append(row(time_s, gap, snapped))

    return {
        "model": "magsafe_gap_cycle",
        "duration_s": t_end,
        "steps": n_steps,
        "dt_s": dt,
        "gap_start_mm": gap_start,
        "gap_min_mm": gap_min,
        "capture_gap_mm": capture,
        "release_gap_mm": release,
        "hysteresis_band_mm": release - capture,
        "capture_time_s": capture_time,
        "release_time_s": release_time,
        "snapped_duration_s": snapped_steps * dt,
        "band_free_duration_s": band_free_steps * dt,
        "band_snapped_duration_s": band_snapped_steps * dt,
        "max_attenuation": attenuation(gap_min),
        "approach_work_j": approach_work_j,
        "retreat_work_j": retreat_work_j,
        "net_work_j": approach_work_j + retreat_work_j,
        "final_gap_mm": gap_at(t_end),
        "final_snapped": snapped,
        "observations": numbered_observations(observations),
    }
