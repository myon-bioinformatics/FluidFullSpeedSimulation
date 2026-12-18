"""Discrete Rutherford scattering acceptance (stdlib, no animation).

Samples impact parameters → angles and accepts forward dominance of the
1/sin⁴(θ/2) yield against the SSIS closed form.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import validate_finite, validate_positive_int


def _ssis():
    return load_cli_args().load_vendored(
        "ffss_ssis_rutherford_scattering",
        Path(__file__).resolve().parents[1] / "vendor/ssis_rutherford_scattering_reference.py",
    )


def simulate_rutherford_scatter(
    *,
    samples: int = 32,
    b_min_m: float = 1.0e-14,
    b_max_m: float = 5.0e-13,
) -> dict[str, Any]:
    """Map a log-spaced impact-parameter grid to scattering angles and yields."""
    n = validate_positive_int(samples, "samples")
    if n < 4:
        raise ValueError("samples must be >= 4")
    b0 = validate_finite(b_min_m, "b_min_m", positive=True)
    b1 = validate_finite(b_max_m, "b_max_m", positive=True)
    if b1 <= b0:
        raise ValueError("b_max_m must be > b_min_m")
    ref = _ssis()
    ratios = []
    thetas = []
    yields = []
    for i in range(n):
        # Geometric spacing on [b0, b1].
        t = i / (n - 1)
        b = b0 * (b1 / b0) ** t
        row = ref.scattering_angle_rad(b)
        y = ref.relative_yield(row["theta_rad"])
        ratios.append(b)
        thetas.append(row["theta_deg"])
        yields.append(y["relative_n"])
    fwd = ref.forward_dominance()
    # Discrete acceptance on this impact-parameter grid.
    bounced = sum(1 for th in thetas if th >= 90.0)
    straight = sum(1 for th in thetas if th < 30.0)
    return {
        "impact_parameter_m": ratios,
        "theta_deg": thetas,
        "relative_n": yields,
        "straight_count": straight,
        "bounced_count": bounced,
        "forward_ratio": fwd["forward_ratio"],
        "forward_dominant": bool(fwd["forward_dominant"]),
        "mostly_forward": straight >= bounced,
    }
