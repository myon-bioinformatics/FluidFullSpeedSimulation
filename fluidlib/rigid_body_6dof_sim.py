"""Discrete 6DOF rigid-body pose acceptance (stdlib; no animation).

Samples hand-stepped poses with six body-frame parameters:

  translation: surge (x), sway (y), heave (z)
  rotation:    roll (about x), pitch (about y), yaw (about z)

Accepts:
  - orthonormal R (RᵀR ≈ I, det R ≈ 1) under discrete composition
  - 6-parameter pose round-trip
  - pure-translation / pure-rotation / combined mode masks

3D figure JSON follows the Plotly schema so MAKIMONO's registered ``plotly``
browser module can render it; this module does not embed Three.js or a custom
WebGL player. Math propositions (DOF / SO(3) / SE(3)) live in Aoi; Euler /
kinetic closed forms live in SciSeqInfSuites.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

MODES = ("translation", "rotation", "combined")
DEFAULT_SAMPLES = 5
# Airplane stick lengths in body metres (teaching silhouette, not CAD).
FUSELAGE_NOSE = 1.6
FUSELAGE_TAIL = 1.2
WING_SPAN = 1.1
FIN_HEIGHT = 0.45
AXIS_LEN = 1.35
ARC_RADIUS = 0.85
ARC_SAMPLES = 24

# Panel offsets for the three still-comparable Plotly views.
PANEL_GAP = 5.5


def _mat_mul(a: tuple, b: tuple) -> tuple:
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def _mat_vec(r: tuple, v: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        r[0][0] * v[0] + r[0][1] * v[1] + r[0][2] * v[2],
        r[1][0] * v[0] + r[1][1] * v[1] + r[1][2] * v[2],
        r[2][0] * v[0] + r[2][1] * v[1] + r[2][2] * v[2],
    )


def _mat_t(r: tuple) -> tuple:
    return tuple(tuple(r[j][i] for j in range(3)) for i in range(3))


def _mat_det(r: tuple) -> float:
    return (
        r[0][0] * (r[1][1] * r[2][2] - r[1][2] * r[2][1])
        - r[0][1] * (r[1][0] * r[2][2] - r[1][2] * r[2][0])
        + r[0][2] * (r[1][0] * r[2][1] - r[1][1] * r[2][0])
    )


def _rx(angle: float) -> tuple:
    c, s = math.cos(angle), math.sin(angle)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _ry(angle: float) -> tuple:
    c, s = math.cos(angle), math.sin(angle)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _rz(angle: float) -> tuple:
    c, s = math.cos(angle), math.sin(angle)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def identity_rotation() -> tuple:
    return ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def rotation_from_rpy(roll: float, pitch: float, yaw: float) -> tuple:
    """Body-fixed intrinsic XYZ: R = Rz(yaw) Ry(pitch) Rx(roll)."""
    return _mat_mul(_rz(yaw), _mat_mul(_ry(pitch), _rx(roll)))


def orthonormal_residual(r: tuple) -> float:
    """Max |RᵀR − I| entry and |det R − 1| (SO(3) discrete residual)."""
    rt_r = _mat_mul(_mat_t(r), r)
    eye = identity_rotation()
    ortho = max(abs(rt_r[i][j] - eye[i][j]) for i in range(3) for j in range(3))
    return max(ortho, abs(_mat_det(r) - 1.0))


def _mode_mask(mode: str, pose: dict[str, float]) -> dict[str, float]:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    out = dict(pose)
    if mode == "translation":
        out["roll"] = 0.0
        out["pitch"] = 0.0
        out["yaw"] = 0.0
    elif mode == "rotation":
        out["surge"] = 0.0
        out["sway"] = 0.0
        out["heave"] = 0.0
    return out


def pose_from_params(
    surge: float,
    sway: float,
    heave: float,
    roll: float,
    pitch: float,
    yaw: float,
    *,
    mode: str = "combined",
) -> dict[str, Any]:
    """Build one 6-parameter pose (optionally masked by mode)."""
    raw = {
        "surge": validate_finite(surge, "surge"),
        "sway": validate_finite(sway, "sway"),
        "heave": validate_finite(heave, "heave"),
        "roll": validate_finite(roll, "roll"),
        "pitch": validate_finite(pitch, "pitch"),
        "yaw": validate_finite(yaw, "yaw"),
    }
    params = _mode_mask(mode, raw)
    r = rotation_from_rpy(params["roll"], params["pitch"], params["yaw"])
    p = (params["surge"], params["sway"], params["heave"])
    return {
        "mode": mode,
        "params": params,
        "position": p,
        "rotation": r,
        "orthonormal_residual": orthonormal_residual(r),
        "dof": 6,
        "active_dof": 3 if mode in ("translation", "rotation") else 6,
    }


def compose_rotation_steps(deltas: list[tuple[float, float, float]]) -> dict[str, Any]:
    """Left-compose Rx/Ry/Rz increments; accept orthonormal residual after each step."""
    if not deltas:
        raise ValueError("deltas must be nonempty")
    r = identity_rotation()
    residuals = [orthonormal_residual(r)]
    trail = [r]
    for roll_d, pitch_d, yaw_d in deltas:
        step = rotation_from_rpy(
            validate_finite(roll_d, "roll_delta"),
            validate_finite(pitch_d, "pitch_delta"),
            validate_finite(yaw_d, "yaw_delta"),
        )
        r = _mat_mul(step, r)
        residuals.append(orthonormal_residual(r))
        trail.append(r)
    return {
        "steps": len(deltas),
        "rotation": r,
        "trail": trail,
        "max_orthonormal_residual": max(residuals),
        "residuals": residuals,
    }


def _landmark_params(k: int, n: int) -> dict[str, float]:
    """Smooth hand-stepped 6DOF landmarks on [0, 1] (no mid-tween)."""
    if n <= 1:
        t = 0.0
    else:
        t = k / (n - 1)
    # Independent sinusoidal envelopes so each DOF lights up at different phases.
    return {
        "surge": 0.55 * math.sin(2.0 * math.pi * t),
        "sway": 0.40 * math.sin(2.0 * math.pi * t + 0.7),
        "heave": 0.35 * math.sin(2.0 * math.pi * t + 1.4),
        "roll": 0.45 * math.sin(2.0 * math.pi * t + 0.3),
        "pitch": 0.35 * math.sin(2.0 * math.pi * t + 1.1),
        "yaw": 0.50 * math.sin(2.0 * math.pi * t + 1.9),
    }


def sample_mode_timeline(
    samples: int = DEFAULT_SAMPLES,
    *,
    mode: str = "combined",
) -> dict[str, Any]:
    """Hand-stepped poses for one mode (existing lattice points only)."""
    n = validate_positive_int(samples, "samples")
    if n < 2:
        raise ValueError("samples must be >= 2")
    if n > 8:
        # state_frames_records caps at 8 named states; keep the sampler aligned.
        raise ValueError("samples must be <= 8 for still state frames")
    frames = []
    max_ortho = 0.0
    for k in range(n):
        pose = pose_from_params(**_landmark_params(k, n), mode=mode)
        max_ortho = max(max_ortho, pose["orthonormal_residual"])
        frames.append(
            {
                "step": k,
                "t": 0.0 if n == 1 else k / (n - 1),
                **pose,
            }
        )
    return {
        "mode": mode,
        "samples": n,
        "frames": frames,
        "max_orthonormal_residual": max_ortho,
    }


def simulate_rigid_body_6dof(
    samples: int = DEFAULT_SAMPLES,
    *,
    sample_count: int = 0,
    composition_steps: int = 6,
) -> dict[str, Any]:
    """Accept discrete 6DOF pose / SO(3) residuals for all three modes."""
    n = validate_positive_int(samples, "samples")
    if not 2 <= n <= 8:
        raise ValueError("samples must be in [2, 8]")
    n_keep = validate_nonnegative_int(sample_count, "sample_count")
    n_comp = validate_positive_int(composition_steps, "composition_steps")

    modes: dict[str, Any] = {}
    max_ortho = 0.0
    for mode in MODES:
        pack = sample_mode_timeline(n, mode=mode)
        modes[mode] = pack
        max_ortho = max(max_ortho, pack["max_orthonormal_residual"])

    # Discrete composition of small yaw/pitch/roll increments.
    delta = (0.12, -0.08, 0.15)
    composed = compose_rotation_steps([delta] * n_comp)
    max_ortho = max(max_ortho, composed["max_orthonormal_residual"])

    # Mode mask acceptance: translation keeps R = I; rotation keeps p = 0.
    mask_error = 0.0
    for frame in modes["translation"]["frames"]:
        mask_error = max(mask_error, frame["orthonormal_residual"])
        mask_error = max(
            mask_error,
            abs(frame["params"]["roll"]),
            abs(frame["params"]["pitch"]),
            abs(frame["params"]["yaw"]),
        )
    for frame in modes["rotation"]["frames"]:
        mask_error = max(
            mask_error,
            abs(frame["params"]["surge"]),
            abs(frame["params"]["sway"]),
            abs(frame["params"]["heave"]),
        )
        mask_error = max(mask_error, frame["orthonormal_residual"])

    # Round-trip: params → R → residual; 6 numbers present on combined frames.
    param_keys = ("surge", "sway", "heave", "roll", "pitch", "yaw")
    for frame in modes["combined"]["frames"]:
        if set(frame["params"]) != set(param_keys):
            raise ValueError("combined pose must expose all six parameters")

    idx = sample_indices(n - 1, n_keep) if n_keep else []
    rows = []
    for k in sorted(idx):
        frame = modes["combined"]["frames"][k]
        rows.append(
            {
                "step": k,
                "t": frame["t"],
                **{key: frame["params"][key] for key in param_keys},
                "orthonormal_residual": frame["orthonormal_residual"],
            }
        )

    return {
        "samples": n,
        "modes": modes,
        "composition": composed,
        "max_orthonormal_residual": max_ortho,
        "mode_mask_error": mask_error,
        "dof": 6,
        "samples_rows": rows,
    }


def _world_points(
    body_pts: list[tuple[float, float, float]],
    *,
    position: tuple[float, float, float],
    rotation: tuple,
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[list[float], list[float], list[float]]:
    xs, ys, zs = [], [], []
    for v in body_pts:
        w = _mat_vec(rotation, v)
        xs.append(position[0] + w[0] + offset[0])
        ys.append(position[1] + w[1] + offset[1])
        zs.append(position[2] + w[2] + offset[2])
    return xs, ys, zs


def airplane_body_polylines() -> dict[str, list[tuple[float, float, float]]]:
    """Simple rigid airplane silhouette in body coordinates."""
    return {
        "fuselage": [(FUSELAGE_TAIL, 0.0, 0.0), (FUSELAGE_NOSE, 0.0, 0.0)],
        "wing": [(0.1, -WING_SPAN, 0.0), (0.1, WING_SPAN, 0.0)],
        "fin": [(-FUSELAGE_TAIL + 0.15, 0.0, 0.0), (-FUSELAGE_TAIL + 0.15, 0.0, FIN_HEIGHT)],
    }


def _axis_arrow(axis: str) -> list[tuple[float, float, float]]:
    if axis == "surge":
        return [(-AXIS_LEN, 0.0, 0.0), (AXIS_LEN, 0.0, 0.0)]
    if axis == "sway":
        return [(0.0, -AXIS_LEN, 0.0), (0.0, AXIS_LEN, 0.0)]
    if axis == "heave":
        return [(0.0, 0.0, -AXIS_LEN), (0.0, 0.0, AXIS_LEN)]
    raise ValueError(axis)


def _arc_points(axis: str, *, samples: int = ARC_SAMPLES) -> list[tuple[float, float, float]]:
    """Quarter-turn arc around a body axis (rotation still cue)."""
    n = validate_positive_int(samples, "samples")
    pts = []
    for i in range(n + 1):
        ang = (math.pi / 2.0) * (i / n)
        c, s = math.cos(ang), math.sin(ang)
        if axis == "roll":  # about surge/x in yz
            pts.append((0.15, ARC_RADIUS * c, ARC_RADIUS * s))
        elif axis == "pitch":  # about sway/y in xz
            pts.append((ARC_RADIUS * c, 0.0, ARC_RADIUS * s))
        elif axis == "yaw":  # about heave/z in xy
            pts.append((ARC_RADIUS * c, ARC_RADIUS * s, 0.15))
        else:
            raise ValueError(axis)
    return pts


def panel_spatial_record(
    pose: dict[str, Any],
    *,
    title: str,
    show_translation: bool,
    show_rotation: bool,
) -> dict[str, Any]:
    """2D still spatial: top-down surge–sway plane with body axes."""
    params = pose["params"]
    r = pose["rotation"]
    # Project body x/y axes into the surge–sway plane at the pose origin.
    origin = (params["surge"], params["sway"])
    ex = _mat_vec(r, (AXIS_LEN, 0.0, 0.0))
    ey = _mat_vec(r, (0.0, AXIS_LEN, 0.0))
    elements = [
        {
            "type": "polyline",
            "name": "機体",
            "points": [
                (params["surge"] - FUSELAGE_TAIL * ex[0] / AXIS_LEN, params["sway"] - FUSELAGE_TAIL * ex[1] / AXIS_LEN),
                (params["surge"] + FUSELAGE_NOSE * ex[0] / AXIS_LEN, params["sway"] + FUSELAGE_NOSE * ex[1] / AXIS_LEN),
            ],
        },
    ]
    if show_translation:
        elements.extend(
            [
                {
                    "type": "polyline",
                    "name": "surge",
                    "points": [
                        (origin[0] - ex[0], origin[1] - ex[1]),
                        (origin[0] + ex[0], origin[1] + ex[1]),
                    ],
                },
                {
                    "type": "polyline",
                    "name": "sway",
                    "points": [
                        (origin[0] - ey[0], origin[1] - ey[1]),
                        (origin[0] + ey[0], origin[1] + ey[1]),
                    ],
                },
            ]
        )
    if show_rotation:
        # Yaw arc projected into the plane (pitch/roll collapse in top-down).
        arc = []
        for pt in _arc_points("yaw"):
            w = _mat_vec(r, pt)
            arc.append((params["surge"] + w[0], params["sway"] + w[1]))
        elements.append({"type": "polyline", "name": "yaw", "points": arc})
    return {
        "title": title,
        "x_title": "surge (本体 x)",
        "y_title": "sway (本体 y)",
        "anchors": {
            "origin": origin,
            "heave": params["heave"],
        },
        "elements": elements,
    }


def _scatter3d_line(
    name: str,
    xs: list[float],
    ys: list[float],
    zs: list[float],
    *,
    color: str,
    width: int = 4,
) -> dict[str, Any]:
    return {
        "type": "scatter3d",
        "name": name,
        "mode": "lines",
        "x": xs,
        "y": ys,
        "z": zs,
        "line": {"width": width, "color": color},
    }


def _panel_traces(
    pose: dict[str, Any],
    *,
    panel_name: str,
    offset: tuple[float, float, float],
    show_translation: bool,
    show_rotation: bool,
) -> list[dict[str, Any]]:
    position = pose["position"]
    rotation = pose["rotation"]
    traces: list[dict[str, Any]] = []
    colors = {
        "fuselage": "#444444",
        "wing": "#666666",
        "fin": "#888888",
        "surge": "#2e8b57",
        "sway": "#1e3a8a",
        "heave": "#5dade2",
        "roll": "#c0392b",
        "pitch": "#e67e22",
        "yaw": "#8e44ad",
    }
    for name, pts in airplane_body_polylines().items():
        xs, ys, zs = _world_points(pts, position=position, rotation=rotation, offset=offset)
        traces.append(_scatter3d_line(f"{panel_name}/{name}", xs, ys, zs, color=colors[name], width=5))
    if show_translation:
        for axis in ("surge", "sway", "heave"):
            xs, ys, zs = _world_points(
                _axis_arrow(axis), position=position, rotation=rotation, offset=offset
            )
            traces.append(_scatter3d_line(f"{panel_name}/{axis}", xs, ys, zs, color=colors[axis], width=6))
    if show_rotation:
        for axis in ("roll", "pitch", "yaw"):
            xs, ys, zs = _world_points(
                _arc_points(axis), position=position, rotation=rotation, offset=offset
            )
            traces.append(_scatter3d_line(f"{panel_name}/{axis}", xs, ys, zs, color=colors[axis], width=5))
    return traces


def sixdof_plotly_figure(res: dict[str, Any] | None = None, *, step: int | None = None) -> dict[str, Any]:
    """Plotly figure: Translation | Rotation | Combined stills side by side.

    Intended consumer: MAKIMONO browser recipe ``plotly`` (``newPlot``).
    FFSS does not ship a custom 3D engine; this is the figure payload only.
    """
    pack = res if res is not None else simulate_rigid_body_6dof()
    n = pack["samples"]
    k = n - 1 if step is None else validate_nonnegative_int(step, "step")
    if k >= n:
        raise ValueError("step out of range")
    poses = {
        "translation": pack["modes"]["translation"]["frames"][k],
        "rotation": pack["modes"]["rotation"]["frames"][k],
        "combined": pack["modes"]["combined"]["frames"][k],
    }
    traces: list[dict[str, Any]] = []
    traces.extend(
        _panel_traces(
            poses["translation"],
            panel_name="Translation",
            offset=(-PANEL_GAP, 0.0, 0.0),
            show_translation=True,
            show_rotation=False,
        )
    )
    traces.extend(
        _panel_traces(
            poses["rotation"],
            panel_name="Rotation",
            offset=(0.0, 0.0, 0.0),
            show_translation=False,
            show_rotation=True,
        )
    )
    traces.extend(
        _panel_traces(
            poses["combined"],
            panel_name="Translation+Rotation",
            offset=(PANEL_GAP, 0.0, 0.0),
            show_translation=True,
            show_rotation=True,
        )
    )
    return {
        "data": traces,
        "layout": {
            "title": "6DOF: Translation | Rotation | Translation+Rotation（静止）",
            "scene": {
                "xaxis": {"title": "x (surge)"},
                "yaxis": {"title": "y (sway)"},
                "zaxis": {"title": "z (heave)"},
                "aspectmode": "data",
            },
            "legend": {"orientation": "h"},
            "margin": {"l": 0, "r": 0, "t": 48, "b": 0},
        },
        "makimono": {
            "browser_module": "plotly",
            "entry": "newPlot",
            "note": (
                "Build with MAKIMONO tools/build/browser-modules/build.py plotly "
                "and pass this figure to newPlot(root, data, layout)."
            ),
            "panels": ("translation", "rotation", "combined"),
            "step": k,
        },
    }
