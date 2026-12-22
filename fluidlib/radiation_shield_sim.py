"""Discrete gamma half-layers and hydrogen neutron scatters (no animation).

Walks the vendored attenuation closed form across five 1 cm lead layers and
halves the mean neutron energy on each hydrogen scatter. Printed 3.3% stays
a display label. No reactor model.
"""

from __future__ import annotations

import math
from typing import Any

from .ssis_fresnel_afir_bind import load_radiation_shield_reference


def simulate_radiation_shield() -> dict[str, Any]:
    shield = load_radiation_shield_reference()
    mu = math.log(2.0) / shield.LEAD_HALF_VALUE_CM
    layers = []
    intensity = 1.0
    for depth in range(0, 6):
        transmitted = shield.gamma_transmission(1.0, mu, float(depth))
        layers.append({"depth_cm": float(depth), "transmission": transmitted})
        intensity = transmitted
    energy = 8.0
    neutron = [{"hit": 0, "mean_energy": energy}]
    for hit in range(1, 5):
        energy = shield.neutron_mean_energy_after_scatter(energy, 1)
        neutron.append({"hit": hit, "mean_energy": energy})
    daughter = shield.alpha_daughter(241, 95)
    return {
        "lead_layers": layers,
        "five_layer_transmission": intensity,
        "printed_lead_transmission": shield.PRINTED_LEAD_TRANSMISSION,
        "printed_label_is_exact_fraction": shield.PRINTED_LEAD_TRANSMISSION == intensity,
        "neutron_hits": neutron,
        "hydrogen_halves_each_hit": all(
            abs(neutron[i]["mean_energy"] - 0.5 * neutron[i - 1]["mean_energy"]) < 1.0e-12
            for i in range(1, len(neutron))
        ),
        "alpha_daughter_mass": daughter["mass_number"],
        "alpha_daughter_charge": daughter["atomic_number"],
        "reactor_model": False,
        "animation_played": False,
    }
