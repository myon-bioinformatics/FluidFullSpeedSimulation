"""Discrete particle-count acceptance for the four concentration formulas.

Algebraic definitions live in Aoi. Optional density conversions live in
SciSeqInfSuites. Here counts are conserved integers (solute + solvent).
"""

from __future__ import annotations

from typing import Any

from .simulation_inputs import validate_finite, validate_nonnegative_int


def concentration_from_counts(
    *,
    solute_particles: int,
    solvent_particles: int,
    volume_l: float,
    solvent_kg: float,
    solute_mass_kg: float,
    solvent_mass_kg: float,
) -> dict[str, float]:
    """Map conserved particle / mass counts to the four concentration measures.

    One particle is treated as one mole for teaching (n = particle count).
    """
    n_solute = validate_nonnegative_int(solute_particles, "solute_particles")
    n_solvent = validate_nonnegative_int(solvent_particles, "solvent_particles")
    vol = validate_finite(volume_l, "volume_l", positive=True)
    m_solvent = validate_finite(solvent_kg, "solvent_kg", positive=True)
    mass_solute = validate_finite(solute_mass_kg, "solute_mass_kg", nonnegative=True)
    mass_solvent = validate_finite(solvent_mass_kg, "solvent_mass_kg", positive=True)
    total_n = n_solute + n_solvent
    if total_n <= 0:
        raise ValueError("need at least one particle")
    mass_solution = mass_solute + mass_solvent
    return {
        "solute_particles": float(n_solute),
        "solvent_particles": float(n_solvent),
        "total_particles": float(total_n),
        "molarity_mol_l": n_solute / vol,
        "molality_mol_kg": n_solute / m_solvent,
        "mole_fraction": n_solute / total_n,
        "mass_percent": 100.0 * mass_solute / mass_solution,
        "mass_solution_kg": mass_solution,
    }


def simulate_concentration_cases() -> dict[str, Any]:
    """Two conserved mixtures for still state frames."""
    dilute = concentration_from_counts(
        solute_particles=2,
        solvent_particles=98,
        volume_l=1.0,
        solvent_kg=1.0,
        solute_mass_kg=0.0585,
        solvent_mass_kg=1.0,
    )
    rich = concentration_from_counts(
        solute_particles=20,
        solvent_particles=80,
        volume_l=1.0,
        solvent_kg=1.0,
        solute_mass_kg=0.585,
        solvent_mass_kg=1.0,
    )
    return {"薄い": dilute, "濃い": rich}
