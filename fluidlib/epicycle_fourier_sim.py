"""Discrete epicycle reconstruction and Mars retrograde samples (stdlib, no animation).

A five-point star is sampled and rebuilt from the largest Fourier circles.
The root-mean-square miss is accepted only when adding circles lowers it.
Circular Earth and Mars are sampled over one synodic turn, and the
opposition samples are accepted only when the geocentric longitude steps
backward. The Fourier identities live in Aoi. The two-circle closed forms
live in SciSeqInfSuites. This module keeps the discrete samples.
"""

from __future__ import annotations

import cmath, math

from fluidlib.simulation_inputs import validate_positive_int


STAR_POINTS = 5
EARTH_RADIUS = 1.0
MARS_RADIUS = 1.523679


def star_point(fraction: float) -> complex:
    tips = []
    for index in range(STAR_POINTS):
        angle = -math.pi / 2.0 + index * 2.0 * math.pi / STAR_POINTS
        tips.append(cmath.exp(1j * angle))
    order = [(2 * index) % STAR_POINTS for index in range(STAR_POINTS)]
    vertices = [tips[index] for index in order]
    scaled = (fraction % 1.0) * STAR_POINTS
    edge = min(int(scaled), STAR_POINTS - 1)
    local = scaled - edge
    start = vertices[edge]
    end = vertices[(edge + 1) % STAR_POINTS]
    return start * (1.0 - local) + end * local


def star_samples(count: int) -> list[complex]:
    total = validate_positive_int(count, "count")
    if total < 8:
        raise ValueError("count must be >= 8")
    return [star_point(index / total) for index in range(total)]


def fourier_coefficients(samples: list[complex]) -> list[tuple[int, complex]]:
    count = len(samples)
    coefficients = []
    half = count // 2
    # Exactly count distinct residues, including +half for odd count.
    for harmonic in range(-half, count - half):
        total = 0j
        for index, value in enumerate(samples):
            total += value * cmath.exp(-2j * math.pi * harmonic * index / count)
        coefficients.append((harmonic, total / count))
    return coefficients


def _ranked_fourier_coefficients(samples: list[complex]) -> list[tuple[int, complex]]:
    return sorted(fourier_coefficients(samples), key=lambda item: abs(item[1]), reverse=True)


def reconstruction_rms(samples: list[complex], circles: int) -> float:
    chosen_count = validate_positive_int(circles, "circles")
    return _ranked_reconstruction_rms(samples, _ranked_fourier_coefficients(samples), chosen_count)


def _ranked_reconstruction_rms(
    samples: list[complex], coefficients: list[tuple[int, complex]], circles: int
) -> float:
    if circles > len(coefficients):
        raise ValueError("circles exceeds the coefficient count")
    chosen = coefficients[:circles]
    count = len(samples)
    total = 0.0
    for index, value in enumerate(samples):
        rebuilt = 0j
        for harmonic, coefficient in chosen:
            rebuilt += coefficient * cmath.exp(2j * math.pi * harmonic * index / count)
        total += abs(rebuilt - value) ** 2
    return math.sqrt(total / count)


def mars_longitude(turn: float) -> float:
    """Geocentric longitude after ``turn`` Earth years, circular model."""
    earth = EARTH_RADIUS * cmath.exp(2j * math.pi * turn)
    mars_period = MARS_RADIUS ** 1.5
    mars = MARS_RADIUS * cmath.exp(2j * math.pi * turn / mars_period)
    relative = mars - earth
    return math.atan2(relative.imag, relative.real)


def simulate_epicycle_fourier(*, samples: int = 256, mars_samples: int = 360) -> dict:
    star = star_samples(samples)
    coefficients = _ranked_fourier_coefficients(star)
    rms_two = _ranked_reconstruction_rms(star, coefficients, 2)
    rms_eight = _ranked_reconstruction_rms(star, coefficients, 8)
    rms_thirty_two = _ranked_reconstruction_rms(star, coefficients, 32)
    count = validate_positive_int(mars_samples, "mars_samples")
    if count < 16:
        raise ValueError("mars_samples must be >= 16")
    mars_period = MARS_RADIUS ** 1.5
    synodic = 1.0 / abs(1.0 - 1.0 / mars_period)
    step = synodic / count
    retrograde = 0
    opposition_step = mars_longitude(step) - mars_longitude(-step)
    opposition_step = math.atan2(math.sin(opposition_step), math.cos(opposition_step))
    for index in range(count):
        turn = synodic * index / count
        delta = mars_longitude(turn + step) - mars_longitude(turn - step)
        delta = math.atan2(math.sin(delta), math.cos(delta))
        if delta < 0.0:
            retrograde += 1
    return {
        "schema": "epicycle-fourier/v1",
        "samples": len(star),
        "rms_two": rms_two,
        "rms_eight": rms_eight,
        "rms_thirty_two": rms_thirty_two,
        "error_falls": rms_two > rms_eight > rms_thirty_two,
        "synodic_years": synodic,
        "mars_samples": count,
        "retrograde_samples": retrograde,
        "opposition_step_rad": opposition_step,
        "opposition_retrograde": opposition_step < 0.0,
        "retrograde_ok": retrograde > 0 and opposition_step < 0.0,
        "animation_played": False,
    }
