"""Discrete acceptance for Einstein prediction identities (no animation).

Accepts SSIS closed-form time-dilation and Schwarzschild shadow/horizon
ratios, and catalogs confirmed vs unconfirmed predictions as discrete
state rows. Does not solve Einstein's field equations.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _ssis():
    return load_cli_args().load_vendored(
        "ffss_ssis_einstein_gr",
        Path(__file__).resolve().parents[1] / "vendor/ssis_einstein_gr_reference.py",
    )


def simulate_einstein_predictions(
    *,
    beta_samples: tuple[float, ...] | list[float] | None = None,
    sample_count: int = 0,
    mass_kg: float = 1.0e30,
) -> dict[str, Any]:
    """Accept SR time-dilation residuals and Schwarzschild shadow ratio."""
    ref = _ssis()
    betas = (0.0, 0.3, 0.6, 0.9) if beta_samples is None else tuple(beta_samples)
    if not betas:
        raise ValueError("beta_samples must be nonempty")
    n_keep = validate_nonnegative_int(sample_count, "sample_count")
    mass = validate_finite(mass_kg, "mass_kg", positive=True)

    dilation_rows: list[dict[str, float]] = []
    max_factor_error = 0.0
    for beta in betas:
        b = validate_finite(beta, "beta")
        if abs(b) >= 1.0:
            raise ValueError("each beta must satisfy |beta| < 1")
        factor = ref.lorentz_time_factor(b)
        expected = math.sqrt(1.0 - b * b)
        err = abs(factor - expected)
        max_factor_error = max(max_factor_error, err)
        t = 10.0
        tau = ref.proper_time(t, b)
        dilation_rows.append(
            {
                "beta": b,
                "lorentz_factor": factor,
                "proper_time_s": tau,
                "factor_error": err,
            }
        )

    rs = ref.schwarzschild_radius_m(mass)
    rsh = ref.schwarzschild_shadow_radius_m(mass)
    ratio = ref.shadow_over_horizon_ratio()
    ratio_error = abs(rsh / rs - ratio)
    catalog = ref.prediction_catalog()
    confirmed = [row for row in catalog if row["status"] == "confirmed"]
    unconfirmed = [row for row in catalog if row["status"] == "unconfirmed"]

    if n_keep:
        keep = sample_indices(len(dilation_rows) - 1, n_keep)
        samples = [dilation_rows[i] for i in sorted(keep)]
    else:
        samples = list(dilation_rows)

    return {
        "mass_kg": mass,
        "horizon_m": rs,
        "shadow_m": rsh,
        "shadow_over_horizon": ratio,
        "shadow_ratio_error": ratio_error,
        "max_lorentz_factor_error": max_factor_error,
        "confirmed_count": len(confirmed),
        "unconfirmed_count": len(unconfirmed),
        "catalog": catalog,
        "dilation_rows": dilation_rows,
        "samples": samples,
    }


def prediction_state_rows(res: dict[str, Any] | None = None) -> dict[str, dict[str, float | str]]:
    """Named states for still state_frames (confirmed vs unconfirmed)."""
    data = res or simulate_einstein_predictions()
    states: dict[str, dict[str, float | str]] = {}
    for row in data["catalog"]:
        states[row["id"]] = {
            "status": row["status"],
            "confirmed_flag": 1.0 if row["status"] == "confirmed" else 0.0,
            "shadow_ratio": round(data["shadow_over_horizon"], 6),
        }
    return states
