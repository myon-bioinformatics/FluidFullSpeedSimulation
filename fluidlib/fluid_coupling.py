"""Exact integer-packet fluid coupling (pump → oil chamber → turbine).

Models hydrodynamic torque transfer as conserved momentum packets. The
working fluid is the chamber medium: without fill there is no path, with
fill the chamber stores and delays packets, and a locked clutch bypasses
the chamber. Magnetic soft coupling is the same rate-limited handoff
treated as a fluid analogy without oil inventory.

No rigid-body kinematics, 3D geometry or animation engine lives here.
"""

from __future__ import annotations

from fluidlib.ion_transport import transfer_packets
from .simulation_inputs import validate_nonnegative_int

MODES = ("empty", "filled", "locked", "magnetic")


def simulate_fluid_coupling(
    mode: str,
    *,
    steps: int = 20,
    initial_drive: int = 100,
    chamber_capacity: int = 8,
    pump_rate: int = 5,
    turbine_rate: int = 2,
    load_rate: int = 4,
    soft_rate: int = 1,
    include_initial: bool = False,
) -> dict:
    """Run ``steps`` discrete momentum-transfer steps for ``mode``.

    Conserved inventory is ``drive + chamber + turbine + load`` (= ``initial_drive``).
    ``mode`` selects the transfer path; rates are per-step packet caps.
    """
    if type(include_initial) is not bool:
        raise ValueError("include_initial must be a boolean")
    if mode not in MODES:
        raise ValueError(f"unknown mode: {mode!r}")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    initial_drive = validate_nonnegative_int(initial_drive, "initial_drive")
    chamber_capacity = validate_nonnegative_int(chamber_capacity, "chamber_capacity")
    pump_rate = validate_nonnegative_int(pump_rate, "pump_rate")
    turbine_rate = validate_nonnegative_int(turbine_rate, "turbine_rate")
    load_rate = validate_nonnegative_int(load_rate, "load_rate")
    soft_rate = validate_nonnegative_int(soft_rate, "soft_rate")
    if mode == "filled" and chamber_capacity < 1:
        raise ValueError("chamber_capacity must be a positive integer for filled mode")

    state = {
        "drive": initial_drive,
        "chamber": 0,
        "turbine": 0,
        "load": 0,
    }
    history = []
    if include_initial:
        history.append({
            "step": 0,
            "step_pump": 0,
            "step_turbine": 0,
            "step_load": 0,
            "slip": 0,
            **state,
        })

    for step in range(1, steps + 1):
        step_pump = step_turbine = step_load = 0
        if mode == "empty":
            pass
        elif mode == "locked":
            step_load = transfer_packets(state, "drive", "load", load_rate)
        elif mode == "magnetic":
            # Soft contactless handoff: rate-limited, no oil inventory.
            step_load = transfer_packets(state, "drive", "load", soft_rate)
        else:  # filled
            free = chamber_capacity - state["chamber"]
            step_pump = transfer_packets(state, "drive", "chamber", min(pump_rate, free))
            step_turbine = transfer_packets(state, "chamber", "turbine", turbine_rate)
            step_load = transfer_packets(state, "turbine", "load", load_rate)

        slip = state["drive"] + state["chamber"] + state["turbine"]
        history.append({
            "step": step,
            "step_pump": step_pump,
            "step_turbine": step_turbine,
            "step_load": step_load,
            "slip": slip,
            **state,
        })

    total = state["drive"] + state["chamber"] + state["turbine"] + state["load"]
    return {
        "mode": mode,
        "history": history,
        "conserved": total == initial_drive,
        "load": state["load"],
        "slip": state["drive"] + state["chamber"] + state["turbine"],
    }
