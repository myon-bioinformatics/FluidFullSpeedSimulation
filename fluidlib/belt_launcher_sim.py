"""Discrete belt-launcher conservation and delay acceptance (still, no animation).

A motor-driven belt of spring shooters draws from a finite inclined magazine.
Closed-form belt speed, shot period, jam gate and occupancy come from the
vendored SSIS ``belt_launcher_reference`` (exact blob pin). One-shot
energy/range reuse ``spring_launch_verlet`` against SSIS ``analytic_launch``.
Ticks stay on the existing sample grid — no interpolation, GIF series or
rewind animation. Standard library only.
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
from .spring_launch_verlet import simulate_spring_launch

ROOT = Path(__file__).resolve().parents[1]
VENDOR_PATH = ROOT / "vendor/ssis_belt_launcher_reference.py"
SPRING_VENDOR_PATH = ROOT / "vendor/ssis_spring_launch_reference.py"

# Demonstration defaults. SSIS model pitch/radius; magazine is the finite
# hopper visible on the short, not an infinite belt.
DEFAULT_MAGAZINE = 12
DEFAULT_OMEGA_RAD_S = 2.0
DEFAULT_FEED_ANGLE_DEG = 32.0
DEFAULT_MAX_FEED_ANGLE_DEG = 40.0
DEFAULT_DT_S = 0.1
DEFAULT_HOLD_AFTER_EMPTY_S = 2.0
DEFAULT_THETA_DEG = 20.0
CLAIMED_INFINITE_EXTRA = 8
JAM_FEED_ANGLE_DEG = 55.0


def _finite_ssis(value, name, *, positive=False, nonnegative=False):
    """Same contract as ``ssislib.vacuum_validation._finite`` (import wiring)."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0 or nonnegative and value < 0:
        raise ValueError(f"{name} is out of range")
    return float(value)


def _quadratic_largest_nonneg_root(a: float, b: float, c: float) -> float:
    """Same identity as ``ssislib.math_primitives.quadratic_largest_nonneg_root``."""
    a = _finite_ssis(a, "a", positive=True)
    b = _finite_ssis(b, "b")
    c = _finite_ssis(c, "c")
    if c > 0.0:
        raise ValueError("c must be <= 0")
    if c == 0.0:
        return max(0.0, -b / a)
    disc = math.sqrt(max(0.0, b * b - 4.0 * a * c))
    if b >= 0.0:
        return (-2.0 * c) / (b + disc)
    return (-b + disc) / (2.0 * a)


def _load_vendor_as(module_name: str, path: Path):
    existing = sys.modules.get(module_name)
    if existing is not None:
        origin = getattr(existing, "__file__", None)
        if origin is not None and Path(origin).resolve() == path.resolve():
            return existing
    spec = spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load vendor: {path}")
    module = module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _bind_ssis_package_imports() -> None:
    """Expose flat vendor files under the ``ssislib.*`` names the SSIS source imports.

    The vendored ``belt_launcher_reference.py`` blob is byte-identical to SSIS
    and still says ``from ssislib.spring_launch_reference …`` /
    ``from ssislib.vacuum_validation import _finite``. Spring launch itself
    imports ``quadratic_largest_nonneg_root``. Flat FFSS vendors are not a
    package tree, so register those names before ``load_vendored``.
    """
    if "ssislib" not in sys.modules:
        pkg = types.ModuleType("ssislib")
        pkg.__path__ = []  # type: ignore[attr-defined]
        sys.modules["ssislib"] = pkg

    vv_name = "ssislib.vacuum_validation"
    if vv_name not in sys.modules:
        vv = types.ModuleType(vv_name)
        vv._finite = _finite_ssis  # type: ignore[attr-defined]
        sys.modules[vv_name] = vv

    mp_name = "ssislib.math_primitives"
    if mp_name not in sys.modules:
        mp = types.ModuleType(mp_name)
        mp.quadratic_largest_nonneg_root = (  # type: ignore[attr-defined]
            _quadratic_largest_nonneg_root
        )
        sys.modules[mp_name] = mp

    spring_name = "ssislib.spring_launch_reference"
    if spring_name not in sys.modules:
        existing = sys.modules.get("ffss_ssis_spring_launch")
        if existing is not None:
            sys.modules[spring_name] = existing
        else:
            module = _load_vendor_as(spring_name, SPRING_VENDOR_PATH)
            sys.modules["ffss_ssis_spring_launch"] = module


def _ssis():
    _bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_belt_launcher",
        VENDOR_PATH,
    )


def _period_divides_dt(period_s: float, dt_s: float) -> bool:
    ratio = period_s / dt_s
    return abs(ratio - round(ratio)) <= 1e-9 * max(1.0, abs(ratio))


def simulate_belt_launcher(
    *,
    magazine: int = DEFAULT_MAGAZINE,
    omega_rad_s: float = DEFAULT_OMEGA_RAD_S,
    pitch_m: float | None = None,
    sprocket_radius_m: float | None = None,
    feed_angle_deg: float = DEFAULT_FEED_ANGLE_DEG,
    max_feed_angle_deg: float = DEFAULT_MAX_FEED_ANGLE_DEG,
    dt_s: float = DEFAULT_DT_S,
    hold_after_empty_s: float = DEFAULT_HOLD_AFTER_EMPTY_S,
    sample_count: int = 8,
    theta_deg: float = DEFAULT_THETA_DEG,
    t0_s: float = 0.0,
    run_jam_case: bool = True,
) -> dict[str, Any]:
    """Tick a finite magazine on the existing sample grid and accept conservation."""
    ref = _ssis()
    mag = validate_positive_int(magazine, "magazine")
    omega = validate_finite(omega_rad_s, "omega_rad_s", positive=True)
    pitch = validate_finite(
        ref.DEFAULT_PITCH_M if pitch_m is None else pitch_m, "pitch_m", positive=True
    )
    radius = validate_finite(
        ref.DEFAULT_SPROCKET_RADIUS_M if sprocket_radius_m is None else sprocket_radius_m,
        "sprocket_radius_m",
        positive=True,
    )
    feed = validate_finite(feed_angle_deg, "feed_angle_deg", nonnegative=True)
    jam_gate = validate_finite(
        max_feed_angle_deg, "max_feed_angle_deg", nonnegative=True
    )
    dt = validate_finite(dt_s, "dt_s", positive=True)
    hold = validate_finite(hold_after_empty_s, "hold_after_empty_s", nonnegative=True)
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    theta = validate_finite(theta_deg, "theta_deg", positive=True)
    if theta >= 90.0:
        raise ValueError("theta_deg must be strictly between 0 and 90")
    t0 = validate_finite(t0_s, "t0_s", nonnegative=True)
    if type(run_jam_case) is not bool:
        raise ValueError("run_jam_case must be boolean")

    speed = float(ref.belt_speed_mps(omega, sprocket_radius_m=radius))
    period = float(ref.shot_period_s(speed, pitch_m=pitch))
    rof = float(ref.rate_of_fire_hz(speed, pitch_m=pitch))
    if abs(rof - (1.0 / period)) > 1e-12:
        raise ValueError("rate_of_fire_hz must equal 1 / shot_period_s")
    if not _period_divides_dt(period, dt):
        raise ValueError("dt_s must divide shot period so shots land on existing ticks")
    jammed = bool(
        ref.feed_jam(feed_angle_deg=feed, max_feed_angle_deg=jam_gate)
    )
    empty_t = float(ref.empty_time_s(mag, period, t0))
    duration = empty_t + hold
    n_steps = int(round((duration - 0.0) / dt))
    if n_steps < 2:
        raise ValueError("duration must cover at least two ticks")
    # Keep the last tick on or after empty_time + hold.
    if n_steps * dt + 1e-15 < duration:
        n_steps += 1

    shot_times = [
        float(ref.shot_time_s(i, t0_s=t0, period_s=period)) for i in range(mag)
    ]
    delay_residuals = [
        abs((shot_times[i + 1] - shot_times[i]) - period)
        for i in range(len(shot_times) - 1)
    ]
    max_delay_residual = max(delay_residuals) if delay_residuals else 0.0

    def _tick_row(step: int, *, jam_flag: bool) -> dict[str, Any]:
        t = step * dt
        state = ref.belt_cycle_state(
            t,
            omega_rad_s=omega,
            magazine=mag,
            pitch_m=pitch,
            sprocket_radius_m=radius,
            t0_s=t0,
        )
        if jam_flag:
            fired = 0
            remaining = mag
            jammed_n = 0
            unfired = mag
        else:
            fired = int(state["shots_fired"])
            remaining = int(state["remaining"])
            jammed_n = 0
            unfired = mag - fired
            if remaining != int(ref.remaining_loaded(fired, mag)):
                raise ValueError("remaining_loaded disagrees with belt_cycle_state")
        conservation_error = abs((fired + remaining + jammed_n) - mag)
        travel = float(state["belt_travel_m"])
        return {
            "step": step,
            "t_s": t,
            "belt_position_m": travel,
            "fired": fired,
            "remaining": remaining,
            "jammed": jammed_n,
            "unfired": unfired,
            "magazine": mag,
            "conservation_error": conservation_error,
            "shot_index": fired - 1 if fired else -1,
        }

    path = [_tick_row(step, jam_flag=jammed) for step in range(n_steps + 1)]
    picks = sorted(sample_indices(n_steps, n_obs))
    samples = [path[i] for i in picks]

    max_conservation_error = max(row["conservation_error"] for row in path)
    fired_final = path[-1]["fired"]
    remaining_final = path[-1]["remaining"]
    jammed_final = path[-1]["jammed"]
    extra_after_empty = 0
    empty_step = int(round(empty_t / dt))
    if 0 <= empty_step < len(path):
        fired_at_empty = path[empty_step]["fired"]
        extra_after_empty = fired_final - fired_at_empty

    fire_ticks: list[int] = []
    if not jammed:
        for k in range(1, mag + 1):
            hit = next((row["step"] for row in path if row["fired"] >= k), None)
            if hit is None:
                break
            fire_ticks.append(hit)
        tick_delays = [
            abs((fire_ticks[i + 1] - fire_ticks[i]) * dt - period)
            for i in range(len(fire_ticks) - 1)
        ]
        max_tick_delay_residual = max(tick_delays) if tick_delays else 0.0
    else:
        max_tick_delay_residual = 0.0

    jam_path = None
    jam_fired_final = None
    jam_remaining_final = None
    jam_conservation_error = 0
    if run_jam_case:
        jam_flag = bool(
            ref.feed_jam(
                feed_angle_deg=JAM_FEED_ANGLE_DEG,
                max_feed_angle_deg=jam_gate,
            )
        )
        if not jam_flag:
            raise ValueError("jam demonstration angle must trip feed_jam")
        jam_path = [_tick_row(step, jam_flag=True) for step in range(n_steps + 1)]
        jam_fired_final = jam_path[-1]["fired"]
        jam_remaining_final = jam_path[-1]["remaining"]
        jam_conservation_error = max(row["conservation_error"] for row in jam_path)

    closed = ref.one_shot_launch(theta)
    verlet = simulate_spring_launch(theta)
    one_shot = {
        "theta_deg": theta,
        "closed_e0_j": float(closed["e0_j"]),
        "closed_v0_mps": float(closed["v0_mps"]),
        "closed_range_m": float(closed["range_m"]),
        "verlet_e0_j": float(verlet["e0_j"]),
        "verlet_v0_mps": float(verlet["v0_mps"]),
        "verlet_range_m": float(verlet["range_m"]),
        "verlet_max_rel_energy_err": float(verlet["max_rel_energy_err"]),
        "range_error_m": abs(float(closed["range_m"]) - float(verlet["range_m"])),
    }

    claimed_infinite_fired = mag + CLAIMED_INFINITE_EXTRA
    infinite_falsified = (not jammed) and fired_final == mag and remaining_final == 0
    infinite_falsified = infinite_falsified and fired_final < claimed_infinite_fired
    infinite_falsified = infinite_falsified and extra_after_empty == 0

    return {
        "magazine": mag,
        "omega_rad_s": omega,
        "pitch_m": pitch,
        "sprocket_radius_m": radius,
        "feed_angle_deg": feed,
        "max_feed_angle_deg": jam_gate,
        "jammed": jammed,
        "dt_s": dt,
        "steps": n_steps,
        "t0_s": t0,
        "belt_speed_mps": speed,
        "shot_period_s": period,
        "rate_of_fire_hz": rof,
        "empty_time_s": empty_t,
        "shot_times_s": shot_times,
        "max_delay_residual_s": max_delay_residual,
        "max_tick_delay_residual_s": max_tick_delay_residual,
        "max_conservation_error": max_conservation_error,
        "fired_final": fired_final,
        "remaining_final": remaining_final,
        "jammed_final": jammed_final,
        "extra_shots_after_empty": extra_after_empty,
        "claimed_infinite_fired": claimed_infinite_fired,
        "infinite_falsified": infinite_falsified,
        "path": path,
        "samples": samples,
        "jam_path": jam_path,
        "jam_fired_final": jam_fired_final,
        "jam_remaining_final": jam_remaining_final,
        "jam_conservation_error": jam_conservation_error,
        "one_shot": one_shot,
        "ssis_source": str(getattr(ref, "__file__", "")),
        "used_adapter": False,
    }


def remaining_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still step polyline: remaining magazine vs time on the discrete grid."""
    data = res if res is not None else simulate_belt_launcher(sample_count=0)
    path = data["path"]
    if len(path) < 2:
        raise ValueError("path needs at least two ticks")
    points = [(row["t_s"], float(row["remaining"])) for row in path]
    empty_t = data["empty_time_s"]
    return {
        "title": "残弾と時刻（有限マガジン）",
        "x_title": "t / s",
        "y_title": "remaining",
        "anchors": {
            "初弾": (path[0]["t_s"], float(path[0]["remaining"])),
            "空": (empty_t, 0.0),
        },
        "elements": [
            {"type": "polyline", "name": "remaining", "points": points},
        ],
    }


def belt_shot_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline: belt position at each shot index."""
    data = res if res is not None else simulate_belt_launcher(sample_count=0)
    omega = data["omega_rad_s"]
    pitch = data["pitch_m"]
    radius = data["sprocket_radius_m"]
    t0 = data["t0_s"]
    ref = _ssis()
    points = []
    for i, t_shot in enumerate(data["shot_times_s"]):
        state = ref.belt_cycle_state(
            t_shot,
            omega_rad_s=omega,
            magazine=data["magazine"],
            pitch_m=pitch,
            sprocket_radius_m=radius,
            t0_s=t0,
        )
        points.append((float(i), float(state["belt_travel_m"])))
    if len(points) < 2:
        points = [(0.0, 0.0), (1.0, pitch)]
    return {
        "title": "ベルト位置と発射番号",
        "x_title": "shot index",
        "y_title": "belt position / m",
        "anchors": {
            "0": points[0],
            "最終": points[-1],
        },
        "elements": [
            {"type": "polyline", "name": "belt vs shot", "points": points},
        ],
    }
