"""Bind flat SSIS vendors used by Fresnel, Poisson-ratio, AFIR, chain, sphere, packet, golden-spiral, rigid-rotor, hydrogen-orbital, radiation-shield, and heat-series stills.

The vendored blobs stay byte-identical to SciSeqInfSuites and still import
``ssislib.calculus`` / ``ssislib.vacuum_validation`` / ``ssislib.math_primitives``
and, for the five-experiment labels, ``ssislib.afir_linear_bias_reference`` /
``ssislib.falling_chain_reference``. Flat FFSS vendors are not a package tree,
so those names are registered before ``load_vendored``.
"""

from __future__ import annotations

import math
import sys
import types
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from fluidlib import load_cli_args

ROOT = Path(__file__).resolve().parents[1]
CALCULUS_PATH = ROOT / "vendor/ssis_calculus.py"
FRESNEL_PATH = ROOT / "vendor/ssis_fresnel_diffraction_reference.py"
POISSON_PATH = ROOT / "vendor/ssis_poisson_ratio_reference.py"
AFIR_PATH = ROOT / "vendor/ssis_afir_linear_bias_reference.py"
FALLING_CHAIN_PATH = ROOT / "vendor/ssis_falling_chain_reference.py"
SPHERE_PATH = ROOT / "vendor/ssis_sphere_surface_element_reference.py"
ILLUSTRATIVE_PATH = ROOT / "vendor/ssis_illustrative_experiments_reference.py"
SCHRODINGER_PATH = ROOT / "vendor/ssis_schrodinger_free_packet_reference.py"
MATH_PRIMITIVES_PATH = ROOT / "vendor/ssis_math_primitives.py"
GOLDEN_SPIRAL_PATH = ROOT / "vendor/ssis_golden_spiral_geometry_reference.py"
RIGID_ROTOR_PATH = ROOT / "vendor/ssis_rigid_rotor_linear_drag_reference.py"
HYDROGEN_PATH = ROOT / "vendor/ssis_hydrogen_orbital_reference.py"
RADIATION_PATH = ROOT / "vendor/ssis_radiation_shield_reference.py"
HEAT_PATH = ROOT / "vendor/ssis_heat_diffusion_1d_reference.py"
JOINT_PATH = ROOT / "vendor/ssis_joint_step_reference.py"
FLUX_PATH = ROOT / "vendor/ssis_flux_quantum_reference.py"
RAY_PATH = ROOT / "vendor/ssis_schwarzschild_ray_reference.py"
MECHANISM_PATH = ROOT / "vendor/ssis_mechanism_train_reference.py"
RADAR_PATH = ROOT / "vendor/ssis_radar_echo_reference.py"
COCKCROFT_PATH = ROOT / "vendor/ssis_cockcroft_walton_reference.py"
EINSTEIN_PATH = ROOT / "vendor/ssis_einstein_gr_reference.py"
DIELECTRIC_PATH = ROOT / "vendor/ssis_dielectric_breakdown_reference.py"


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


def bind_ssis_package_imports() -> None:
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

    calc_name = "ssislib.calculus"
    if calc_name not in sys.modules:
        _load_flat(calc_name, CALCULUS_PATH)

    afir_name = "ssislib.afir_linear_bias_reference"
    if afir_name not in sys.modules:
        _load_flat(afir_name, AFIR_PATH)

    chain_name = "ssislib.falling_chain_reference"
    if chain_name not in sys.modules:
        _load_flat(chain_name, FALLING_CHAIN_PATH)

    math_name = "ssislib.math_primitives"
    existing_math = sys.modules.get(math_name)
    # Other stills may register a stub with only one helper.
    if existing_math is None or not hasattr(existing_math, "from_polar"):
        sys.modules.pop(math_name, None)
        _load_flat(math_name, MATH_PRIMITIVES_PATH)


def load_fresnel_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_fresnel_diffraction", FRESNEL_PATH)


def load_poisson_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_poisson_ratio", POISSON_PATH)


def load_afir_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_afir_linear_bias", AFIR_PATH)


def load_falling_chain_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_falling_chain", FALLING_CHAIN_PATH)


def load_sphere_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_sphere_surface_element", SPHERE_PATH)


def load_dielectric_breakdown_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_dielectric_breakdown", DIELECTRIC_PATH)


def load_illustrative_experiments_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_illustrative_experiments", ILLUSTRATIVE_PATH)


def load_schrodinger_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_schrodinger_free_packet", SCHRODINGER_PATH)


def load_golden_spiral_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_golden_spiral_geometry", GOLDEN_SPIRAL_PATH)


def load_rigid_rotor_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_rigid_rotor_linear_drag", RIGID_ROTOR_PATH)


def load_hydrogen_orbital_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_hydrogen_orbital", HYDROGEN_PATH)


def load_radiation_shield_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_radiation_shield", RADIATION_PATH)


def load_heat_diffusion_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_heat_diffusion_1d", HEAT_PATH)


def load_joint_step_reference():
    bind_ssis_package_imports()
    # joint_step_reference imports damped_second_order_state from math_primitives.
    math_name = "ssislib.math_primitives"
    existing = sys.modules.get(math_name)
    if existing is None or not hasattr(existing, "damped_second_order_state"):
        sys.modules.pop(math_name, None)
        _load_flat(math_name, MATH_PRIMITIVES_PATH)
    return load_cli_args().load_vendored(
        "ffss_ssis_joint_step", JOINT_PATH)


def _exam_science_common():
    """Fill the flat exam-constant stub without dropping constants another loader already set."""
    exam_name = "ssislib.exam_science_common"
    exam = sys.modules.get(exam_name)
    if exam is None:
        exam = types.ModuleType(exam_name)
        sys.modules[exam_name] = exam
    if not hasattr(exam, "E_CHARGE"):
        exam.E_CHARGE = 1.602176634e-19
    if not hasattr(exam, "H_PLANCK"):
        exam.H_PLANCK = 6.62607015e-34
    if not hasattr(exam, "C_LIGHT"):
        exam.C_LIGHT = 299792458.0
    return exam


def load_flux_quantum_reference():
    bind_ssis_package_imports()
    _exam_science_common()
    return load_cli_args().load_vendored("ffss_ssis_flux_quantum", FLUX_PATH)


def load_schwarzschild_ray_reference():
    bind_ssis_package_imports()
    einstein_name = "ssislib.einstein_gr_reference"
    if einstein_name not in sys.modules:
        _load_flat(einstein_name, EINSTEIN_PATH)
    return load_cli_args().load_vendored("ffss_ssis_schwarzschild_ray", RAY_PATH)


def load_mechanism_train_reference():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored("ffss_ssis_mechanism_train", MECHANISM_PATH)


def load_radar_echo_reference():
    bind_ssis_package_imports()
    _exam_science_common()
    return load_cli_args().load_vendored("ffss_ssis_radar_echo", RADAR_PATH)


def _parallel_plate_capacitor():
    """Supply the capacitor helpers the flat Cockcroft-Walton vendor imports."""
    name = "ssislib.parallel_plate_capacitor_reference"
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    if not hasattr(module, "capacitor_charge"):
        module.capacitor_charge = lambda capacitance_f, voltage_v: float(capacitance_f) * float(voltage_v)
    if not hasattr(module, "capacitor_energy_from_voltage"):
        module.capacitor_energy_from_voltage = (
            lambda capacitance_f, voltage_v: 0.5 * float(capacitance_f) * float(voltage_v) ** 2
        )
    return module


def load_cockcroft_walton_reference():
    bind_ssis_package_imports()
    _parallel_plate_capacitor()
    return load_cli_args().load_vendored("ffss_ssis_cockcroft_walton", COCKCROFT_PATH)
