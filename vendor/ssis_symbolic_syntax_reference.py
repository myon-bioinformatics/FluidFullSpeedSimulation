"""Closed-form physics references for Matheorems' "The Symbolic Syntax" reel.

Stdlib-only catalog and helpers for the ten reel symbols: Lagrangian /
Hamiltonian identities, gauge bosons, vacuum EM constants (via Maxwell),
quark charges / nucleon identities, wavenumber–wavelength, and a Mexican-hat
Higgs potential. No animation, Verlet, Markdown/TOON projection, or research
cycles — those belong elsewhere (Aoi / FluidFullSpeedSimulation).
"""

from __future__ import annotations

import math
from typing import Any

from ssislib.maxwell_vacuum_reference import vacuum_light_speed_mps
from ssislib.vacuum_validation import _finite

# Weak / Higgs masses as quoted in the reel (GeV/c²).
M_W_GEV = 80.37
M_Z_GEV = 91.19
M_H_GEV = 125.2

GLUON_COLOUR_STATES = 8
GLUON_SPIN = 1
GLUON_MASS_GEV = 0.0

# Approximate reel claim: Higgs-origin mass is only ~1% of the proton mass
# (not a derived QCD calculation).
PROTON_MASS_HIGGS_FRACTION = 0.01

# Exact rational charges as floats that match 2/3 and −1/3.
QUARK_CHARGE: dict[str, float] = {
    "u": 2.0 / 3.0,
    "d": -1.0 / 3.0,
    "c": 2.0 / 3.0,
    "s": -1.0 / 3.0,
    "t": 2.0 / 3.0,
    "b": -1.0 / 3.0,
}

# Mexican-hat convention used here (broken phase with μ² > 0, λ > 0):
#   V(φ) = −(1/2) μ² φ² + (1/4) λ φ⁴
# Vacuum expectation |φ| = √(μ² / λ). Equivalent to the μ² < 0 form
# V = (1/2) μ² φ² + (1/4) λ φ⁴ after renaming μ² → −μ².

SYMBOL_CATALOG: tuple[dict[str, Any], ...] = (
    {
        "id": "L",
        "symbol": "L",
        "name": "Lagrangian",
        "kind": "mechanics",
        "equation": "L = T - V",
    },
    {
        "id": "g",
        "symbol": "g",
        "name": "gluon",
        "kind": "gauge",
        "mass_gev": GLUON_MASS_GEV,
        "spin": GLUON_SPIN,
        "colour_states": GLUON_COLOUR_STATES,
    },
    {
        "id": "H",
        "symbol": "H",
        "name": "Hamiltonian",
        "kind": "mechanics",
        "equation": "H = T + V",
    },
    {
        "id": "γ",
        "symbol": "γ",
        "name": "photon",
        "kind": "particle",
        "equation": "c = 1/√(μ₀ ε₀)",
        "speed_mps": 299792458.0,
        "mass_gev": 0.0,
        "spin": 1,
    },
    {
        "id": "ε₀",
        "symbol": "ε₀",
        "name": "permittivity",
        "kind": "constant",
        "equation": "ε₀ ≈ 8.8541878×10⁻¹² F/m",
        "value_f_per_m": 8.8541878e-12,
    },
    {
        "id": "W±,Z⁰",
        "symbol": "W±, Z⁰",
        "name": "weak bosons",
        "kind": "particle",
        "mass_w_gev": M_W_GEV,
        "mass_z_gev": M_Z_GEV,
        "spin": 1,
    },
    {
        "id": "μ₀",
        "symbol": "μ₀",
        "name": "permeability",
        "kind": "constant",
        "equation": "μ₀ ≈ 1.25663706×10⁻⁶ N/A²",
        "value_n_per_a2": 1.25663706e-6,
    },
    {
        "id": "u,d",
        "symbol": "u,d",
        "name": "quark flavours",
        "kind": "particle",
        "flavours": ("u", "d", "c", "s", "t", "b"),
        "charges": dict(QUARK_CHARGE),
        "proton": "uud",
        "neutron": "udd",
    },
    {
        "id": "k",
        "symbol": "k",
        "name": "wavenumber",
        "kind": "wave",
        "equation": "λ = 2π / k",
    },
    {
        "id": "Higgs",
        "symbol": "H",
        "name": "Higgs boson",
        "kind": "particle",
        "mass_gev": M_H_GEV,
        "spin": 0,
        "potential": "V(φ) = −(1/2)μ²φ² + (1/4)λφ⁴",
        "proton_mass_higgs_fraction": PROTON_MASS_HIGGS_FRACTION,
    },
)


def symbol_by_id(symbol: str) -> dict[str, Any]:
    """Return a copy of the catalog entry whose ``id`` matches ``symbol``."""
    if type(symbol) is not str or not symbol:
        raise ValueError("symbol must be a nonempty string id")
    for entry in SYMBOL_CATALOG:
        if entry["id"] == symbol:
            return dict(entry)
    raise ValueError(f"unknown symbol id: {symbol!r}")


def nucleon_charge(composition: str) -> float:
    """Return the net electric charge of a quark composition string (e.g. ``uud``)."""
    if type(composition) is not str or not composition:
        raise ValueError("composition must be a nonempty string of quark letters")
    total = 0.0
    for ch in composition.lower():
        if ch not in QUARK_CHARGE:
            raise ValueError(f"unknown quark flavour: {ch!r}")
        total += QUARK_CHARGE[ch]
    return total


def lagrangian(t: float, v: float) -> float:
    """Return L = T − V for finite kinetic and potential energies."""
    kinetic = _finite(t, "t")
    potential = _finite(v, "v")
    return kinetic - potential


def hamiltonian(t: float, v: float) -> float:
    """Return H = T + V for finite kinetic and potential energies."""
    kinetic = _finite(t, "t")
    potential = _finite(v, "v")
    return kinetic + potential


def wavelength_m(k_per_m: float) -> float:
    """Return λ = 2π / k [m] for nonzero finite wavenumber k [1/m]."""
    k = _finite(k_per_m, "k_per_m")
    if k == 0.0:
        raise ValueError("k_per_m must be nonzero")
    return 2.0 * math.pi / k


def wavenumber_per_m(wavelength_m: float) -> float:
    """Return k = 2π / λ [1/m] for nonzero finite wavelength λ [m]."""
    lam = _finite(wavelength_m, "wavelength_m")
    if lam == 0.0:
        raise ValueError("wavelength_m must be nonzero")
    return 2.0 * math.pi / lam


def higgs_potential(phi: float, *, mu2: float, lam: float) -> float:
    """Return the Mexican-hat potential V(φ) = −(1/2)μ²φ² + (1/4)λφ⁴.

    Requires μ² > 0 and λ > 0 (broken-phase convention). The vacuum
    expectation values sit at φ = ±√(μ² / λ).
    """
    phi_val = _finite(phi, "phi")
    mu2_val = _finite(mu2, "mu2", positive=True)
    lam_val = _finite(lam, "lam", positive=True)
    return -0.5 * mu2_val * phi_val * phi_val + 0.25 * lam_val * phi_val**4


def higgs_vev(mu2: float, lam: float) -> float:
    """Return the vacuum expectation |φ| = √(μ² / λ) for μ² > 0, λ > 0."""
    mu2_val = _finite(mu2, "mu2", positive=True)
    lam_val = _finite(lam, "lam", positive=True)
    return math.sqrt(mu2_val / lam_val)


def photon_speed_mps() -> float:
    """Return c = 1/√(μ₀ ε₀) via ``maxwell_vacuum_reference.vacuum_light_speed_mps``."""
    return vacuum_light_speed_mps()
