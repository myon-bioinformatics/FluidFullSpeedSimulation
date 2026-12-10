"""Exact integer-packet Daniell cell ion-transport & conservation model.

Models two liquid compartments (anode ZnSO4, cathode CuSO4) separated by
``none``, ``impermeable``, or ``porous`` (素焼き板). Every ion and metal atom
is tracked as an exact integer count so total Zn, Cu, and SO4^2- are conserved
without rounding drift.
"""

from __future__ import annotations


def simulate_daniell_cell(
    partition: str,
    *,
    steps: int = 20,
    initial_zn_metal: int = 100,
    initial_cu_metal: int = 20,
    initial_zn_ion: int = 40,
    initial_cu_ion: int = 40,
) -> dict:
    """Run ``steps`` discrete transport/reaction steps for ``partition``."""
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
    for step in range(1, steps + 1):
        step_electrons = 0
        if partition == "none":
            # Bulk mixing: Cu2+ enters anode compartment and reacts directly on Zn.
            mix = min(4, state["cu2_cathode"])
            state["cu2_cathode"] -= mix
            state["cu2_anode"] += mix
            so4_mix = min(mix, state["so4_cathode"])
            state["so4_cathode"] -= so4_mix
            state["so4_anode"] += so4_mix
            direct = min(state["zn_metal"], state["cu2_anode"])
            state["zn_metal"] -= direct
            state["cu2_anode"] -= direct
            state["zn2_anode"] += direct
            state["cu_on_zn"] += direct
        elif partition == "impermeable":
            # No ions cross the wall: one initial charge-imbalance step halts current.
            net_anode_divalent = state["zn2_anode"] + state["cu2_anode"] - state["so4_anode"]
            if net_anode_divalent == 0 and state["zn_metal"] > 0 and state["cu2_cathode"] > 0:
                state["zn_metal"] -= 1
                state["zn2_anode"] += 1
                state["cu2_cathode"] -= 1
                state["cu_metal"] += 1
                step_electrons = 2
                state["external_electrons"] += step_electrons
        else:  # "porous"
            # Porous plate blocks bulk Cu2+ mixing while passing SO4^2- / Zn2+ to keep neutrality.
            rxn = min(2, state["zn_metal"], state["cu2_cathode"])
            if rxn > 0:
                state["zn_metal"] -= rxn
                state["zn2_anode"] += rxn
                state["cu2_cathode"] -= rxn
                state["cu_metal"] += rxn
                step_electrons = 2 * rxn
                state["external_electrons"] += step_electrons
                # Neutralize the +2*rxn anode / -2*rxn cathode imbalance via ion migration.
                so4_shift = min(rxn, state["so4_cathode"])
                state["so4_cathode"] -= so4_shift
                state["so4_anode"] += so4_shift
                zn_shift = rxn - so4_shift
                if zn_shift > 0:
                    state["zn2_anode"] -= zn_shift
                    state["zn2_cathode"] += zn_shift

        anode_charge = 2 * (state["zn2_anode"] + state["cu2_anode"] - state["so4_anode"])
        cathode_charge = 2 * (state["zn2_cathode"] + state["cu2_cathode"] - state["so4_cathode"])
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
