"""Exact integer-packet Daniell cell ion-transport & conservation model.

Models two liquid compartments (anode ZnSO4, cathode CuSO4) separated by
``none``, ``impermeable``, or ``porous`` (素焼き板). Every ion and metal atom
is tracked as an exact integer count so total Zn, Cu, and SO4^2- are conserved
without rounding drift.
"""

from __future__ import annotations

from fluidlib.ion_transport import packet_charge, reaction_step, transfer_packets

ANODE_CHARGES = {"zn2_anode": 2, "cu2_anode": 2, "so4_anode": -2}
CATHODE_CHARGES = {"zn2_cathode": 2, "cu2_cathode": 2, "so4_cathode": -2}
DIRECT_REACTION = {"zn_metal": -1, "cu2_anode": -1, "zn2_anode": 1, "cu_on_zn": 1}
EXTERNAL_REACTION = {"zn_metal": -1, "cu2_cathode": -1, "zn2_anode": 1, "cu_metal": 1}


def simulate_daniell_cell(
    partition: str,
    *,
    steps: int = 20,
    initial_zn_metal: int = 100,
    initial_cu_metal: int = 20,
    initial_zn_ion: int = 40,
    initial_cu_ion: int = 40,
    include_initial: bool = False,
) -> dict:
    """Run ``steps`` discrete transport/reaction steps for ``partition``."""
    if type(include_initial) is not bool:
        raise ValueError("include_initial must be a boolean")
    if partition not in ("none", "impermeable", "porous"):
        raise ValueError(f"unknown partition: {partition!r}")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    for name, value in (("initial_zn_metal", initial_zn_metal),
                        ("initial_cu_metal", initial_cu_metal),
                        ("initial_zn_ion", initial_zn_ion),
                        ("initial_cu_ion", initial_cu_ion)):
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")

    state = {
        "zn_metal": initial_zn_metal,
        "cu_metal": initial_cu_metal,
        "cu_on_zn": 0,
        "zn2_anode": initial_zn_ion,
        "so4_anode": initial_zn_ion,
        "cu2_anode": 0,
        "cu2_cathode": initial_cu_ion,
        "so4_cathode": initial_cu_ion,
        "zn2_cathode": 0,
        "external_electrons": 0,
    }
    initial_zn_total = state["zn_metal"] + state["zn2_anode"] + state["zn2_cathode"]
    initial_cu_total = state["cu_metal"] + state["cu_on_zn"] + state["cu2_anode"] + state["cu2_cathode"]
    initial_so4_total = state["so4_anode"] + state["so4_cathode"]

    history = []
    if include_initial:
        history.append({"step": 0, "step_electrons": 0, "anode_charge": 0, "cathode_charge": 0, **state})
    for step in range(1, steps + 1):
        step_electrons = 0
        if partition == "none":
            # Bulk mixing followed by local reduction, not external electron flow.
            mix = transfer_packets(state, "cu2_cathode", "cu2_anode", 4)
            transfer_packets(state, "so4_cathode", "so4_anode", mix)
            reaction_step(state, DIRECT_REACTION, state["cu2_anode"])
        elif partition == "impermeable":
            # The idealized wall permits one initial charge-separation step.
            if packet_charge(state, ANODE_CHARGES) == 0:
                step_electrons = 2 * reaction_step(state, EXTERNAL_REACTION, 1)
        else:  # "porous"
            rxn = reaction_step(state, EXTERNAL_REACTION, 2)
            step_electrons = 2 * rxn
            # Balance separated charge through sulfate, then zinc ion migration.
            so4_shift = transfer_packets(state, "so4_cathode", "so4_anode", rxn)
            transfer_packets(state, "zn2_anode", "zn2_cathode", rxn - so4_shift)

        state["external_electrons"] += step_electrons
        anode_charge = packet_charge(state, ANODE_CHARGES)
        cathode_charge = packet_charge(state, CATHODE_CHARGES)
        history.append({
            "step": step,
            "step_electrons": step_electrons,
            "anode_charge": anode_charge,
            "cathode_charge": cathode_charge,
            **state,
        })

    final_zn_total = state["zn_metal"] + state["zn2_anode"] + state["zn2_cathode"]
    final_cu_total = state["cu_metal"] + state["cu_on_zn"] + state["cu2_anode"] + state["cu2_cathode"]
    final_so4_total = state["so4_anode"] + state["so4_cathode"]
    return {
        "partition": partition,
        "history": history,
        "conserved": (
            initial_zn_total == final_zn_total
            and initial_cu_total == final_cu_total
            and initial_so4_total == final_so4_total
        ),
        "external_electrons": state["external_electrons"],
    }
