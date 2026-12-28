"""Closed-form rigid-rotor linear-drag reference (stdlib only).

A rotor with moment of inertia I and linear rotational drag b obeys

    I dω/dt = -b ω

with the exact solution

    ω(t) = ω0 exp(-(b/I) t)
    E(t) = (1/2) I ω(t)^2 = E0 exp(-2 (b/I) t)

b = 0 keeps ω and E constant. b > 0 decays. Vacuum or near-zero drag is
the b → 0 limit. Strong wind is not that limit: do not set b near 0
because the wind is strong. Golden-ratio self-similarity does not appear
in this drag law and does not make energy constant.

The exponential weight reuses ``ssislib.math_primitives.relaxation_weights``.
Finite inputs reuse ``ssislib.vacuum_validation._finite``. This module does
not overload the linear driven oscillator, Landau-Lifshitz-Gilbert
precession, pickup-bed drag, or rotation-to-line mechanisms. No animation.
No claim that a golden spin conserves energy.
"""

from __future__ import annotations

import math

from ssislib.math_primitives import relaxation_weights
from ssislib.vacuum_validation import _finite

__all__ = (
    "rigid_rotor_linear_drag_facts",
    "rigid_rotor_linear_drag_state",
    "rigid_rotor_linear_drag_rotation",
    "rigid_rotor_vacuum_limit",
)


def rigid_rotor_linear_drag_state(
    time_s: float,
    *,
    inertia_kg_m2: float = 1.0,
    drag_b: float = 0.2,
    omega0_rad_s: float = 10.0,
) -> dict[str, float | bool]:
    """Return exact ω(t), E(t), and the linear-drag decay factors."""
    t = _finite(time_s, "time_s", nonnegative=True)
    inertia = _finite(inertia_kg_m2, "inertia_kg_m2", positive=True)
    drag = _finite(drag_b, "drag_b", nonnegative=True)
    omega0 = _finite(omega0_rad_s, "omega0_rad_s")

    energy0 = 0.5 * inertia * omega0 * omega0
    if drag == 0.0:
        omega = omega0
        energy = energy0
        tau = math.inf
        decay = 1.0
        energy_decay = 1.0
    else:
        tau = inertia / drag
        decay, _rise = relaxation_weights(t / tau)
        energy_decay, _energy_rise = relaxation_weights(2.0 * t / tau)
        omega = omega0 * decay
        energy = energy0 * energy_decay

    if not math.isfinite(omega) or not math.isfinite(energy):
        raise ValueError("rigid-rotor linear-drag state is not finite")

    return {
        "time_s": t,
        "inertia_kg_m2": inertia,
        "drag_b": drag,
        "omega0_rad_s": omega0,
        "tau_s": tau,
        "omega_rad_s": omega,
        "energy0_j": energy0,
        "kinetic_energy_j": energy,
        "omega_decay_factor": decay,
        "energy_decay_factor": energy_decay,
        "vacuum_limit": drag == 0.0,
        "decays": drag > 0.0 and t > 0.0,
        "golden_ratio_in_drag_law": False,
        "golden_spin_conserves_energy": False,
        "strong_wind_is_vacuum_limit": False,
    }



def rigid_rotor_linear_drag_rotation(
    time_s: float,
    *,
    inertia_kg_m2: float = 1.0,
    drag_b: float = 0.2,
    omega0_rad_s: float = 10.0,
) -> dict[str, float | bool]:
    """Signed angle (from zero), energy lost, and instantaneous drag power.

    The prior state API remains unchanged. The angle integrates its angular
    velocity: theta = omega0 * tau * (1 - exp(-t/tau)) with tau = I/b,
    and theta = omega0*t in the zero-drag limit. Use the existing stable
    relaxation weight, not subtraction of nearly equal floats. Loss means
    mechanical energy dissipated, not an optimization objective or a supply.
    """
    state = rigid_rotor_linear_drag_state(
        time_s, inertia_kg_m2=inertia_kg_m2, drag_b=drag_b,
        omega0_rad_s=omega0_rad_s,
    )
    t = state["time_s"]
    drag = state["drag_b"]
    omega0 = state["omega0_rad_s"]
    omega = state["omega_rad_s"]
    energy0 = state["energy0_j"]
    if drag == 0.0:
        angle = omega0 * t
        loss = 0.0
    else:
        tau = state["tau_s"]
        reduced = t / tau
        _, rise = relaxation_weights(reduced)
        _, energy_rise = relaxation_weights(2.0 * reduced)
        # Scale by t rather than tau near the ideal limit; tau can overflow
        # even though the finite-duration angular displacement is finite.
        angle = omega0 * (t if reduced == 0.0 else t * (rise / reduced))
        loss = energy0 * energy_rise
    power = drag * omega * omega
    return {
        **state,
        "angle_rad": _finite(angle, "angle_rad"),
        "energy_lost_j": _finite(loss, "energy_lost_j", nonnegative=True),
        "loss_power_w": _finite(power, "loss_power_w", nonnegative=True),
    }


def rigid_rotor_vacuum_limit(
    time_s: float,
    *,
    inertia_kg_m2: float = 1.0,
    omega0_rad_s: float = 10.0,
) -> dict[str, float | bool]:
    """Return the b = 0 (vacuum) state: ω and E stay at their initial values."""
    return rigid_rotor_linear_drag_state(
        time_s,
        inertia_kg_m2=inertia_kg_m2,
        drag_b=0.0,
        omega0_rad_s=omega0_rad_s,
    )


def rigid_rotor_linear_drag_facts() -> dict[str, str | bool]:
    """Return the linear-drag ODE, vacuum limit, and non-claims."""
    return {
        "ode": "I dω/dt = -b ω",
        "omega_closed_form": "ω(t) = ω0 exp(-(b/I) t)",
        "energy_closed_form": "E(t) = E0 exp(-2 (b/I) t)",
        "zero_drag": "b = 0 keeps ω and E constant",
        "positive_drag": "b > 0 decays",
        "vacuum_limit": "vacuum or near-zero drag is the b→0 limit",
        "strong_wind_is_vacuum_limit": False,
        "set_b_near_zero_because_wind_is_strong": False,
        "golden_ratio_in_drag_law": False,
        "golden_spin_conserves_energy": False,
        "is_dissipation_law": True,
        "is_geometry": False,
        "animation": False,
    }
