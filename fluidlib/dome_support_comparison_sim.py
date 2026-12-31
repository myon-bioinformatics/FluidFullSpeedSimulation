"""Herringbone / chain / thickness comparison for dome stacking (#1118).

The discrete stacking physics lives in ``dome_ring_stack_sim`` and the
membrane closed form in SSIS (``spherical_dome_membrane_reference``).
This module is the comparison layer the workshop assembly overlays: for
one shell geometry it runs the four combinations of herringbone bonding
(modelled, as there, only as a friction multiplier) and a tension chain
at the springing, and reports for each case whether every stacking
stage is self-supporting, how far the thrust line sits from the shell
faces and from the middle-third (kern) limit, the friction margin, and
whether the chain capacity covers the closed shell's springing thrust.

Honest boundary: the chain does not change the stacking physics in this
model -- the optimal horizontal thrust ``H`` is the same with or without
it.  The chain case only checks that a caller-supplied tension capacity
(per unit length at the springing) can supply that thrust; without a
chain (capacity 0) the thrust is unresisted and the case is reported as
``needs_buttress`` even when the courses themselves stack cleanly.  All
quantities are normalised exactly as in ``dome_ring_stack_sim``; no
building-specific dimensions are baked in, and the herringbone bonus and
chain capacity are caller inputs, not measured masonry values.

``hoist_work_estimate`` covers the lifting sub-topic of #1118 at the
same normalised level: work and drum/input torque for raising a load,
with caller-supplied mass, height, drum radius, gear ratio and
efficiency.  It is an order-of-magnitude estimate only.
"""

import math
from typing import Any

from .dome_ring_stack_sim import simulate_dome_ring_stack
from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int

_GRAVITY_MPS2 = 9.80665


def simulate_dome_support_comparison(
    rings: int = 24,
    *,
    radius_m: float = 10.0,
    thickness_ratio: float = 0.08,
    springing_angle_deg: float = 90.0,
    friction_coefficient: float = 0.6,
    herringbone_bonus: float = 1.0,
    chain_capacity_per_unit_length: float = 0.0,
) -> dict[str, Any]:
    """Compare herringbone on/off x chain on/off for one dome shell.

    ``chain_capacity_per_unit_length`` is the tension the buried chain
    can supply per unit length at the springing, in the same normalised
    units as ``chain_tension_per_unit_length`` from
    ``simulate_dome_ring_stack``.  The default 0 means the chain case is
    present but has no capacity, so it cannot pass; callers comparing a
    real chain pass their capacity explicitly.
    """
    n = validate_positive_int(rings, "rings")
    capacity = validate_finite(
        chain_capacity_per_unit_length,
        "chain_capacity_per_unit_length",
        nonnegative=True,
    )
    bonus = validate_finite(herringbone_bonus, "herringbone_bonus", nonnegative=True)

    cases: list[dict[str, Any]] = []
    for herringbone in (False, True):
        run = simulate_dome_ring_stack(
            n,
            radius_m=radius_m,
            thickness_ratio=thickness_ratio,
            springing_angle_deg=springing_angle_deg,
            friction_coefficient=friction_coefficient,
            herringbone_bonus=bonus if herringbone else 0.0,
        )
        required_tension = run["chain_tension_per_unit_length"]
        for chain in (False, True):
            chain_margin = (capacity if chain else 0.0) - required_tension
            stacks = run["outcome"] == "self_supporting"
            if not stacks:
                outcome = "needs_centering"
            elif chain_margin < 0.0:
                outcome = "needs_buttress"
            else:
                outcome = "self_supporting"
            cases.append(
                {
                    "case": f"{'herringbone' if herringbone else 'plain'}"
                    f"+{'chain' if chain else 'no_chain'}",
                    "herringbone": 1 if herringbone else 0,
                    "chain": 1 if chain else 0,
                    "outcome": outcome,
                    "first_failing_stage": run["first_failing_stage"],
                    # Eccentricity ratios are relative to half thickness;
                    # the kern (middle-third) limit is ratio <= 1/3, so
                    # kern_ratio <= 1 means no tension at either face.
                    "worst_eccentricity_ratio": run["worst_eccentricity_ratio"],
                    "closed_eccentricity_ratio": run["closed_eccentricity_ratio"],
                    "closed_kern_ratio": 3.0 * run["closed_eccentricity_ratio"],
                    "within_kern_closed": run["closed_eccentricity_ratio"]
                    <= 1.0 / 3.0,
                    "max_required_friction": run["max_required_friction"],
                    "available_friction": run["available_friction"],
                    "friction_margin": run["available_friction"]
                    - run["max_required_friction"],
                    "required_chain_tension_per_unit_length": required_tension,
                    "chain_margin_per_unit_length": chain_margin,
                }
            )
    passing = [c["case"] for c in cases if c["outcome"] == "self_supporting"]
    return {
        "rings": n,
        "radius_m": float(radius_m),
        "thickness_ratio": float(thickness_ratio),
        "springing_angle_deg": float(springing_angle_deg),
        "friction_coefficient": float(friction_coefficient),
        "herringbone_bonus": bonus,
        "chain_capacity_per_unit_length": capacity,
        "passing_cases": passing,
        "passing_count": len(passing),
        "cases": numbered_observations(cases),
    }


def hoist_work_estimate(
    mass_kg: float = 1000.0,
    *,
    lift_height_m: float = 10.0,
    drum_radius_m: float = 0.25,
    gear_ratio: float = 10.0,
    efficiency: float = 0.8,
) -> dict[str, float]:
    """Work and torque to hoist a load with a geared drum winch.

    ``gear_ratio`` is input turns per drum turn; ``efficiency`` in
    ``(0, 1]`` scales the input work and torque.  Caller-supplied
    numbers only -- no historical hoist dimensions are claimed.
    """
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    height = validate_finite(lift_height_m, "lift_height_m", nonnegative=True)
    drum = validate_finite(drum_radius_m, "drum_radius_m", positive=True)
    gear = validate_finite(gear_ratio, "gear_ratio", positive=True)
    eff = validate_finite(efficiency, "efficiency", positive=True)
    if eff > 1.0:
        raise ValueError("efficiency must be <= 1")
    weight_n = mass * _GRAVITY_MPS2
    useful_work_j = weight_n * height
    drum_torque_nm = weight_n * drum
    return {
        "weight_n": weight_n,
        "useful_work_j": useful_work_j,
        "input_work_j": useful_work_j / eff,
        "drum_torque_nm": drum_torque_nm,
        "input_torque_nm": drum_torque_nm / (gear * eff),
        "drum_turns": height / (2.0 * math.pi * drum),
        "input_turns": gear * height / (2.0 * math.pi * drum),
    }
