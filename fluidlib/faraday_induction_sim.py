"""Discrete Faraday induction acceptance (still samples, no field solver).

Samples flux or generator angle on a fixed grid, compares a documented
finite-difference dΦ/dt with the vendored SSIS analytic emf, and records
still-magnet, motional-bar and generator residuals. Closed forms come from
``faraday_induction_reference`` (exact blob pin). ``mutual_inductance_sim``
is coupled LC RK4 and is not this demo. Standard library only; no animation.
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
VENDOR_PATH = ROOT / "vendor/ssis_faraday_induction_reference.py"
MAXWELL_VENDOR_PATH = ROOT / "vendor/ssis_maxwell_vacuum_reference.py"

# Documented model values. Video B, L, N are infographic labels; A, ω and
# the 2.20 m/s bar speed are FFSS demonstration choices, not lab measurements.
DEFAULT_B_TESLA = 0.5
DEFAULT_AREA_M2 = 0.04
DEFAULT_OMEGA_RAD_S = 2.0 * math.pi
DEFAULT_DT_S = 1e-3
DEFAULT_GENERATOR_STEPS = 1000
DEFAULT_FD_TOL_V = 5e-5
DEFAULT_THETA_SAMPLES = 7
DEFAULT_BAR_SPEED_MPS = 2.20
DEFAULT_BAR_DT_S = 0.05
DEFAULT_BAR_STEPS = 8
PANEL_THETA_DEG = 40.0
PANEL_FLUX_OVER_BA = 0.76
PANEL_GENERATOR_OMEGA_T_DEG = 72.0
PANEL_GENERATOR_EPS_OVER_MAX = 0.95
DISPLAY_FLUX_TOL = 0.01
DISPLAY_GENERATOR_TOL = 0.01


def _finite_ssis(value, name, *, positive=False, nonnegative=False):
    """Same contract as ``ssislib.vacuum_validation._finite`` (import wiring)."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0 or nonnegative and value < 0:
        raise ValueError(f"{name} is out of range")
    return float(value)


def _bind_ssis_package_imports() -> None:
    """Expose flat vendor files under the ``ssislib.*`` names the SSIS source imports.

    The vendored Faraday blob is byte-identical to SSIS and still says
    ``from ssislib.maxwell_vacuum_reference import MU_0`` /
    ``from ssislib.vacuum_validation import _finite``. Flat FFSS vendors are
    not a package tree, so register those names before ``load_vendored``.
    The full ``vacuum_validation`` force-field module is not a Faraday closed
    form; only the ``_finite`` contract is bound, matching other SSIS vendors.
    """
    if "ssislib" not in sys.modules:
        pkg = types.ModuleType("ssislib")
        pkg.__path__ = []  # type: ignore[attr-defined]
        sys.modules["ssislib"] = pkg

    maxwell_name = "ssislib.maxwell_vacuum_reference"
    if maxwell_name not in sys.modules:
        existing = sys.modules.get("ffss_ssis_maxwell_vacuum")
        if existing is not None:
            sys.modules[maxwell_name] = existing
        else:
            spec = spec_from_file_location(maxwell_name, MAXWELL_VENDOR_PATH)
            if spec is None or spec.loader is None:
                raise ImportError(f"cannot load Maxwell vendor: {MAXWELL_VENDOR_PATH}")
            module = module_from_spec(spec)
            sys.modules[maxwell_name] = module
            spec.loader.exec_module(module)

    vv_name = "ssislib.vacuum_validation"
    if vv_name not in sys.modules:
        vv = types.ModuleType(vv_name)
        vv._finite = _finite_ssis  # type: ignore[attr-defined]
        sys.modules[vv_name] = vv


def _ssis():
    _bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_faraday_induction",
        VENDOR_PATH,
    )


def simulate_faraday_induction(
    *,
    b_tesla: float = DEFAULT_B_TESLA,
    area_m2: float = DEFAULT_AREA_M2,
    omega_rad_s: float = DEFAULT_OMEGA_RAD_S,
    dt_s: float = DEFAULT_DT_S,
    generator_steps: int = DEFAULT_GENERATOR_STEPS,
    n_turns: float | None = None,
    bar_speed_mps: float = DEFAULT_BAR_SPEED_MPS,
    bar_dt_s: float = DEFAULT_BAR_DT_S,
    bar_steps: int = DEFAULT_BAR_STEPS,
    length_m: float | None = None,
    sample_count: int = 5,
    theta_samples: int = DEFAULT_THETA_SAMPLES,
) -> dict[str, Any]:
    """Accept Faraday stills on a fixed sample grid."""
    ref = _ssis()
    b = validate_finite(b_tesla, "b_tesla")
    area = validate_finite(area_m2, "area_m2", positive=True)
    omega = validate_finite(omega_rad_s, "omega_rad_s", positive=True)
    dt = validate_finite(dt_s, "dt_s", positive=True)
    n_steps = validate_positive_int(generator_steps, "generator_steps")
    if n_steps < 2:
        raise ValueError("generator_steps must be at least 2")
    n = validate_finite(
        ref.VIDEO_N_TURNS if n_turns is None else n_turns, "n_turns", positive=True
    )
    speed = validate_finite(bar_speed_mps, "bar_speed_mps")
    bar_dt = validate_finite(bar_dt_s, "bar_dt_s", positive=True)
    n_bar = validate_positive_int(bar_steps, "bar_steps")
    length = validate_finite(
        ref.VIDEO_LENGTH_M if length_m is None else length_m, "length_m", positive=True
    )
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    n_theta = validate_positive_int(theta_samples, "theta_samples")
    if n_theta < 2:
        raise ValueError("theta_samples must be at least 2")

    ba = b * area
    theta_grid = []
    for i in range(n_theta):
        theta_deg = 180.0 * i / (n_theta - 1)
        theta = math.radians(theta_deg)
        flux = float(ref.uniform_flux(b, area, theta))
        theta_grid.append({
            "theta_deg": theta_deg,
            "theta_rad": theta,
            "flux_wb": flux,
            "flux_over_ba": flux / ba if ba != 0.0 else 0.0,
        })

    panel_theta = math.radians(PANEL_THETA_DEG)
    panel_flux = float(ref.uniform_flux(b, area, panel_theta))
    panel_flux_over_ba = panel_flux / ba if ba != 0.0 else 0.0

    still_flux = float(ref.uniform_flux(b, area, 0.0))
    still_dphi_dt = 0.0
    still_emf = float(ref.faraday_emf(n, still_dphi_dt))

    path = []
    fd_errors = []
    generator_errors = []
    for step in range(n_steps + 1):
        t = step * dt
        flux = float(ref.generator_flux(b, area, omega, t))
        analytic = float(ref.ac_generator_emf(n, b, area, omega, t))
        path.append({
            "step": step,
            "time_s": t,
            "omega_t_rad": omega * t,
            "flux_wb": flux,
            "analytic_emf_v": analytic,
        })
    for step in range(1, n_steps):
        dphi_dt = (path[step + 1]["flux_wb"] - path[step - 1]["flux_wb"]) / (2.0 * dt)
        fd_emf = float(ref.faraday_emf(n, dphi_dt))
        analytic = path[step]["analytic_emf_v"]
        err = abs(fd_emf - analytic)
        fd_errors.append(err)
        generator_errors.append(abs(analytic - float(ref.ac_generator_emf(
            n, b, area, omega, path[step]["time_s"]
        ))))
        path[step]["fd_dphi_dt"] = dphi_dt
        path[step]["fd_emf_v"] = fd_emf
        path[step]["fd_error_v"] = err
        path[step]["lenz_sign"] = int(ref.lenz_emf_sign(dphi_dt))

    picks = sorted(sample_indices(n_steps, n_obs))
    samples = [path[i] for i in picks]

    bar_path = []
    bar_speed_errors = []
    bar_emf_errors = []
    x = 0.0
    for step in range(n_bar + 1):
        t = step * bar_dt
        if step > 0:
            x = x + speed * bar_dt
        bar_path.append({"step": step, "time_s": t, "x_m": x})
    for step in range(1, n_bar + 1):
        dx = bar_path[step]["x_m"] - bar_path[step - 1]["x_m"]
        v_disc = dx / bar_dt
        emf_disc = float(ref.motional_emf(b, length, v_disc))
        emf_closed = float(ref.motional_emf(b, length, speed))
        bar_speed_errors.append(abs(v_disc - speed))
        bar_emf_errors.append(abs(emf_disc - emf_closed))
        bar_path[step]["v_disc_mps"] = v_disc
        bar_path[step]["emf_v"] = emf_disc

    omega_t = math.radians(PANEL_GENERATOR_OMEGA_T_DEG)
    t_panel = omega_t / omega
    eps_panel = float(ref.ac_generator_emf(n, b, area, omega, t_panel))
    eps_max = abs(n * b * area * omega)
    eps_over_max = eps_panel / eps_max if eps_max != 0.0 else 0.0

    # Model solenoid values for L = μ₀ N² A / ℓ; not printed on the short.
    solenoid_area = 1.0e-4
    solenoid_length = 0.10
    inductance = float(ref.solenoid_inductance(n, solenoid_area, solenoid_length))
    di_dt = 2.0
    self_emf = float(ref.inductor_emf(inductance, di_dt))

    rising_lenz = int(ref.lenz_emf_sign(1.0))
    falling_lenz = int(ref.lenz_emf_sign(-1.0))
    still_lenz = int(ref.lenz_emf_sign(0.0))

    max_fd_error = max(fd_errors) if fd_errors else 0.0
    example_motional = float(ref.motional_emf(b, length, speed))

    return {
        "b_tesla": b,
        "area_m2": area,
        "omega_rad_s": omega,
        "dt_s": dt,
        "generator_steps": n_steps,
        "n_turns": n,
        "length_m": length,
        "bar_speed_mps": speed,
        "bar_dt_s": bar_dt,
        "bar_steps": n_bar,
        "fd_tolerance_v": DEFAULT_FD_TOL_V,
        "theta_grid": theta_grid,
        "panel_theta_deg": PANEL_THETA_DEG,
        "panel_flux_wb": panel_flux,
        "panel_flux_over_ba": panel_flux_over_ba,
        "panel_flux_display_error": abs(panel_flux_over_ba - PANEL_FLUX_OVER_BA),
        "still_flux_wb": still_flux,
        "still_emf_v": still_emf,
        "still_lenz_sign": still_lenz,
        "rising_lenz_sign": rising_lenz,
        "falling_lenz_sign": falling_lenz,
        "path": path,
        "samples": samples,
        "max_fd_emf_error_v": max_fd_error,
        "max_generator_sample_error_v": max(generator_errors) if generator_errors else 0.0,
        "fd_accepted": max_fd_error <= DEFAULT_FD_TOL_V,
        "bar_path": bar_path,
        "max_bar_speed_error_mps": max(bar_speed_errors) if bar_speed_errors else 0.0,
        "max_bar_emf_error_v": max(bar_emf_errors) if bar_emf_errors else 0.0,
        "motional_example_v": example_motional,
        "motional_example_display": 0.22,
        "panel_generator_omega_t_deg": PANEL_GENERATOR_OMEGA_T_DEG,
        "panel_generator_emf_v": eps_panel,
        "panel_generator_eps_max_v": eps_max,
        "panel_generator_eps_over_max": eps_over_max,
        "panel_generator_display_error": abs(
            eps_over_max - PANEL_GENERATOR_EPS_OVER_MAX
        ),
        "solenoid_area_m2": solenoid_area,
        "solenoid_length_m": solenoid_length,
        "inductance_h": inductance,
        "self_di_dt_a_s": di_dt,
        "self_emf_v": self_emf,
        "ssis_source": str(getattr(ref, "__file__", "")),
        "video_b_tesla": float(ref.VIDEO_B_TESLA),
        "video_length_m": float(ref.VIDEO_LENGTH_M),
        "video_n_turns": float(ref.VIDEO_N_TURNS),
        "mu0": float(ref.MU_0) if hasattr(ref, "MU_0") else float(
            sys.modules["ssislib.maxwell_vacuum_reference"].MU_0
        ),
    }


def flux_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of sampled flux versus generator angle."""
    data = res if res is not None else simulate_faraday_induction(sample_count=0)
    points = [
        (row["omega_t_rad"], row["flux_wb"])
        for row in data["path"][:: max(1, data["generator_steps"] // 40)]
    ]
    if points[-1] != (data["path"][-1]["omega_t_rad"], data["path"][-1]["flux_wb"]):
        points.append((data["path"][-1]["omega_t_rad"], data["path"][-1]["flux_wb"]))
    return {
        "title": "発電機の磁束と角度",
        "x_title": "ωt / rad",
        "y_title": "Φ / Wb",
        "anchors": {
            "始点": points[0],
            "終点": points[-1],
        },
        "elements": [
            {"type": "polyline", "name": "generator flux", "points": points},
        ],
    }


def bar_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of the motional-bar position on the discrete grid."""
    data = res if res is not None else simulate_faraday_induction(sample_count=0)
    points = [(row["time_s"], row["x_m"]) for row in data["bar_path"]]
    return {
        "title": "動く棒の位置",
        "x_title": "t / s",
        "y_title": "x / m",
        "anchors": {
            "始点": points[0],
            "終点": points[-1],
        },
        "elements": [
            {"type": "polyline", "name": "bar x", "points": points},
        ],
    }
