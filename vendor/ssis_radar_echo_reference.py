"""Radar echo range closed forms printed beside the aircraft figure.

Source: https://x.com/matheorems/status/2135092942373077217

The pulse travels out and back, so the range is

    R = c Delta t / 2

The figure prints c = 2.998e8 m/s. The SI value in
``exam_science_common.C_LIGHT`` rounds to the same displayed kilometres
on the printed delays from 100 us to 300 us. A 200 us echo is 29.98 km.

Pulses repeat every 1 ms, so the pulse-repetition frequency is 1 kHz.
That rate is independent of the 3 GHz carrier. The unambiguous range is

    R_max = c / (2 PRF)

about 150 km. A 1 us burst at 3 GHz holds 3000 carrier cycles; the
figure draws 12 of them.

This module does not simulate a radar receiver. Aoi owns the identity
checks. No pulse animation.
"""

from __future__ import annotations

from ssislib.exam_science_common import C_LIGHT
from ssislib.vacuum_validation import _finite

__all__ = (
    "PRINTED_C_MPS",
    "pulse_cycles",
    "radar_echo_facts",
    "radar_range_m",
    "unambiguous_range_m",
)

PRINTED_C_MPS = 2.998e8
PRINTED_DELAYS_US = (100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300)
PRINTED_RANGES_KM = (14.99, 17.99, 20.99, 23.98, 26.98, 29.98, 32.98, 35.98, 38.97, 41.97, 44.97)


def radar_range_m(delay_s, *, c_mps=C_LIGHT) -> float:
    """Return R = c Delta t / 2 for a positive echo delay."""
    delay = _finite(delay_s, "delay_s", positive=True)
    speed = _finite(c_mps, "c_mps", positive=True)
    return speed * delay / 2.0


def unambiguous_range_m(prf_hz, *, c_mps=C_LIGHT) -> float:
    """Return R_max = c / (2 PRF) for a positive pulse-repetition frequency."""
    prf = _finite(prf_hz, "prf_hz", positive=True)
    speed = _finite(c_mps, "c_mps", positive=True)
    return speed / (2.0 * prf)


def pulse_cycles(frequency_hz, duration_s) -> float:
    """Return the carrier-cycle count f tau inside one pulse."""
    frequency = _finite(frequency_hz, "frequency_hz", positive=True)
    duration = _finite(duration_s, "duration_s", positive=True)
    return frequency * duration


def radar_echo_facts() -> dict[str, str | float | int | bool | tuple]:
    """Return the printed radar labels."""
    return {
        "kind": "radar-echo",
        "formula": "R = c Delta t / 2",
        "printed_c_mps": PRINTED_C_MPS,
        "si_c_mps": C_LIGHT,
        "carrier_hz": 3.0e9,
        "pulse_s": 1.0e-6,
        "printed_cycles": 3000,
        "drawn_cycles": 12,
        "pulse_period_s": 1.0e-3,
        "prf_hz": 1000.0,
        "printed_unambiguous_range_km": 150.0,
        "printed_delays_us": PRINTED_DELAYS_US,
        "printed_ranges_km": PRINTED_RANGES_KM,
        "prf_is_independent_of_carrier": True,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
