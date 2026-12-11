"""Discrete thermal-energy conservation during tactile contact."""

from __future__ import annotations


def simulate_tactile_heat(
    *,
    probe_temp_c: float = 36.5,
    surface_temp_c: float = 15.0,
    probe_capacity: float = 1.0,
    surface_capacity: float = 10.0,
    conductance: float = 0.2,
    steps: int = 20,
) -> dict:
    """Step conductive heat exchange between a tactile probe and a surface.

    Conserves total enthalpy ``probe_capacity * T_probe + surface_capacity * T_surface``
    at every step. Higher conductance produces a larger initial heat-flux spike
    (e.g. metal feeling colder than wood at the same temperature).
    """
    if probe_capacity <= 0 or surface_capacity <= 0 or conductance < 0 or steps < 1:
        raise ValueError("invalid thermal contact parameters")
    if conductance > min(probe_capacity, surface_capacity):
        raise ValueError("conductance exceeds explicit stability bound")

    t_probe = float(probe_temp_c)
    t_surface = float(surface_temp_c)
    initial_energy = probe_capacity * t_probe + surface_capacity * t_surface

    fluxes = []
    for _ in range(steps):
        flux = conductance * (t_surface - t_probe)  # > 0 into probe (hot), < 0 out of probe (cold)
        t_probe += flux / probe_capacity
        t_surface -= flux / surface_capacity
        fluxes.append(flux)

    final_energy = probe_capacity * t_probe + surface_capacity * t_surface
    return {
        "final_probe_temp_c": t_probe,
        "final_surface_temp_c": t_surface,
        "initial_flux": fluxes[0],
        "final_flux": fluxes[-1],
        "energy_error": abs(final_energy - initial_energy),
        "fluxes": fluxes,
    }
