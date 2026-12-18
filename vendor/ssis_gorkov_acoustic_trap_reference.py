"""Independent Gor'kov acoustic-trap closed-form reference (stdlib only).

Small-particle twin-lobe / standing-wave radiation force via the Gor'kov
potential. Discrete phased-array time stepping belongs in
FluidFullSpeedSimulation; pure math propositions belong in Aoi.

Canonical owner: SciSeqInfSuites ``ssislib/gorkov_acoustic_trap_reference.py``.
This vendor copy is pinned for FFSS acceptance until re-vendored from main.
"""

from __future__ import annotations

import math

# Marzo et al. 2015 style defaults (40 kHz airborne ultrasound).
DEFAULT_FREQ_HZ = 40_000.0
DEFAULT_SOUND_SPEED_MPS = 343.0
DEFAULT_DENSITY_KG_M3 = 1.2
DEFAULT_RADIUS_M = 5.0e-4
DEFAULT_PRESSURE_AMP_PA = 1000.0


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value


def wavelength_m(
    *,
    freq_hz: float = DEFAULT_FREQ_HZ,
    sound_speed_mps: float = DEFAULT_SOUND_SPEED_MPS,
) -> float:
    """Return λ = c / f for the carrier."""
    f = _finite(freq_hz, "freq_hz", positive=True)
    c = _finite(sound_speed_mps, "sound_speed_mps", positive=True)
    return c / f


def standing_wave_amplitudes(
    z_m: float,
    *,
    pressure_amp_pa: float = DEFAULT_PRESSURE_AMP_PA,
    freq_hz: float = DEFAULT_FREQ_HZ,
    sound_speed_mps: float = DEFAULT_SOUND_SPEED_MPS,
    density_kg_m3: float = DEFAULT_DENSITY_KG_M3,
) -> dict[str, float]:
    """Return time-averaged |p|² and |v|² for p ∝ cos(kz) standing wave."""
    z = _finite(z_m, "z_m")
    p0 = _finite(pressure_amp_pa, "pressure_amp_pa", positive=True)
    f = _finite(freq_hz, "freq_hz", positive=True)
    c = _finite(sound_speed_mps, "sound_speed_mps", positive=True)
    rho = _finite(density_kg_m3, "density_kg_m3", positive=True)
    k = 2.0 * math.pi * f / c
    # Complex phasors: p = p0 cos(kz), v = (p0 /(ρ c)) sin(kz) along z.
    p_rms2 = 0.5 * (p0 * math.cos(k * z)) ** 2
    v_rms2 = 0.5 * ((p0 / (rho * c)) * math.sin(k * z)) ** 2
    return {
        "z_m": z,
        "wavenumber_1_m": k,
        "pressure_rms2_pa2": p_rms2,
        "velocity_rms2_m2_s2": v_rms2,
    }


def gorkov_potential(
    z_m: float,
    *,
    radius_m: float = DEFAULT_RADIUS_M,
    pressure_amp_pa: float = DEFAULT_PRESSURE_AMP_PA,
    freq_hz: float = DEFAULT_FREQ_HZ,
    sound_speed_mps: float = DEFAULT_SOUND_SPEED_MPS,
    density_kg_m3: float = DEFAULT_DENSITY_KG_M3,
    compressibility_contrast: float = 0.8,
    density_contrast: float = 0.5,
) -> dict[str, float]:
    """Return Gor'kov potential U and axial force F_z = −∂U/∂z.

    U = 2π R³ [(f1/3) κ0 ⟨|p|²⟩ − (f2/2) ρ0 ⟨|v|²⟩] with κ0 = 1/(ρ c²).
    Defaults use positive f1,f2 so a pressure-node trap forms near z = λ/4.
    """
    z = _finite(z_m, "z_m")
    r = _finite(radius_m, "radius_m", positive=True)
    f1 = _finite(compressibility_contrast, "compressibility_contrast")
    f2 = _finite(density_contrast, "density_contrast")
    field = standing_wave_amplitudes(
        z,
        pressure_amp_pa=pressure_amp_pa,
        freq_hz=freq_hz,
        sound_speed_mps=sound_speed_mps,
        density_kg_m3=density_kg_m3,
    )
    rho = _finite(density_kg_m3, "density_kg_m3", positive=True)
    c = _finite(sound_speed_mps, "sound_speed_mps", positive=True)
    kappa0 = 1.0 / (rho * c * c)
    u = (
        2.0
        * math.pi
        * r**3
        * (
            (f1 / 3.0) * kappa0 * field["pressure_rms2_pa2"]
            - (f2 / 2.0) * rho * field["velocity_rms2_m2_s2"]
        )
    )
    # Analytic ∂U/∂z for this standing wave (chain rule on cos²/sin²).
    k = field["wavenumber_1_m"]
    p0 = _finite(pressure_amp_pa, "pressure_amp_pa", positive=True)
    d_p_rms2 = -0.5 * p0 * p0 * k * math.sin(2.0 * k * z)
    d_v_rms2 = 0.5 * ((p0 / (rho * c)) ** 2) * k * math.sin(2.0 * k * z)
    du_dz = (
        2.0
        * math.pi
        * r**3
        * ((f1 / 3.0) * kappa0 * d_p_rms2 - (f2 / 2.0) * rho * d_v_rms2)
    )
    return {
        "z_m": z,
        "potential_j": u,
        "force_z_n": -du_dz,
        "wavenumber_1_m": k,
        "wavelength_m": 2.0 * math.pi / k,
    }


def trap_axis_sample(
    *,
    freq_hz: float = DEFAULT_FREQ_HZ,
    sound_speed_mps: float = DEFAULT_SOUND_SPEED_MPS,
    **kwargs,
) -> dict[str, float]:
    """Sample potential/force at node, antinode, and a restoring offset.

    For the default contrasts, U is minimized near the pressure node z=λ/4
    (between twin lobes of |p|), matching the tractor-beam trap story.
    """
    lam = wavelength_m(freq_hz=freq_hz, sound_speed_mps=sound_speed_mps)
    z_trap = 0.25 * lam
    z_anti = 0.0
    z_off = z_trap + 0.02 * lam
    common = dict(kwargs, freq_hz=freq_hz, sound_speed_mps=sound_speed_mps)
    at_trap = gorkov_potential(z_trap, **common)
    at_anti = gorkov_potential(z_anti, **common)
    at_off = gorkov_potential(z_off, **common)
    # Restoring: displacement +δz should produce force toward −z.
    restoring = at_off["force_z_n"] * (z_off - z_trap)
    return {
        "wavelength_m": lam,
        "trap_z_m": z_trap,
        "trap_potential_j": at_trap["potential_j"],
        "trap_force_z_n": at_trap["force_z_n"],
        "antinode_potential_j": at_anti["potential_j"],
        "offset_force_z_n": at_off["force_z_n"],
        "restoring_product": restoring,
        "trap_deeper_than_antinode": float(
            at_trap["potential_j"] < at_anti["potential_j"]
        ),
    }
