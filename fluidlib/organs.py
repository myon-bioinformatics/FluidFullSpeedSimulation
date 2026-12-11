"""Generic multi-organ flow, wave, and transduction models (heart, ear, eye)."""

from __future__ import annotations


def simulate_heart(*, hr_bpm: float = 72.0, sv_ml: float = 70.0, total_blood_ml: float = 5000.0) -> dict:
    """Compute cardiac output and closed-loop blood-volume conservation."""
    if hr_bpm <= 0 or sv_ml <= 0 or total_blood_ml <= sv_ml:
        raise ValueError("invalid cardiac parameters")
    co_l_per_min = (hr_bpm * sv_ml) / 1000.0
    daily_l = round((hr_bpm * sv_ml * 1440.0) / 1000.0)
    period_s = 60.0 / hr_bpm
    remaining_ml = total_blood_ml - sv_ml
    return {
        "organ": "heart",
        "cardiac_output_l_min": co_l_per_min,
        "daily_output_l": daily_l,
        "period_s": period_s,
        "conserved": (sv_ml + remaining_ml) == total_blood_ml,
    }


def simulate_ear(*, frequency_hz: float = 440.0, amplitude_pct: float = 60.0) -> dict:
    """Map sound frequency and amplitude to cochlea region and period."""
    if frequency_hz <= 0 or not 0.0 <= amplitude_pct <= 100.0:
        raise ValueError("invalid auditory parameters")
    region = "apex" if frequency_hz < 300.0 else "middle" if frequency_hz < 600.0 else "base"
    return {
        "organ": "ear",
        "period_ms": 1000.0 / frequency_hz,
        "amplitude_pct": amplitude_pct,
        "cochlea_region": region,
    }


def simulate_eye(*, brightness_pct: float = 50.0, wavelength_nm: float = 550.0) -> dict:
    """Map ambient brightness and wavelength to pupil diameter and cone response."""
    if not 0.0 <= brightness_pct <= 100.0 or not 380.0 <= wavelength_nm <= 780.0:
        raise ValueError("invalid optical parameters")
    pupil_mm = max(2.0, 8.0 - 0.06 * brightness_pct)
    retinal_flux_pct = brightness_pct * ((pupil_mm / 8.0) ** 2)
    cone = "S" if wavelength_nm < 490.0 else "M" if wavelength_nm < 580.0 else "L"
    return {
        "organ": "eye",
        "pupil_mm": pupil_mm,
        "retinal_flux_pct": retinal_flux_pct,
        "dominant_cone": cone,
    }


def simulate_lungs(*, rr_per_min: float = 15.0, tidal_ml: float = 500.0, dead_space_ml: float = 150.0) -> dict:
    """Compute minute and alveolar ventilation with gas-exchange volume balance."""
    if rr_per_min <= 0 or tidal_ml <= dead_space_ml or dead_space_ml < 0:
        raise ValueError("invalid respiratory parameters")
    minute_l = (rr_per_min * tidal_ml) / 1000.0
    alveolar_l = (rr_per_min * (tidal_ml - dead_space_ml)) / 1000.0
    return {
        "organ": "lungs",
        "minute_ventilation_l_min": minute_l,
        "alveolar_ventilation_l_min": alveolar_l,
        "dead_space_ml": dead_space_ml,
    }


def simulate_liver(*, intake_g: float = 60.0, buffer_pct: float = 60.0) -> dict:
    """Split ingested glucose into glycogen storage and blood release with exact mass conservation."""
    if intake_g < 0 or not 0.0 <= buffer_pct <= 100.0:
        raise ValueError("invalid hepatic buffer parameters")
    stored_g = intake_g * (buffer_pct / 100.0)
    released_g = intake_g - stored_g
    return {
        "organ": "liver",
        "stored_glycogen_g": stored_g,
        "released_glucose_g": released_g,
        "conserved": abs((stored_g + released_g) - intake_g) < 1e-12,
    }
