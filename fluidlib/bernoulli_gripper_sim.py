"""Discrete acceptance for Bernoulli-gripper radial film vs SSIS closed forms.

Accepts inviscid radial-gap speed / Δp / lift from the vendored SSIS reference,
and conserves integer air packets on a nozzle → gap → ambient channel.
Mechanical grippers (parallel, magnetic, needle, …) are out of scope.
No animation engine.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.ion_transport import transfer_packets
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _ssis():
    return load_cli_args().load_vendored(
        "ffss_ssis_bernoulli_potential_flow",
        Path(__file__).resolve().parents[1] / "vendor/ssis_bernoulli_potential_flow_reference.py",
    )


def pad_polyline(
    *,
    outer_radius_m: float = 0.05,
    inner_radius_m: float = 0.01,
    samples: int = 48,
) -> list[tuple[float, float]]:
    """Still plan-view ring for the pad (outer circle then reverse inner)."""
    r_out = validate_finite(outer_radius_m, "outer_radius_m", positive=True)
    r_in = validate_finite(inner_radius_m, "inner_radius_m", positive=True)
    n = validate_positive_int(samples, "samples")
    if r_out <= r_in:
        raise ValueError("outer_radius_m must exceed inner_radius_m")
    if n < 8:
        raise ValueError("samples must be >= 8")
    outer = [
        (r_out * math.cos(2.0 * math.pi * k / n), r_out * math.sin(2.0 * math.pi * k / n))
        for k in range(n)
    ]
    inner = [
        (r_in * math.cos(2.0 * math.pi * k / n), r_in * math.sin(2.0 * math.pi * k / n))
        for k in range(n - 1, -1, -1)
    ]
    return outer + [outer[0]] + inner + [inner[0]]


def pad_spatial_record(
    *,
    outer_radius_m: float = 0.05,
    inner_radius_m: float = 0.01,
    samples: int = 48,
) -> dict[str, Any]:
    poly = pad_polyline(
        outer_radius_m=outer_radius_m,
        inner_radius_m=inner_radius_m,
        samples=samples,
    )
    return {
        "title": "Bernoulli gripper pad (plan)",
        "axes": {
            "x": {"label": "x", "unit": "m", "type": "continuous"},
            "y": {"label": "y", "unit": "m", "type": "continuous"},
        },
        "series": [{"name": "pad", "points": [{"x": x, "y": y} for x, y in poly]}],
    }


def simulate_radial_channel(
    *,
    steps: int = 24,
    initial_packets: int = 120,
    branch_rate: int = 4,
) -> dict[str, Any]:
    """Integer packets: supply → gap film → ambient exhaust (mass conserved)."""
    n_steps = validate_positive_int(steps, "steps")
    total = validate_nonnegative_int(initial_packets, "initial_packets")
    rate = validate_positive_int(branch_rate, "branch_rate")

    state = {"supply": total, "gap": 0, "ambient": 0}
    history = []
    for step in range(n_steps + 1):
        history.append(
            {
                "step": step,
                "supply": state["supply"],
                "gap": state["gap"],
                "ambient": state["ambient"],
                "total": sum(state.values()),
            }
        )
        if step == n_steps:
            break
        transfer_packets(state, "supply", "gap", min(rate, state["supply"]))
        transfer_packets(state, "gap", "ambient", min(rate, state["gap"]))

    conserved = all(row["total"] == total for row in history)
    return {
        "steps": n_steps,
        "initial_packets": total,
        "conserved": conserved,
        "final_ambient": state["ambient"],
        "history": history,
    }


def simulate_bernoulli_gripper(
    *,
    flow_m3_s: float = 0.02,
    outer_radius_m: float = 0.05,
    inner_radius_m: float = 0.01,
    gap_m: float = 0.001,
    density_kg_m3: float = 1.225,
    radius_samples: int = 16,
    channel_steps: int = 24,
    initial_packets: int = 120,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Accept SSIS gripper closed forms + radial-channel conservation."""
    q = validate_finite(flow_m3_s, "flow_m3_s", positive=True)
    r_out = validate_finite(outer_radius_m, "outer_radius_m", positive=True)
    r_in = validate_finite(inner_radius_m, "inner_radius_m", positive=True)
    h = validate_finite(gap_m, "gap_m", positive=True)
    rho = validate_finite(density_kg_m3, "density_kg_m3", positive=True)
    n_contour = validate_positive_int(radius_samples, "radius_samples")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    if r_out <= r_in:
        raise ValueError("outer_radius_m must exceed inner_radius_m")

    ref = _ssis()
    speed_inner = ref.radial_gap_speed(q, r_in, h)
    drop_inner = ref.bernoulli_gripper_pressure_drop(q, r_in, h, density_kg_m3=rho)
    lift = ref.bernoulli_gripper_lift(
        q,
        outer_radius_m=r_out,
        inner_radius_m=r_in,
        gap_m=h,
        density_kg_m3=rho,
    )
    profile = ref.bernoulli_gripper_radius_samples(
        q,
        outer_radius_m=r_out,
        inner_radius_m=r_in,
        gap_m=h,
        density_kg_m3=rho,
        samples=n_contour,
    )
    # Streamline head constancy: ambient rest → gap film at inner rim.
    p_atm = 101325.0
    head = ref.bernoulli_head(p_atm, 0.0, 0.0, density_kg_m3=rho)
    p_gap = ref.pressure_from_bernoulli(head, speed_inner, 0.0, density_kg_m3=rho)
    head_residual = ref.streamline_head_residual(
        [
            {"pressure_pa": p_atm, "speed_mps": 0.0, "height_m": 0.0},
            {"pressure_pa": p_gap, "speed_mps": speed_inner, "height_m": 0.0},
        ],
        density_kg_m3=rho,
    )
    channel = simulate_radial_channel(
        steps=channel_steps, initial_packets=initial_packets
    )
    idx = sample_indices(max(n_contour - 1, 0), n_obs)
    samples = [profile[i] for i in sorted(idx)] if n_obs else []

    return {
        "flow_m3_s": q,
        "outer_radius_m": r_out,
        "inner_radius_m": r_in,
        "gap_m": h,
        "density_kg_m3": rho,
        "inner_speed_mps": speed_inner,
        "inner_pressure_drop_pa": drop_inner,
        "lift_n": lift,
        "head_residual_pa": head_residual,
        "profile": profile,
        "samples": samples,
        "channel": channel,
        "channel_conserved": channel["conserved"],
    }
