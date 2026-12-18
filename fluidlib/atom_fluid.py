"""Exact integer-packet atom-as-fluid model (shell tanks + isotope inventory).

Electrons are conserved packets in nested shell reservoirs (K, L, M) with
weir capacities 2, 8, 8. Outer shells drain inward each step at a rate cap,
and free electrons fill from the inside out. Protons and neutrons are fixed
integer inventories (Z, N); mass number A = Z + N is never inferred from
floats.

Scenarios cover hydrogen isotopes (same electron fall, different N) and an
excited lithium shell cascade. Historical atomic models are still lesson
text only — no orbital animation or Schrödinger solver lives here.
"""

from __future__ import annotations

from fluidlib.ion_transport import transfer_packets

SHELL_CAPS = {"K": 2, "L": 8, "M": 8}
SHELLS = ("K", "L", "M")
SCENARIOS = ("protium", "deuterium", "tritium", "lithium-excited")

_PRESETS = {
    "protium": {"protons": 1, "neutrons": 0, "free": 1, "K": 0, "L": 0, "M": 0},
    "deuterium": {"protons": 1, "neutrons": 1, "free": 1, "K": 0, "L": 0, "M": 0},
    "tritium": {"protons": 1, "neutrons": 2, "free": 1, "K": 0, "L": 0, "M": 0},
    # ⁷Li excited: one hole in K, two electrons parked in M.
    "lithium-excited": {"protons": 3, "neutrons": 4, "free": 0, "K": 1, "L": 0, "M": 2},
}


def _count(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def _free_slots(state, shell):
    return SHELL_CAPS[shell] - state[shell]


def isotope_inventory_states():
    """Discrete Z/N/A/e inventory for hydrogen isotopes (still panels)."""
    return {
        "¹H": {"Z": 1, "N": 0, "A": 1, "e": 1},
        "²H": {"Z": 1, "N": 1, "A": 2, "e": 1},
        "³H": {"Z": 1, "N": 2, "A": 3, "e": 1},
    }


def atomic_model_lesson_steps():
    """Historical models as hand-stepped text (no animation engine)."""
    return {
        "Dalton 1803": (
            "固体の不可分な球",
            "殻も流れもまだ無い",
        ),
        "Thomson 1904": (
            "正電荷の海に電子が沈む",
            "流体みなしの原型（プラムプディング）",
        ),
        "Rutherford 1911": (
            "小さくて密度の高い正の核",
            "電子は外側の空間を回る",
        ),
        "Bohr 1913": (
            "電子は決まった殻（エネルギー準位）",
            "殻 = 槽、遷移 = 管として離散化できる",
        ),
        "Quantum 1926": (
            "電子は確率の雲（軌道）",
            "形の中割りはしない。量の保存だけ受入する",
        ),
    }


def isotope_inventory_records(*, tabs: bool = True, guide: bool = False):
    """Still state frames for isotope Z/N/A/e (both ends kept, no crossfade)."""
    from fluidlib.timeline import state_frames_records

    return state_frames_records(
        isotope_inventory_states(),
        title="水素の同位体在庫",
        unit="",
        tabs=tabs,
        guide=guide,
    )


def atomic_model_lesson_records(*, tabs: bool = False, guide: bool = True):
    """Still lesson frames for atomic-model history."""
    from fluidlib.timeline import lesson_frames_records

    return lesson_frames_records(
        atomic_model_lesson_steps(),
        title="原子模型の変遷",
        tabs=tabs,
        guide=guide,
    )


def simulate_atom_fluid(
    scenario: str,
    *,
    steps: int = 20,
    cascade_rate: int = 1,
    include_initial: bool = False,
) -> dict:
    """Run ``steps`` discrete shell-cascade steps for ``scenario``.

    Conserved inventories: protons, neutrons, and
    ``free + K + L + M`` electrons. Shell weirs refuse overflow past
    ``SHELL_CAPS``. ``cascade_rate`` is the per-edge packet cap each step.
    """
    if type(include_initial) is not bool:
        raise ValueError("include_initial must be a boolean")
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario!r}")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    cascade_rate = _count(cascade_rate, "cascade_rate")
    if cascade_rate < 1:
        raise ValueError("cascade_rate must be a positive integer")

    preset = _PRESETS[scenario]
    state = {
        "protons": preset["protons"],
        "neutrons": preset["neutrons"],
        "free": preset["free"],
        "K": preset["K"],
        "L": preset["L"],
        "M": preset["M"],
    }
    electrons0 = state["free"] + state["K"] + state["L"] + state["M"]
    protons0 = state["protons"]
    neutrons0 = state["neutrons"]

    def snapshot(step, moved):
        electrons = state["free"] + state["K"] + state["L"] + state["M"]
        return {
            "step": step,
            "step_cascade": moved,
            "Z": state["protons"],
            "N": state["neutrons"],
            "A": state["protons"] + state["neutrons"],
            "electrons": electrons,
            "neutral": electrons == state["protons"],
            "bound": state["K"] + state["L"] + state["M"],
            **{key: state[key] for key in ("protons", "neutrons", "free", *SHELLS)},
        }

    history = []
    if include_initial:
        history.append(snapshot(0, 0))

    for step in range(1, steps + 1):
        moved = 0
        # Outer shells drain inward (weir = free capacity of the inner shell).
        for outer, inner in (("M", "L"), ("L", "K")):
            moved += transfer_packets(
                state, outer, inner, min(cascade_rate, _free_slots(state, inner)))
        # Free electrons fill from the inside out.
        for shell in SHELLS:
            moved += transfer_packets(
                state, "free", shell, min(cascade_rate, _free_slots(state, shell)))
        history.append(snapshot(step, moved))

    electrons = state["free"] + state["K"] + state["L"] + state["M"]
    return {
        "scenario": scenario,
        "history": history,
        "conserved": (
            electrons == electrons0
            and state["protons"] == protons0
            and state["neutrons"] == neutrons0
        ),
        "neutral": electrons == state["protons"],
        "electrons": electrons,
        "Z": state["protons"],
        "N": state["neutrons"],
        "A": state["protons"] + state["neutrons"],
        "shells": {shell: state[shell] for shell in SHELLS},
        "free": state["free"],
    }
