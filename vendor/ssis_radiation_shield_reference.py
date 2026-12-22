"""Educational radiation-shield closed forms printed on the four-row figure.

Source: https://x.com/cosmosarcive/status/2135006612729557295

The figure prints four interactions:

- alpha: $^{A}_{Z}X \\to ^{A-4}_{Z-2}Y + ^{4}_{2}\\alpha$, stopped by paper
- beta: $n \\to p + e^{-} + \\bar{\\nu}_e$, stopped by a few millimetres of aluminium
- gamma: $I = I_0 e^{-\\mu x}$, never fully stopped; lead halves the beam every 1 cm
- neutron: $\\langle E' \\rangle = E (A^2 + 1) / (A + 1)^2$; a hydrogen hit leaves about half the energy

Printed gamma labels on that row are 100%, 93%, 3.3% and 0.5%. Five
half-value layers of lead leave $2^{-5} = 3.125\\%$, which the figure rounds
near 3.3%. The printed 3.3% is a display label, not that exact
fraction. The other percentages are display labels, not a fitted set of
attenuation coefficients.

This module does not model a reactor, a critical assembly, or a weapon.
Single-species decay stays in ``radioactive_half_life_reference``.
Aoi owns the identity checks. No animation.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

__all__ = (
    "LEAD_HALF_VALUE_CM",
    "PRINTED_LEAD_TRANSMISSION",
    "alpha_daughter",
    "gamma_half_value_layer",
    "gamma_transmission",
    "neutron_mean_energy_after_scatter",
    "radiation_shield_facts",
)

LEAD_HALF_VALUE_CM = 1.0
PRINTED_LEAD_TRANSMISSION = 0.033
FIVE_HALF_LAYERS_TRANSMISSION = 0.03125


def _nuclide(value, name: str, *, minimum: int) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def alpha_daughter(mass_number: int, atomic_number: int) -> dict[str, int]:
    """Return the daughter mass and atomic numbers after alpha decay."""
    mass = _nuclide(mass_number, "mass_number", minimum=4)
    charge = _nuclide(atomic_number, "atomic_number", minimum=2)
    if charge > mass:
        raise ValueError("atomic_number cannot exceed mass_number")
    return {
        "mass_number": mass - 4,
        "atomic_number": charge - 2,
        "alpha_mass_number": 4,
        "alpha_atomic_number": 2,
    }


def gamma_transmission(initial_intensity, attenuation_per_length, thickness) -> float:
    """Return I = I0 exp(-mu x) for a narrow gamma beam."""
    intensity = _finite(initial_intensity, "initial_intensity", nonnegative=True)
    mu = _finite(attenuation_per_length, "attenuation_per_length", nonnegative=True)
    depth = _finite(thickness, "thickness", nonnegative=True)
    return intensity * math.exp(-mu * depth)


def gamma_half_value_layer(attenuation_per_length) -> float:
    """Return the thickness that halves a gamma beam, ln(2) / mu."""
    mu = _finite(attenuation_per_length, "attenuation_per_length", positive=True)
    return math.log(2.0) / mu


def neutron_mean_energy_after_scatter(energy, mass_number) -> float:
    """Return the mean neutron energy after one elastic scatter, E (A^2+1)/(A+1)^2."""
    initial = _finite(energy, "energy", nonnegative=True)
    if type(mass_number) is not int or mass_number < 1:
        raise ValueError("mass_number must be an integer >= 1")
    ratio = (mass_number * mass_number + 1) / ((mass_number + 1) ** 2)
    return initial * ratio


def radiation_shield_facts() -> dict[str, str | float | bool]:
    """Return the printed shield labels and the closed forms behind them."""
    return {
        "kind": "radiation-shield",
        "alpha_decay": "A_Z X -> (A-4)_(Z-2) Y + 4_2 alpha",
        "beta_decay": "n -> p + e- + anti-nu_e",
        "gamma_attenuation": "I = I0 exp(-mu x)",
        "neutron_mean_energy": "<E'> = E (A^2 + 1) / (A + 1)^2",
        "lead_half_value_cm": LEAD_HALF_VALUE_CM,
        "five_lead_half_layers": FIVE_HALF_LAYERS_TRANSMISSION,
        "printed_lead_transmission": PRINTED_LEAD_TRANSMISSION,
        "hydrogen_scatter_leaves_half": True,
        "reactor_model": False,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
