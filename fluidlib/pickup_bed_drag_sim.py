"""Discrete pickup-bed wake / tailgate drag acceptance (stdlib).

Builds a coarse 2D control-volume momentum deficit for tailgate-up vs
tailgate-down geometries and accepts relative ΔCd against the SSIS closed-form
2D/3D bands. No CFD animation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import validate_finite, validate_positive_int
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports


def _ssis():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_pickup_bed_drag",
        Path(__file__).resolve().parents[1] / "vendor/ssis_pickup_bed_drag_reference.py",
    )


def _wake_deficit_profile(
    *,
    n_cells: int,
    open_bed: bool,
    u_inf: float,
) -> list[float]:
    """Piecewise wake u(y): open bed digs a deeper slower core than capped bed."""
    # y in [0,1] across the vertical station behind the cab.
    rows: list[float] = []
    for i in range(n_cells):
        y = i / max(n_cells - 1, 1)
        if open_bed:
            # Dive into bed → wider slow wake (tweet story).
            core = 0.35 + 0.45 * (1.0 - abs(2.0 * y - 1.0))
            u = u_inf * (1.0 - core)
        else:
            # Recirculating capped cavity → roof stream skims; thinner deficit.
            core = 0.12 + 0.18 * max(0.0, 1.0 - abs(2.0 * y - 1.0) / 0.6)
            u = u_inf * (1.0 - min(core, 0.45))
        rows.append(u)
    return rows


def simulate_pickup_bed_drag(
    *,
    n_cells: int = 33,
    u_inf_mps: float = 30.0,
    density_kg_m3: float = 1.2,
    height_m: float = 1.5,
    width_m: float = 1.8,
) -> dict[str, Any]:
    """Compare discrete wake deficits and accept against SSIS Cd bands."""
    n = validate_positive_int(n_cells, "n_cells")
    if n < 5:
        raise ValueError("n_cells must be >= 5")
    u_inf = validate_finite(u_inf_mps, "u_inf_mps", positive=True)
    rho = validate_finite(density_kg_m3, "density_kg_m3", positive=True)
    h = validate_finite(height_m, "height_m", positive=True)
    w = validate_finite(width_m, "width_m", positive=True)
    dy = h / (n - 1)

    def drag_from_profile(profile: list[float]) -> float:
        # 2D momentum deficit per unit width, then × width: ∫ ρ u (u_inf−u) dy · w
        total = 0.0
        for i, u in enumerate(profile):
            weight = 0.5 if i in (0, n - 1) else 1.0
            total += weight * rho * u * (u_inf - u) * dy
        return total * w

    up = _wake_deficit_profile(n_cells=n, open_bed=False, u_inf=u_inf)
    down = _wake_deficit_profile(n_cells=n, open_bed=True, u_inf=u_inf)
    drag_up = drag_from_profile(up)
    drag_down = drag_from_profile(down)
    q = 0.5 * rho * u_inf * u_inf
    area = h * w
    cd_up = drag_up / (q * area)
    cd_down = drag_down / (q * area)
    relative_delta = (cd_down - cd_up) / cd_up

    ref = _ssis()
    closed = ref.bed_drag_coefficients()
    bands = ref.tweet_bands()
    return {
        "n_cells": n,
        "u_inf_mps": u_inf,
        "dynamic_pressure_pa": q,
        "drag_up_n": drag_up,
        "drag_down_n": drag_down,
        "cd_up": cd_up,
        "cd_down": cd_down,
        "relative_delta_cd": relative_delta,
        "closed_relative_delta_2d": closed["relative_delta_cd_2d"],
        "closed_relative_delta_3d": closed["relative_delta_cd_3d"],
        "two_d_band_lo": bands["two_d_band_lo"],
        "two_d_band_hi": bands["two_d_band_hi"],
        "three_d_band_lo": bands["three_d_band_lo"],
        "three_d_band_hi": bands["three_d_band_hi"],
        "wake_up": up,
        "wake_down": down,
    }
