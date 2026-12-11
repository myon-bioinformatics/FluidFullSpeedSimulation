"""Mass-conserving comparison of fixed roll media vs. fluidized-bed filter media."""

from __future__ import annotations

import math


def _real(value: float, name: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    return value


def simulate_filter_media(
    *,
    mode: str = "fluidized",
    days: int = 14,
    waste_load_g_per_day: float = 10.0,
    aeration_l_per_min: float = 12.0,
    clog_capacity_g: float = 50.0,
    clean_interval_days: int | None = None,
) -> dict:
    """Simulate daily waste trapping, nitrification, and mass conservation.

    Compares fixed ``"roll"`` media (which traps solids, clogs over time, and
    requires periodic cleaning) against aerated ``"fluidized"`` media (which
    stays suspended and self-cleans without solid buildup).
    """
    if mode not in ("roll", "fluidized"):
        raise ValueError("mode must be 'roll' or 'fluidized'")
    if type(days) is not int or days < 1:
        raise ValueError("days must be a positive integer")
    if clean_interval_days is not None and (
        type(clean_interval_days) is not int or clean_interval_days < 1
    ):
        raise ValueError("clean_interval_days must be a positive integer or None")

    load = _real(waste_load_g_per_day, "waste_load_g_per_day")
    aeration = _real(aeration_l_per_min, "aeration_l_per_min")
    capacity = _real(clog_capacity_g, "clog_capacity_g")
    if load < 0 or aeration < 0 or capacity <= 0:
        raise ValueError(
            "waste_load_g_per_day >= 0, aeration_l_per_min >= 0, and clog_capacity_g > 0 are required"
        )

    trapped_g = 0.0
    nitrated_g = 0.0
    effluent_g = 0.0
    cleaned_g = 0.0
    history: list[dict] = []

    for day in range(1, days + 1):
        if mode == "roll":
            # Fixed roll media traps part of the daily solids and clogs.
            trap_fraction = 0.55
            day_trapped = load * trap_fraction
            trapped_g += day_trapped
            clog_ratio = min(1.0, trapped_g / capacity)
            nitr_eff = 0.85 * (1.0 - 0.75 * clog_ratio)
            dissolved = load - day_trapped
            day_nitrated = dissolved * nitr_eff
            day_effluent = dissolved - day_nitrated
            nitrated_g += day_nitrated
            effluent_g += day_effluent
            if clean_interval_days is not None and day % clean_interval_days == 0:
                cleaned_g += trapped_g
                trapped_g = 0.0
        else:
            # Fluidized media suspends solids when aeration is active; no clogging.
            circulation = aeration / (aeration + 3.0) if aeration > 0 else 0.0
            day_trapped = 0.0 if aeration >= 4.0 else load * 0.25 * (1.0 - aeration / 4.0)
            trapped_g += day_trapped
            clog_ratio = min(1.0, trapped_g / capacity)
            nitr_eff = 0.92 * circulation * (1.0 - 0.5 * clog_ratio)
            dissolved = load - day_trapped
            day_nitrated = dissolved * nitr_eff
            day_effluent = dissolved - day_nitrated
            nitrated_g += day_nitrated
            effluent_g += day_effluent

        total_in = load * day
        total_out = nitrated_g + trapped_g + effluent_g + cleaned_g
        if not math.isclose(
            total_in, total_out, rel_tol=1e-12, abs_tol=1e-9
        ):
            raise RuntimeError("mass conservation violated")

        history.append(
            {
                "day": day,
                "trapped_solids_g": round(trapped_g, 6),
                "clog_ratio": round(clog_ratio, 6),
                "nitrified_g": round(nitrated_g, 6),
                "effluent_unconverted_g": round(effluent_g, 6),
                "cleaned_removed_g": round(cleaned_g, 6),
            }
        )

    return {
        "mode": mode,
        "days": days,
        "total_in_g": load * days,
        "nitrified_g": nitrated_g,
        "trapped_solids_g": trapped_g,
        "effluent_unconverted_g": effluent_g,
        "cleaned_removed_g": cleaned_g,
        "final_clog_ratio": history[-1]["clog_ratio"],
        "mass_conserved": True,
        "history": history,
    }
