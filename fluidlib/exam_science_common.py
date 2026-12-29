"""Shared physical constants (SI) and validation: the one table every model reads.

Wave modules (``ssislib/exam_science_wave_*.py``) import from here so adding a
wave never edits ``ssislib/exam_science_catalog.py``; the catalog discovers
and registers wave modules automatically.
"""

from typing import Any

G_GRAV = 6.67430e-11
E_CHARGE = 1.602176634e-19  # C; SI defining constant
M_ELECTRON = 9.1093837015e-31
H_PLANCK = 6.62607015e-34
C_LIGHT = 299792458.0
# SI defining constants (exact decimal values, represented as Python floats):
# https://www.bipm.org/en/measurement-units/si-defining-constants/
K_BOLTZMANN = 1.380649e-23  # J/K
AVOGADRO_PER_MOL = 6.02214076e23  # 1/mol
R_GAS = K_BOLTZMANN * AVOGADRO_PER_MOL  # J/(mol K); 8.31446261815324
FARADAY_C_PER_MOL = E_CHARGE * AVOGADRO_PER_MOL  # C/mol; 96485.3321233100184
RYDBERG_EV = 13.605693122994
EPSILON_0 = 8.8541878128e-12  # F/m
STEFAN_BOLTZMANN = 5.670374419e-8  # W/(m2 K4)
STANDARD_GRAVITY_MPS2 = 9.80665  # m/s2; exact by definition
EXAM_GRAVITY_MPS2 = 9.8  # m/s2; for models whose question or notes state g = 9.8
EARTH_MASS_KG = 5.9722e24
EARTH_RADIUS_M = 6.371e6  # mean radius
EARTH_OMEGA_RAD_S = 7.2921159e-5  # one turn per sidereal day
SOLAR_MASS_KG = 1.98847e30


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value
