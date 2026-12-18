"""Discrete acceptance for Bernoulli streamline identity vs body-shape panels.

Compares three obstacle silhouettes (capsule / circle / airfoil) as still
geometry, and accepts the SSIS potential-flow cylinder Cp landmarks plus
Bernoulli head constancy. Integer packet conservation is checked on a
1-D bypass channel that splits around each body mask. No animation engine.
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

BODIES = ("capsule", "circle", "airfoil")


def _ssis():
    return load_cli_args().load_vendored(
        "ffss_ssis_bernoulli_potential_flow",
        Path(__file__).resolve().parents[1] / "vendor/ssis_bernoulli_potential_flow_reference.py",
    )


def body_polyline(kind: str, *, samples: int = 48) -> list[tuple[float, float]]:
    """Closed still polyline for one silhouette in the unit box [-2,2]×[-1,1]."""
    name = str(kind)
    n = validate_positive_int(samples, "samples")
    if n < 8:
        raise ValueError("samples must be >= 8")
    if name == "circle":
        return [
            (math.cos(2.0 * math.pi * k / n), math.sin(2.0 * math.pi * k / n))
            for k in range(n)
        ] + [(1.0, 0.0)]
    if name == "capsule":
        # Stadium: semicircles on ±1.2 with flat top/bottom at |y|=0.55.
        pts: list[tuple[float, float]] = []
        half = n // 2
        for k in range(half + 1):
            t = math.pi * k / half
            pts.append((-1.2 + 0.55 * math.cos(math.pi - t), 0.55 * math.sin(math.pi - t)))
        for k in range(1, half + 1):
            t = math.pi * k / half
            pts.append((1.2 + 0.55 * math.cos(-t), 0.55 * math.sin(-t)))
        pts.append(pts[0])
        return pts
    if name == "airfoil":
        # Simple closed teardrop (not a Joukowski map — geometry for stills only).
        pts = []
        for k in range(n):
            t = 2.0 * math.pi * k / n
            # NACA-like foil sketch: thicker nose, tapered trailing edge.
            x = -math.cos(t)
            yt = 0.12 * (0.2969 * math.sqrt(max(1.0 + x, 0.0))
                         - 0.1260 * (1.0 + x)
                         - 0.3516 * (1.0 + x) ** 2
                         + 0.2843 * (1.0 + x) ** 3
                         - 0.1015 * (1.0 + x) ** 4)
            y = yt if t <= math.pi else -yt
            pts.append((x, y))
        pts.append(pts[0])
        return pts
    raise ValueError(f"unknown body {kind!r}; expected one of {BODIES}")


def body_spatial_record(kind: str, *, samples: int = 48) -> dict[str, Any]:
    """Still ``spatial`` figure for one body outline."""
    poly = body_polyline(kind, samples=samples)
    return {
        "title": f"{kind} silhouette",
        "x_title": "x",
        "y_title": "y",
        "anchors": {"nose": poly[0], "tail": poly[len(poly) // 2]},
        "elements": [{"type": "polyline", "name": kind, "points": poly}],
    }


def simulate_bypass_channel(
    kind: str,
    *,
    steps: int = 24,
    initial_packets: int = 120,
    branch_rate: int = 3,
) -> dict[str, Any]:
    """Integer packets: upstream → upper/lower bypass → downstream around a body.

    The body kind only labels the run; topology is identical so conservation
    and delay are comparable across silhouettes (drag/lift physics stay in SSIS).
    """
    if kind not in BODIES:
        raise ValueError(f"unknown body {kind!r}; expected one of {BODIES}")
    n_steps = validate_positive_int(steps, "steps")
    total = validate_nonnegative_int(initial_packets, "initial_packets")
    rate = validate_positive_int(branch_rate, "branch_rate")

    state = {"upstream": total, "upper": 0, "lower": 0, "downstream": 0}
    history = []
    for step in range(n_steps + 1):
        history.append(
            {
                "step": step,
                "body": kind,
                "upstream": state["upstream"],
                "upper": state["upper"],
                "lower": state["lower"],
                "downstream": state["downstream"],
                "total": sum(state.values()),
            }
        )
        if step == n_steps:
            break
        # Prefer equal split into the two bypass lanes, then drain downstream.
        take = min(rate, state["upstream"])
        half = take // 2
        other = take - half
        transfer_packets(state, "upstream", "upper", half)
        transfer_packets(state, "upstream", "lower", other)
        transfer_packets(state, "upper", "downstream", min(rate, state["upper"]))
        transfer_packets(state, "lower", "downstream", min(rate, state["lower"]))

    conserved = all(row["total"] == total for row in history)
    return {
        "body": kind,
        "steps": n_steps,
        "initial_packets": total,
        "conserved": conserved,
        "final_downstream": state["downstream"],
        "history": history,
    }


def simulate_bernoulli_bodies(
    *,
    freestream_mps: float = 1.0,
    radius_m: float = 1.0,
    density_kg_m3: float = 1.225,
    contour_samples: int = 16,
    channel_steps: int = 24,
    initial_packets: int = 120,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Accept SSIS cylinder Cp landmarks + Bernoulli head, plus bypass conservation."""
    u = validate_finite(freestream_mps, "freestream_mps", positive=True)
    a = validate_finite(radius_m, "radius_m", positive=True)
    rho = validate_finite(density_kg_m3, "density_kg_m3", positive=True)
    n_contour = validate_positive_int(contour_samples, "contour_samples")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    ref = _ssis()

    stagnation_cp = ref.cylinder_surface_cp(0.0, freestream_mps=u, radius_m=a)
    equator_cp = ref.cylinder_surface_cp(math.pi / 2, freestream_mps=u, radius_m=a)
    forces = ref.cylinder_force_coefficients(
        freestream_mps=u, radius_m=a, circulation_m2_s=0.0, samples=512
    )
    surface = ref.cylinder_surface_samples(
        freestream_mps=u, radius_m=a, samples=n_contour
    )
    # Build a constant-head streamline sample from freestream → equator speed.
    p_inf = 101325.0
    head = ref.bernoulli_head(p_inf, u, 0.0, density_kg_m3=rho)
    v_eq = ref.cylinder_surface_speed(math.pi / 2, freestream_mps=u, radius_m=a)
    p_eq = ref.pressure_from_bernoulli(head, v_eq, 0.0, density_kg_m3=rho)
    head_residual = ref.streamline_head_residual(
        [
            {"pressure_pa": p_inf, "speed_mps": u, "height_m": 0.0},
            {"pressure_pa": p_eq, "speed_mps": v_eq, "height_m": 0.0},
        ],
        density_kg_m3=rho,
    )

    channels = {
        kind: simulate_bypass_channel(
            kind, steps=channel_steps, initial_packets=initial_packets
        )
        for kind in BODIES
    }
    idx = sample_indices(max(n_contour - 1, 0), n_obs)
    samples = [surface[i] for i in sorted(idx)] if n_obs else []

    return {
        "freestream_mps": u,
        "radius_m": a,
        "density_kg_m3": rho,
        "stagnation_cp": stagnation_cp,
        "equator_cp": equator_cp,
        "drag_coefficient": forces["drag_coefficient"],
        "lift_coefficient": forces["lift_coefficient"],
        "head_residual_pa": head_residual,
        "surface": surface,
        "samples": samples,
        "channels": channels,
        "all_channels_conserved": all(ch["conserved"] for ch in channels.values()),
        "bodies": list(BODIES),
    }
