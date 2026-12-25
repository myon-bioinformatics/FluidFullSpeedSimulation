"""Discrete acceptance for the radar echo figure (no animation)."""

from __future__ import annotations

from typing import Any

from .ssis_fresnel_afir_bind import load_ssis_reference


def simulate_radar_echo() -> dict[str, Any]:
    radar = load_ssis_reference("radar_echo")
    facts = radar.radar_echo_facts()
    recovered = []
    errors = []
    for delay_us, shown in zip(facts["printed_delays_us"], facts["printed_ranges_km"], strict=True):
        delay_s = delay_us * 1.0e-6
        range_km = radar.radar_range_m(delay_s) / 1000.0
        recovered.append(round(range_km, 2))
        errors.append(abs(round(range_km, 2) - shown))
    return {
        "recovered_km": tuple(recovered),
        "range_errors_km": tuple(errors),
        "echo_200us_km": round(radar.radar_range_m(200.0e-6) / 1000.0, 2),
        "unambiguous_km": radar.unambiguous_range_m(facts["prf_hz"]) / 1000.0,
        "pulse_cycles": radar.pulse_cycles(facts["carrier_hz"], facts["pulse_s"]),
        "prf_hz": facts["prf_hz"],
        "carrier_hz": facts["carrier_hz"],
        "animation_played": False,
    }
