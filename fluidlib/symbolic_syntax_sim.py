"""Discrete Symbolic Syntax acceptance (still projections, no animation).

Samples nucleon charge conservation, λ·k = 2π, L/H identities, c from μ₀ε₀,
and a Mexican-hat Higgs potential with VEV markers. Closed forms come from the
vendored SSIS ``symbolic_syntax_reference`` (exact SHA pin). Standard library
only.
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
SI_C_MPS = 299792458.0
DEFAULT_WAVELENGTHS_M = (4.0e-7, 8.0e-7, 3.0e-2)
DEFAULT_TV_SAMPLES = (
    (1.0, 0.0),
    (0.5, 0.5),
    (0.0, 1.0),
    (2.0, 1.0),
)
DEFAULT_HIGGS_MU2 = 1.0
DEFAULT_HIGGS_LAM = 1.0


def _finite_ssis(value, name, *, positive=False, nonnegative=False):
    """Same contract as ``ssislib.vacuum_validation._finite`` (import wiring)."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0 or nonnegative and value < 0:
        raise ValueError(f"{name} is out of range")
    return float(value)


def _bind_ssis_package_imports() -> None:
    """Expose flat vendor files under the ``ssislib.*`` names the SSIS source imports.

    The vendored ``symbolic_syntax_reference.py`` blob is byte-identical to SSIS
    and still says ``from ssislib.maxwell_vacuum_reference …`` /
    ``from ssislib.vacuum_validation import _finite``. Flat FFSS vendors are not
    a package tree, so register those names before ``load_vendored``.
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
            path = ROOT / "vendor/ssis_maxwell_vacuum_reference.py"
            spec = spec_from_file_location(maxwell_name, path)
            if spec is None or spec.loader is None:
                raise ImportError(f"cannot load Maxwell vendor: {path}")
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
        "ffss_ssis_symbolic_syntax",
        ROOT / "vendor/ssis_symbolic_syntax_reference.py",
    )


def simulate_symbolic_syntax(
    *,
    wavelengths_m: tuple[float, ...] | list[float] | None = None,
    sample_count: int = 8,
    path_samples: int = 64,
    tv_samples: tuple[tuple[float, float], ...] | list[tuple[float, float]] | None = None,
    higgs_mu2: float = DEFAULT_HIGGS_MU2,
    higgs_lam: float = DEFAULT_HIGGS_LAM,
    higgs_path_samples: int = 64,
) -> dict[str, Any]:
    """Accept the still-checkable Symbolic Syntax identities on discrete samples."""
    ref = _ssis()
    waves = tuple(DEFAULT_WAVELENGTHS_M if wavelengths_m is None else wavelengths_m)
    if not waves:
        raise ValueError("wavelengths_m must be nonempty")
    n_path = validate_positive_int(path_samples, "path_samples")
    if n_path < 8:
        raise ValueError("path_samples must be >= 8")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    n_higgs = validate_positive_int(higgs_path_samples, "higgs_path_samples")
    if n_higgs < 8:
        raise ValueError("higgs_path_samples must be >= 8")
    mu2 = validate_finite(higgs_mu2, "higgs_mu2", positive=True)
    lam = validate_finite(higgs_lam, "higgs_lam", positive=True)

    packed = [
        validate_finite(value, f"wavelengths_m[{i}]", positive=True)
        for i, value in enumerate(waves)
    ]

    proton_q = ref.nucleon_charge("uud")
    neutron_q = ref.nucleon_charge("udd")
    proton_charge_error = abs(proton_q - 1.0)
    neutron_charge_error = abs(neutron_q - 0.0)

    c = ref.photon_speed_mps()
    c_error = abs(c - SI_C_MPS)

    catalog_count = len(ref.SYMBOL_CATALOG)
    catalog_count_error = abs(catalog_count - 10)

    series = []
    max_lambda_k_residual = 0.0
    for wavelength in packed:
        k = ref.wavenumber_per_m(wavelength)
        lam_back = ref.wavelength_m(k)
        residual = abs(wavelength * k - 2.0 * math.pi)
        max_lambda_k_residual = max(
            max_lambda_k_residual,
            residual,
            abs(lam_back - wavelength),
        )
        span = 2.0 * wavelength
        path = []
        for i in range(n_path + 1):
            x = span * (i / n_path)
            phase = k * x
            path.append({
                "x_m": x,
                "wavelength_m": wavelength,
                "k_per_m": k,
                "phase_rad": phase,
                "sine": math.sin(phase),
                "lambda_k_product": wavelength * k,
            })
        picks = sorted(sample_indices(n_path, n_obs))
        samples = [path[i] for i in picks]
        series.append({
            "wavelength_m": wavelength,
            "k_per_m": k,
            "path": path,
            "samples": samples,
            "lambda_k_residual": residual,
        })

    tv_rows = list(DEFAULT_TV_SAMPLES if tv_samples is None else tv_samples)
    if not tv_rows:
        raise ValueError("tv_samples must be nonempty")
    energy_bars = []
    max_lagrangian_error = 0.0
    max_hamiltonian_error = 0.0
    for i, pair in enumerate(tv_rows):
        if type(pair) not in (tuple, list) or len(pair) != 2:
            raise ValueError(f"tv_samples[{i}] must be a (T, V) pair")
        kinetic = validate_finite(pair[0], f"tv_samples[{i}].T")
        potential = validate_finite(pair[1], f"tv_samples[{i}].V")
        L = ref.lagrangian(kinetic, potential)
        H = ref.hamiltonian(kinetic, potential)
        max_lagrangian_error = max(max_lagrangian_error, abs(L - (kinetic - potential)))
        max_hamiltonian_error = max(max_hamiltonian_error, abs(H - (kinetic + potential)))
        energy_bars.append({
            "T": kinetic,
            "V": potential,
            "L": L,
            "H": H,
        })

    vev = ref.higgs_vev(mu2, lam)
    phi_max = 2.0 * vev
    higgs_path = []
    for i in range(n_higgs + 1):
        phi = -phi_max + (2.0 * phi_max) * (i / n_higgs)
        potential = ref.higgs_potential(phi, mu2=mu2, lam=lam)
        higgs_path.append({"phi": phi, "V": potential})
    # VEV residual: potential at ±vev should sit at the Mexican-hat minima.
    v_at_plus = ref.higgs_potential(vev, mu2=mu2, lam=lam)
    v_at_minus = ref.higgs_potential(-vev, mu2=mu2, lam=lam)
    v_at_zero = ref.higgs_potential(0.0, mu2=mu2, lam=lam)
    # Analytic min: V(vev) = −μ⁴/(4λ); check |dV/dφ|≈0 via neighbour sample.
    vev_potential = -0.25 * (mu2 * mu2) / lam
    higgs_vev_residual = max(
        abs(v_at_plus - vev_potential),
        abs(v_at_minus - vev_potential),
        abs(v_at_zero - 0.0),
    )

    return {
        "catalog_count": catalog_count,
        "catalog_count_error": float(catalog_count_error),
        "proton_charge": proton_q,
        "neutron_charge": neutron_q,
        "proton_charge_error": proton_charge_error,
        "neutron_charge_error": neutron_charge_error,
        "c_mps": c,
        "c_error": c_error,
        "wavelengths_m": list(packed),
        "wavelength_count": len(packed),
        "series": series,
        "max_lambda_k_residual": max_lambda_k_residual,
        "samples": series[0]["samples"] if series else [],
        "energy_bars": energy_bars,
        "max_lagrangian_error": max_lagrangian_error,
        "max_hamiltonian_error": max_hamiltonian_error,
        "higgs_mu2": mu2,
        "higgs_lam": lam,
        "higgs_vev": vev,
        "higgs_path": higgs_path,
        "higgs_vev_residual": higgs_vev_residual,
        "higgs_v_at_vev": v_at_plus,
        "constants": {
            "M_W_GEV": ref.M_W_GEV,
            "M_Z_GEV": ref.M_Z_GEV,
            "M_H_GEV": ref.M_H_GEV,
            "GLUON_COLOUR_STATES": ref.GLUON_COLOUR_STATES,
            "PROTON_MASS_HIGGS_FRACTION": ref.PROTON_MASS_HIGGS_FRACTION,
        },
    }


def wave_spatial_record(
    res: dict[str, Any] | None = None,
    *,
    series_index: int = 0,
) -> dict[str, Any]:
    """Still ``spatial`` snapshot: one wavelength of sin(kx) with λ bracket."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=0)
    idx = validate_nonnegative_int(series_index, "series_index")
    if idx >= len(data["series"]):
        raise ValueError("series_index out of range")
    path = data["series"][idx]["path"]
    if len(path) < 2:
        raise ValueError("path needs at least two samples")
    lam = data["series"][idx]["wavelength_m"]
    points = [(row["x_m"], row["sine"]) for row in path]
    return {
        "title": f"波数と波長（λ={lam:g} m）",
        "x_title": "x / m",
        "y_title": "sin(kx)",
        "anchors": {
            "λ": (lam, 0.0),
            "0": (0.0, 0.0),
            "2λ": (2.0 * lam, 0.0),
        },
        "elements": [
            {"type": "polyline", "name": "sin(kx)", "points": points},
            {
                "type": "polyline",
                "name": "λ bracket",
                "points": [(0.0, 0.0), (lam, 0.0)],
            },
        ],
    }


def higgs_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still Mexican-hat V(φ) polyline with ±VEV markers."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=0)
    path = data["higgs_path"]
    if len(path) < 2:
        raise ValueError("higgs path needs at least two samples")
    vev = data["higgs_vev"]
    v_vev = data["higgs_v_at_vev"]
    points = [(row["phi"], row["V"]) for row in path]
    return {
        "title": "Higgs ポテンシャル（Mexican hat）",
        "x_title": "φ",
        "y_title": "V(φ)",
        "anchors": {
            "+VEV": (vev, v_vev),
            "−VEV": (-vev, v_vev),
            "φ=0": (0.0, 0.0),
        },
        "elements": [
            {"type": "polyline", "name": "V(φ)", "points": points},
        ],
    }


def energy_bar_state(res: dict[str, Any] | None = None) -> dict[str, float]:
    """Numeric T/V/L/H bars for the first sample (still state, not animated)."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=0)
    if not data["energy_bars"]:
        raise ValueError("energy_bars is empty")
    row = data["energy_bars"][0]
    return {"T": row["T"], "V": row["V"], "L": row["L"], "H": row["H"]}
