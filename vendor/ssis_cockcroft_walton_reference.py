"""Cockcroft-Walton ladder closed forms for the switched ±V0 diode circuit.

Source video: https://www.youtube.com/shorts/nPCOD1TSrLw
The short identifies 2011 Tokyo physics question 2-II. Preview frames print
+1 V, −1 V, ground 0 V, and both ends of the conducting diode at 1 V. The
bottom-left capacitor is marked ``?`` in those frames. A 2 V label was not
read from a frame.

The exam diode closes when the anode potential is at least the cathode
potential. All capacitors have the same capacitance C. After the switch has
been thrown many times and charge no longer moves, the capacitor between G
and P1 holds V0 and every later capacitor holds 2 V0. With the switch on
+V0,

    V_{2N-1} = (2N - 1) V0
    V_{2N} = (2N + 1) V0

Part I is the one-stage circuit. Immediately after the first connection to
+V0, V1 = 0 and V2 = V0. After settling, both are V0, the stored energy is
C V0² / 2, and the battery has done work 2 C V0². Immediately after the
switch to −V0, V1 stays V0 and V2 becomes −V0. After settling, both are 0.

This module does not run a transient solver. Aoi owns the identity checks.
"""

from __future__ import annotations

from ssislib.parallel_plate_capacitor_reference import (
    capacitor_charge,
    capacitor_energy_from_voltage,
)
from ssislib.vacuum_validation import _finite

__all__ = (
    "PRINTED_SOURCE_V",
    "cockcroft_walton_facts",
    "diode_conducts",
    "ladder_capacitor_voltage",
    "ladder_potential",
    "part1_battery_work",
    "part1_states",
    "settled_capacitor_energy",
)


PRINTED_SOURCE_V = 1.0


def _stages(stages: int) -> int:
    if type(stages) is not int or stages < 1:
        raise ValueError("stages must be an integer >= 1")
    return stages


def diode_conducts(anode_v: float, cathode_v: float) -> bool:
    """Return whether the exam diode is closed: anode potential >= cathode."""
    anode = _finite(anode_v, "anode_v")
    cathode = _finite(cathode_v, "cathode_v")
    return anode >= cathode


def part1_states(v0_v: float) -> dict[str, float]:
    """Return the four part-I potentials of P1 and P2, in volts."""
    v0 = _finite(v0_v, "v0_v", positive=True)
    return {
        "immediate_positive_v1": 0.0,
        "immediate_positive_v2": v0,
        "settled_positive_v1": v0,
        "settled_positive_v2": v0,
        "immediate_negative_v1": v0,
        "immediate_negative_v2": -v0,
        "settled_negative_v1": 0.0,
        "settled_negative_v2": 0.0,
    }


def part1_battery_work(capacitance_f: float, v0_v: float) -> float:
    """Return the battery work 2 C V0² while the first capacitor charges."""
    v0 = _finite(v0_v, "v0_v", positive=True)
    charge = capacitor_charge(capacitance_f, v0)
    return _finite(2.0 * charge * v0, "battery_work_j")


def settled_capacitor_energy(capacitance_f: float, v0_v: float) -> float:
    """Return the settled energy of the first capacitor, C V0² / 2."""
    v0 = _finite(v0_v, "v0_v", positive=True)
    return capacitor_energy_from_voltage(capacitance_f, v0)


def ladder_capacitor_voltage(index: int, v0_v: float) -> float:
    """Return the settled voltage on capacitor ``index`` (1-based)."""
    v0 = _finite(v0_v, "v0_v", positive=True)
    if type(index) is not int or index < 1:
        raise ValueError("index must be an integer >= 1")
    return v0 if index == 1 else 2.0 * v0


def ladder_potential(node: int, stages: int, v0_v: float, *, positive_switch: bool = True) -> float:
    """Return the settled potential of node P_node with the switch on +V0.

    ``positive_switch`` False is not a closed form used by the exam question;
    the exam asks only for the +V0 connection.
    """
    v0 = _finite(v0_v, "v0_v", positive=True)
    count = _stages(stages)
    if type(node) is not int or node < 0 or node > 2 * count:
        raise ValueError("node must be an integer from 0 to 2 stages")
    if not positive_switch:
        raise ValueError("the settled closed form is stated for the +V0 switch")
    if node == 0:
        return v0
    if node == 1:
        return v0
    if node % 2 == 0:
        return (node + 1) * v0
    return node * v0


def cockcroft_walton_facts() -> dict[str, float | int | bool | str]:
    return {
        "kind": "cockcroft-walton",
        "printed_source_v": PRINTED_SOURCE_V,
        "printed_ground_v": 0.0,
        "preview_diode_ends_v": 1.0,
        "preview_capacitor_marked_unknown": True,
        "frame_printed_two_volt": False,
        "exam_year": 2011,
        "exam_question": "2-II",
        "aoi_owns_identity_checks": True,
    }
