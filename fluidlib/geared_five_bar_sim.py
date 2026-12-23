"""Discrete geared five-bar pose acceptance (stdlib, no animation).

Samples closed-form pen poses for slipped-tooth phases 0,2,4,6,8 and accepts
that in-step motion stays near the midline while half-turn widens |x|.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import validate_positive_int
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports


def _ssis():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_geared_five_bar",
        Path(__file__).resolve().parents[1] / "vendor/ssis_geared_five_bar_reference.py",
    )


SLIP_PHASES = (0, 2, 4, 6, 8)


def simulate_geared_five_bar(
    *,
    samples: int = 24,
    teeth: int = 16,
) -> dict[str, Any]:
    """Return max |pen_x| per slip phase and closed-form line/eight compare."""
    n = validate_positive_int(samples, "samples")
    if n < 4:
        raise ValueError("samples must be >= 4")
    if type(teeth) is not int or teeth < 8:
        raise ValueError("teeth must be int >= 8")
    ref = _ssis()
    phase_rows: dict[str, dict[str, float]] = {}
    for slip in SLIP_PHASES:
        xs = []
        ys = []
        for i in range(n):
            th = 2.0 * math.pi * i / n
            pose = ref.pen_position(th, slipped_teeth=float(slip), teeth=teeth)
            xs.append(abs(pose["x_m"]))
            ys.append(pose["y_m"])
        phase_rows[str(slip)] = {
            "slipped_teeth": float(slip),
            "max_abs_x_m": max(xs),
            "y_span_m": max(ys) - min(ys),
        }
    line = ref.sample_path(slipped_teeth=0.0, teeth=teeth, samples=max(n, 8))
    eight = ref.sample_path(slipped_teeth=float(teeth // 2), teeth=teeth, samples=max(n, 8))
    return {
        "phases": phase_rows,
        "max_abs_x_line_m": line["max_abs_x_m"],
        "max_abs_x_eight_m": eight["max_abs_x_m"],
        "line_narrower": bool(line["max_abs_x_m"] < eight["max_abs_x_m"]),
        "teeth": float(teeth),
    }
