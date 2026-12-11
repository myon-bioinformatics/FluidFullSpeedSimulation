"""Exact integer-packet glomerular filtration & tubular reabsorption model.

Compares size-only mesh sieving against the kidney's two-stage strategy
(pressure filtration of ~180 L/day followed by ~99% water and ~100% glucose
reabsorption into ~1.5 L/day urine), conserving water, protein, glucose, and
urea packets exactly.
"""

from __future__ import annotations


def simulate_nephron(
    mode: str = "filtration_reabsorption",
    *,
    water_filtered_l: int = 180,
    reabsorb_pct: int = 99,
    glucose_packets: int = 100,
    urea_packets: int = 100,
    protein_packets: int = 100,
) -> dict:
    """Simulate daily fluid and solute partitioning with exact integer conservation."""
    if mode not in ("filtration_reabsorption", "mesh_block_glucose", "mesh_pass_urea"):
        raise ValueError(f"unknown mode: {mode!r}")
    if water_filtered_l < 1 or not 0 <= reabsorb_pct <= 100:
        raise ValueError("invalid water or reabsorption parameters")
    if min(glucose_packets, urea_packets, protein_packets) < 0:
        raise ValueError("solute counts must be nonnegative")

    if mode == "mesh_block_glucose":
        # Mesh pore smaller than glucose (MW 180) also blocks or fails to clear urea (MW 60) cleanly.
        urine_water = 0
        urine_urea = 0
        urine_glucose = 0
        urine_protein = 0
    elif mode == "mesh_pass_urea":
        # Mesh pore passing urea (MW 60) cannot hold back glucose (MW 180) without reabsorption.
        urine_water = max(1, round(water_filtered_l * (100 - reabsorb_pct) / 100))
        urine_urea = urea_packets
        urine_glucose = glucose_packets
        urine_protein = 0
    else:
        # Two-stage kidney strategy: filter ~180 L/day, reabsorb ~99% water & 100% glucose.
        urine_water = max(1, round(water_filtered_l * (100 - reabsorb_pct) / 100))
        urine_urea = urea_packets
        urine_glucose = 0
        urine_protein = 0

    blood_water = water_filtered_l - urine_water
    blood_urea = urea_packets - urine_urea
    blood_glucose = glucose_packets - urine_glucose
    blood_protein = protein_packets - urine_protein

    conserved = (
        blood_water + urine_water == water_filtered_l
        and blood_urea + urine_urea == urea_packets
        and blood_glucose + urine_glucose == glucose_packets
        and blood_protein + urine_protein == protein_packets
    )
    return {
        "mode": mode,
        "filtered_water_l": water_filtered_l,
        "reabsorbed_water_l": blood_water,
        "urine_water_l": urine_water,
        "urine_urea": urine_urea,
        "urine_glucose": urine_glucose,
        "blood_protein": blood_protein,
        "blood_glucose": blood_glucose,
        "conserved": conserved,
    }
