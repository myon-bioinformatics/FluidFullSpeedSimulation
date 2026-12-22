"""Closed counts for the four printed mechanism trains.

Source: https://x.com/axonosensei/status/2135174302723109271

- Planetary train: sun 12 teeth, planet 6 teeth, so an internal ring that
  meshes the planet has 12 + 2*6 = 24 teeth. The open belt is 2:1 and the
  crossed belt is 4:1 with the opposite sense.
- Two-stop indexer: a 180 degree step uses 208 degrees of cam travel and
  152 degrees of dwell. Those two arcs make one turn.
- Endless rack: a 20-tooth pinion on a closed 20-tooth rack reverses twice
  per cycle.
- Chain pump: two 6-spoke sprockets and 12 equally spaced pistons.

This module does not animate the trains. Geared five-bar poses stay in
``geared_five_bar_reference``. Aoi owns the identity checks.
"""

from __future__ import annotations

__all__ = (
    "mechanism_train_facts",
    "ring_teeth_for_planet",
)


def ring_teeth_for_planet(sun_teeth: int, planet_teeth: int) -> int:
    """Return the internal ring tooth count that meshes sun and planet."""
    if type(sun_teeth) is not int or type(planet_teeth) is not int:
        raise ValueError("tooth counts must be integers")
    if sun_teeth <= 0 or planet_teeth <= 0:
        raise ValueError("tooth counts must be positive")
    return sun_teeth + 2 * planet_teeth


def mechanism_train_facts() -> dict[str, str | int | float | bool]:
    """Return the printed mechanism counts."""
    return {
        "kind": "mechanism-train",
        "sun_teeth": 12,
        "planet_teeth": 6,
        "ring_teeth": ring_teeth_for_planet(12, 6),
        "open_belt_ratio": 2.0,
        "crossed_belt_ratio": 4.0,
        "crossed_belt_reverses": True,
        "index_step_deg": 180.0,
        "cam_drive_deg": 208.0,
        "cam_dwell_deg": 152.0,
        "rack_teeth": 20,
        "pinion_teeth": 20,
        "rack_reversals_per_cycle": 2,
        "sprocket_spokes": 6,
        "chain_pistons": 12,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
