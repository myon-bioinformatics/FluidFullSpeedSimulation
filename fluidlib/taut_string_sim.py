"""Discrete taut-string impulse acceptance for the 2016 Todai two-ball problem.

Two masses m and 3m joined by a light string. The string is slack, then taut
at one discrete event. Post-impulse velocities, momentum, kinetic energy and
COM come from the vendored SSIS taut-string reference (elastic collide_spheres
with e = 1). Standard library only; still samples, no animation.
"""

from __future__ import annotations

import math
import sys
import types
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MASS1_KG = 1.0
DEFAULT_MASS2_KG = 3.0
DEFAULT_V1_MPS = 2.0
DEFAULT_V2_MPS = 0.0
DEFAULT_LENGTH_M = 1.0
DEFAULT_DT_S = 0.05
DEFAULT_STEPS_BEFORE = 4
DEFAULT_STEPS_AFTER = 4


def _finite_ssis(value, name, *, positive=False, nonnegative=False):
    """Same contract as ``ssislib.vacuum_validation._finite`` (import wiring)."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0 or nonnegative and value < 0:
        raise ValueError(f"{name} is out of range")
    return float(value)


def _load_flat(modname: str, path: Path):
    spec = spec_from_file_location(modname, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load SSIS vendor: {path}")
    module = module_from_spec(spec)
    sys.modules[modname] = module
    spec.loader.exec_module(module)
    return module


def _bind_ssis_package_imports() -> None:
    """Expose flat vendor files under the ``ssislib.*`` names the SSIS source imports.

    ``taut_string_reference.py`` is byte-identical to SSIS and still says
    ``from ssislib.collision_primitives import collide_spheres``. Collision
    primitives import math primitives, which import ``ssislib.load_vendored``
    and ``vacuum_validation._finite``. Flat FFSS vendors are not a package
    tree, so register those names before ``load_vendored``.
    """
    if "ssislib" not in sys.modules:
        pkg = types.ModuleType("ssislib")
        pkg.__path__ = []  # type: ignore[attr-defined]
        sys.modules["ssislib"] = pkg
    pkg = sys.modules["ssislib"]
    if not hasattr(pkg, "load_vendored"):
        pkg.load_vendored = load_cli_args().load_vendored  # type: ignore[attr-defined]

    vv_name = "ssislib.vacuum_validation"
    if vv_name not in sys.modules:
        vv = types.ModuleType(vv_name)
        vv._finite = _finite_ssis  # type: ignore[attr-defined]
        sys.modules[vv_name] = vv

    math_name = "ssislib.math_primitives"
    existing_math = sys.modules.get(math_name)
    # Belt-launcher stills may register a stub with only one helper.
    if existing_math is None or not hasattr(existing_math, "normalized_pair"):
        sys.modules.pop(math_name, None)
        _load_flat(math_name, ROOT / "vendor/ssis_math_primitives.py")

    coll_name = "ssislib.collision_primitives"
    if coll_name not in sys.modules:
        _load_flat(coll_name, ROOT / "vendor/ssis_collision_primitives.py")


def _ssis():
    _bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_taut_string",
        ROOT / "vendor/ssis_taut_string_reference.py",
    )


def _momentum(m1: float, v1: float, m2: float, v2: float) -> float:
    return m1 * v1 + m2 * v2


def _kinetic(m1: float, v1: float, m2: float, v2: float) -> float:
    return 0.5 * m1 * v1 * v1 + 0.5 * m2 * v2 * v2


def simulate_taut_string(
    *,
    mass1_kg: float = DEFAULT_MASS1_KG,
    mass2_kg: float = DEFAULT_MASS2_KG,
    v1_mps: float = DEFAULT_V1_MPS,
    v2_mps: float = DEFAULT_V2_MPS,
    length_m: float = DEFAULT_LENGTH_M,
    dt_s: float = DEFAULT_DT_S,
    steps_before: int = DEFAULT_STEPS_BEFORE,
    steps_after: int = DEFAULT_STEPS_AFTER,
    sample_count: int = 5,
) -> dict[str, Any]:
    """Accept the taut-instant impulse on a discrete slack–taut–slack path.

    Observations sit on existing step indices only. The impulse is applied at
    ``taut_index``; heights do not jump. After an elastic impulse the balls
    approach, so later samples are slack.
    """
    m1 = validate_finite(mass1_kg, "mass1_kg", positive=True)
    m2 = validate_finite(mass2_kg, "mass2_kg", positive=True)
    v1 = validate_finite(v1_mps, "v1_mps")
    v2 = validate_finite(v2_mps, "v2_mps")
    length = validate_finite(length_m, "length_m", positive=True)
    dt = validate_finite(dt_s, "dt_s", positive=True)
    n_before = validate_positive_int(steps_before, "steps_before")
    n_after = validate_positive_int(steps_after, "steps_after")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    if v1 <= v2:
        raise ValueError("balls must be separating along the string (v1 > v2)")

    ref = _ssis()
    elastic = ref.taut_impulse_elastic(v1, v2, mass1=m1, mass2=m2)
    via = ref.taut_impulse_via_collision(v1, v2, mass1=m1, mass2=m2)
    u1 = via["u1"]
    u2 = via["u2"]

    rel_speed = v1 - v2
    gap0 = rel_speed * dt * n_before
    y2_0 = 0.0
    y1_0 = length - gap0
    taut_index = n_before
    n_steps = n_before + n_after

    path: list[dict[str, Any]] = []
    y1 = y1_0
    y2 = y2_0
    vel1 = v1
    vel2 = v2
    for step in range(n_steps + 1):
        if step > 0:
            y1 = y1 + vel1 * dt
            y2 = y2 + vel2 * dt
        if step == taut_index:
            y1 = y2 + length
            vel1 = u1
            vel2 = u2
        separation = y1 - y2
        slack = separation < length - 1e-15
        path.append({
            "step": step,
            "time_s": step * dt,
            "y1_m": y1,
            "y2_m": y2,
            "v1_mps": vel1,
            "v2_mps": vel2,
            "separation_m": separation,
            "slack": slack,
            "taut": abs(separation - length) <= 1e-12,
            "momentum_kg_mps": _momentum(m1, vel1, m2, vel2),
            "kinetic_energy_j": _kinetic(m1, vel1, m2, vel2),
            "com_velocity_mps": ref.center_of_mass_velocity(
                vel1, vel2, mass1=m1, mass2=m2
            ),
        })

    before = {
        "y1_m": path[taut_index]["y1_m"],
        "y2_m": path[taut_index]["y2_m"],
        "v1_mps": v1,
        "v2_mps": v2,
        "momentum_kg_mps": _momentum(m1, v1, m2, v2),
        "kinetic_energy_j": _kinetic(m1, v1, m2, v2),
        "com_velocity_mps": ref.center_of_mass_velocity(v1, v2, mass1=m1, mass2=m2),
        "separation_m": length,
        "slack": False,
    }
    after = {
        "y1_m": path[taut_index]["y1_m"],
        "y2_m": path[taut_index]["y2_m"],
        "v1_mps": u1,
        "v2_mps": u2,
        "momentum_kg_mps": _momentum(m1, u1, m2, u2),
        "kinetic_energy_j": _kinetic(m1, u1, m2, u2),
        "com_velocity_mps": ref.center_of_mass_velocity(u1, u2, mass1=m1, mass2=m2),
        "separation_m": length,
        "slack": False,
    }
    post = path[taut_index + 1]
    slack_after = bool(ref.string_slacks_after(u1, u2) and post["slack"])

    v_cm = before["com_velocity_mps"]
    inelastic_ke = 0.5 * (m1 + m2) * v_cm * v_cm
    picks = sorted(sample_indices(n_steps, n_obs))
    samples = [path[i] for i in picks]

    exam_u1 = -0.5 * v1 if (m1 == 1.0 and m2 == 3.0 and v2 == 0.0) else None
    exam_u2 = 0.5 * v1 if exam_u1 is not None else None

    return {
        "mass1_kg": m1,
        "mass2_kg": m2,
        "v1_mps": v1,
        "v2_mps": v2,
        "length_m": length,
        "dt_s": dt,
        "steps_before": n_before,
        "steps_after": n_after,
        "n_steps": n_steps,
        "taut_index": taut_index,
        "u1_mps": u1,
        "u2_mps": u2,
        "elastic": elastic,
        "via_collision": via,
        "before": before,
        "after": after,
        "path": path,
        "samples": samples,
        "u1_error": abs(u1 - elastic["u1"]),
        "u2_error": abs(u2 - elastic["u2"]),
        "momentum_error": abs(after["momentum_kg_mps"] - before["momentum_kg_mps"]),
        "kinetic_energy_error": abs(
            after["kinetic_energy_j"] - before["kinetic_energy_j"]
        ),
        "com_error": abs(after["com_velocity_mps"] - before["com_velocity_mps"]),
        "exam_u1_error": abs(u1 - exam_u1) if exam_u1 is not None else 0.0,
        "exam_u2_error": abs(u2 - exam_u2) if exam_u2 is not None else 0.0,
        "slack_after": slack_after,
        "inelastic_u_mps": v_cm,
        "inelastic_kinetic_energy_j": inelastic_ke,
        "inelastic_ke_loss_j": before["kinetic_energy_j"] - inelastic_ke,
        "impulse": via["impulse"],
    }


def _ball_spatial(
    *,
    title: str,
    y1: float,
    y2: float,
    v1: float,
    v2: float,
    length: float,
) -> dict[str, Any]:
    """Still two-ball heights with velocity stems (no tween)."""
    scale = 0.15
    return {
        "title": title,
        "x_title": "球（上=0, 下=1）",
        "y_title": "高さ / m",
        "anchors": {
            "上": (0.0, y1),
            "下": (1.0, y2),
            "糸長": (0.5, length),
        },
        "elements": [
            {
                "type": "polyline",
                "name": "糸",
                "points": [(0.0, y1), (1.0, y2)],
            },
            {
                "type": "polyline",
                "name": "上球の速度",
                "points": [(0.0, y1), (0.0, y1 + scale * v1)],
            },
            {
                "type": "polyline",
                "name": "下球の速度",
                "points": [(1.0, y2), (1.0, y2 + scale * v2)],
            },
        ],
    }


def before_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still heights and velocities just before the taut impulse."""
    data = res if res is not None else simulate_taut_string(sample_count=0)
    before = data["before"]
    return _ball_spatial(
        title="ピンと張る直前",
        y1=before["y1_m"],
        y2=before["y2_m"],
        v1=before["v1_mps"],
        v2=before["v2_mps"],
        length=data["length_m"],
    )


def after_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still heights and velocities just after the taut impulse."""
    data = res if res is not None else simulate_taut_string(sample_count=0)
    after = data["after"]
    return _ball_spatial(
        title="弾性撃力の直後",
        y1=after["y1_m"],
        y2=after["y2_m"],
        v1=after["v1_mps"],
        v2=after["v2_mps"],
        length=data["length_m"],
    )
