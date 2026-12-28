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

from fluidlib import C_LIGHT, E_CHARGE, H_PLANCK, load_cli_args

ROOT = Path(__file__).resolve().parents[1]


def ssis_vendor_path(name: str) -> Path:
    """vendor/ssis_<name>.py: one flat SSIS vendor (reference modules end in ``_reference``)."""
    return ROOT / f"vendor/ssis_{name}.py"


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


def _load_ssis_vendored(name: str, path: str | Path):
    """Resolve SSIS's repository-relative vendor paths at FFSS's flat-package boundary."""
    return load_cli_args().load_vendored(name, ROOT / path)


def bind_ssis_package_imports() -> None:
    if "ssislib" not in sys.modules:
        pkg = types.ModuleType("ssislib")
        pkg.__path__ = []  # type: ignore[attr-defined]
        sys.modules["ssislib"] = pkg
    pkg = sys.modules["ssislib"]
    if not hasattr(pkg, "load_vendored"):
        pkg.load_vendored = _load_ssis_vendored  # type: ignore[attr-defined]

    vv_name = "ssislib.vacuum_validation"
    if vv_name not in sys.modules:
        vv = types.ModuleType(vv_name)
        vv._finite = _finite_ssis  # type: ignore[attr-defined]
        sys.modules[vv_name] = vv

    calc_name = "ssislib.calculus"
    if calc_name not in sys.modules:
        _load_flat(calc_name, ssis_vendor_path("calculus"))

    afir_name = "ssislib.afir_linear_bias_reference"
    if afir_name not in sys.modules:
        _load_flat(afir_name, ssis_vendor_path("afir_linear_bias_reference"))

    chain_name = "ssislib.falling_chain_reference"
    if chain_name not in sys.modules:
        _load_flat(chain_name, ssis_vendor_path("falling_chain_reference"))

    math_name = "ssislib.math_primitives"
    if math_name not in sys.modules:
        _load_flat(math_name, ssis_vendor_path("math_primitives"))


def bind_ssis_submodule(subname: str, *, alias: str | None = None):
    """Expose ``vendor/ssis_<subname>.py`` under ``ssislib.<subname>`` (reusing ``alias`` if already loaded)."""
    bind_ssis_package_imports()
    full = f"ssislib.{subname}"
    existing = sys.modules.get(full)
    if existing is not None:
        return existing
    if alias is not None and alias in sys.modules:
        module = sys.modules[alias]
        sys.modules[full] = module
        return module
    module = _load_flat(full, ssis_vendor_path(subname))
    if alias is not None:
        sys.modules[alias] = module
    return module


def load_ssis_reference(stem: str):
    """🔗 vendor/ssis_<stem>_reference.py as ``ffss_ssis_<stem>``, after binding the flat ``ssislib.*`` names it imports.

    Every reference's prerequisites are bound here, so a model only calls ``load_ssis_reference(stem)``.
    """
    bind_ssis_package_imports()
    if stem in ("flux_quantum", "radar_echo"):
        _exam_science_common()
    elif stem == "cockcroft_walton":
        _parallel_plate_capacitor()
    elif stem == "schwarzschild_ray":
        bind_ssis_submodule("einstein_gr_reference")
    elif stem in ("fiber_propagation", "symbolic_syntax"):
        bind_ssis_submodule("maxwell_vacuum_reference", alias="ffss_ssis_maxwell_vacuum")
    elif stem == "faraday_induction":
        bind_ssis_submodule("maxwell_vacuum_reference", alias="ffss_ssis_maxwell_vacuum")
        bind_ssis_submodule("circuit_law_reference")
    elif stem == "belt_launcher":
        bind_ssis_submodule("spring_launch_reference", alias="ffss_ssis_spring_launch")
    elif stem == "tennis_racket":
        bind_ssis_submodule("rigid_body_6dof_reference", alias="ffss_ssis_rigid_body_6dof")
    elif stem == "taut_string":
        bind_ssis_submodule("collision_primitives")
    elif stem == "swing_pump":
        bind_ssis_submodule("archimedes_buoyancy_reference")
    elif stem in ("stave_roof", "observatory"):
        bind_ssis_submodule("friction_reference", alias="ffss_ssis_friction")
        if stem == "observatory":
            bind_ssis_submodule("stave_roof_reference", alias="ffss_ssis_stave_roof")
            bind_ssis_submodule("resistivity_reference")
            bind_ssis_submodule("circuit_law_reference")
    elif stem == "rocket_build":
        _bind_exam_science_common_vendor()
        for subname in ("archimedes_buoyancy_reference", "newton_gravitation_reference", "work_energy_reference",
                        "orbital_speed_reference", "rocket_ascent_reference"):
            bind_ssis_submodule(subname)
    return load_cli_args().load_vendored(f"ffss_ssis_{stem}", ssis_vendor_path(f"{stem}_reference"))


def _bind_exam_science_common_vendor():
    """Load the vendored exam constants, keeping a stub another loader already filled."""
    bind_ssis_package_imports()
    name = "ssislib.exam_science_common"
    existing = sys.modules.get(name)
    if existing is not None and hasattr(existing, "G_GRAV"):
        return existing
    loaded = _load_flat("ffss_ssis_exam_science_common", ssis_vendor_path("exam_science_common"))
    if existing is None:
        sys.modules[name] = loaded
        return loaded
    existing.G_GRAV = loaded.G_GRAV
    return existing


def _exam_science_common():
    """Fill the flat exam-constant stub without dropping constants another loader already set."""
    exam_name = "ssislib.exam_science_common"
    exam = sys.modules.get(exam_name)
    if exam is None:
        exam = types.ModuleType(exam_name)
        sys.modules[exam_name] = exam
    if not hasattr(exam, "E_CHARGE"):
        exam.E_CHARGE = E_CHARGE
    if not hasattr(exam, "H_PLANCK"):
        exam.H_PLANCK = H_PLANCK
    if not hasattr(exam, "C_LIGHT"):
        exam.C_LIGHT = C_LIGHT
    return exam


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
