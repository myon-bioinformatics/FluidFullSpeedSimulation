"""Still projections for conserved concentration particle counts."""

from __future__ import annotations

from .concentration_particles_sim import simulate_concentration_cases
from .timeline import lesson_frames_records, state_frames_records


def concentration_lesson_frames() -> list:
    return lesson_frames_records(
        {
            "01 モル濃度": (
                "M = n_solute / V_solution",
                "定義の代数は Aoi、粒子数はここで保存",
            ),
            "02 質量モル濃度": (
                "m = n_solute / kg_solvent",
                "溶媒質量を分母にする",
            ),
            "03 モル分率": (
                "x_A = n_A / (n_A + n_B)",
                "粒子数の比だけ",
            ),
            "04 質量パーセント": (
                "100 · mass_solute / mass_solution",
                "質量も溶質+溶媒で保存",
            ),
        },
        title="四つの濃度の式",
        guide=True,
    )


def concentration_state_frames(cases: dict | None = None) -> list:
    data = cases if cases is not None else simulate_concentration_cases()
    return state_frames_records(
        {
            "薄い": {
                "M / mol·L⁻¹": round(data["薄い"]["molarity_mol_l"], 4),
                "m / mol·kg⁻¹": round(data["薄い"]["molality_mol_kg"], 4),
                "x": round(data["薄い"]["mole_fraction"], 4),
                "mass%": round(data["薄い"]["mass_percent"], 4),
                "粒子合計": int(data["薄い"]["total_particles"]),
            },
            "濃い": {
                "M / mol·L⁻¹": round(data["濃い"]["molarity_mol_l"], 4),
                "m / mol·kg⁻¹": round(data["濃い"]["molality_mol_kg"], 4),
                "x": round(data["濃い"]["mole_fraction"], 4),
                "mass%": round(data["濃い"]["mass_percent"], 4),
                "粒子合計": int(data["濃い"]["total_particles"]),
            },
        },
        title="濃度の二標本",
        unit="",
        guide=True,
    )
