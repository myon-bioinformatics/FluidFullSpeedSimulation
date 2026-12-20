"""Tennis-racket / Dzhanibekov closed forms on principal axes (stdlib only).

Thin caller of ``rigid_body_6dof_reference``: Euler RHS, residual, and
principal-axis kinetic energy stay in that module. This file owns the
video-axis map, intermediate-axis linearized growth, and torque-free
|L| and rotational-energy closed forms. No ODE integrator and no animation.
Discrete stepping belongs in FluidFullSpeedSimulation. Pure SO(3) identities
belong in Aoi.

Video-axis map (T-handle)
-------------------------
On-screen axes map onto the existing ``(p, q, r)`` / ``(Ix, Iy, Iz)`` API as:

- axis 1, crossbar (stable min): ``ω1 = p``, ``I1 = Ix``
- axis 2, intermediate (unstable): ``ω2 = q``, ``I2 = Iy``
- axis 3, handle (stable max): ``ω3 = r``, ``I3 = Iz``

Existing Euler residual is ``I ω̇ + ω × (I ω) − τ`` with
``ω × (I ω) = ((Iz−Iy) q r, (Ix−Iz) r p, (Iy−Ix) p q)``. Torque-free, that
is the printed system

    I1 ω̇1 = (I2 − I3) ω2 ω3
    I2 ω̇2 = (I3 − I1) ω3 ω1
    I3 ω̇3 = (I1 − I2) ω1 ω2

because ``ṗ = ((Iy − Iz)/Ix) q r``, ``q̇ = ((Iz − Ix)/Iy) r p``,
``ṙ = ((Ix − Iy)/Iz) p q``. Callers must use ``euler_rigid_body_omega_dot_rhs``;
this module does not write a second Euler RHS.

Linearized wobble about a principal spin Ω is ``δ̈ = σ² δ``:

- spin about axis 2: ``σ² = Ω² (I2−I1)(I3−I2)/(I1 I3)`` (positive when
  ``I1 < I2 < I3``). Small wobble grows as ``e^{λ t}`` with
  ``λ = |Ω| sqrt((I2−I1)(I3−I2)/(I1 I3))``.
- spin about axis 1: ``σ² = Ω² (I3−I1)(I1−I2)/(I2 I3)`` (negative; stable).
- spin about axis 3: ``σ² = Ω² (I2−I3)(I3−I1)/(I1 I2)`` (negative; stable).

``intermediate_axis_growth_rate`` requires positive, strictly ordered
``I1 < I2 < I3`` so that I2 is the middle axis. Min/max stability is
``principal_axis_spin_stability``.

On-screen T-handle labels ``I = (0.42, 0.75, 1.15)`` and 2 turns/s
(``Ω = 4π`` rad/s) give ``λ ≈ 6.569`` s⁻¹; the post rounds that to 6.5.
The printed flip interval 1.7 s is an on-screen label, not a closed form
derived here. Caption "1% nudge" is not a video measurement. Caption
conservation of L and energy is not printed on the video; the video draws
a fixed L arrow. Defaults below are those on-screen labels, not a lab
calibration.

Inertia units follow the existing rigid-body API (kg·m²). The video does
not print an inertia unit.
"""

from __future__ import annotations

import math

from ssislib.rigid_body_6dof_reference import (
    euler_rigid_body_omega_dot_rhs,
    euler_rigid_body_residual,
    rigid_body_kinetic_energy_j,
)
from ssislib.vacuum_validation import _finite

# On-screen T-handle labels (not a measured laboratory calibration).
VIDEO_I1_KG_M2 = 0.42
VIDEO_I2_KG_M2 = 0.75
VIDEO_I3_KG_M2 = 1.15
VIDEO_SPIN_TURNS_PER_S = 2.0
VIDEO_OMEGA_RAD_S = 2.0 * math.pi * VIDEO_SPIN_TURNS_PER_S
VIDEO_LAMBDA_ROUNDED_S_INV = 6.5
VIDEO_FLIP_INTERVAL_S = 1.7


def _ordered_principal_moments(
    i1_kg_m2: float,
    i2_kg_m2: float,
    i3_kg_m2: float,
) -> tuple[float, float, float]:
    i1 = _finite(i1_kg_m2, "i1_kg_m2", positive=True)
    i2 = _finite(i2_kg_m2, "i2_kg_m2", positive=True)
    i3 = _finite(i3_kg_m2, "i3_kg_m2", positive=True)
    if not (i1 < i2 < i3):
        raise ValueError(
            "inertias must be strictly ordered I1 < I2 < I3 so I2 is the middle axis"
        )
    return i1, i2, i3


def _spin_axis(spin_axis: int) -> int:
    if type(spin_axis) is not int or spin_axis not in (1, 2, 3):
        raise ValueError("spin_axis must be 1, 2, or 3")
    return spin_axis


def video_axes_to_body_rates(
    omega1_rad_s: float,
    omega2_rad_s: float,
    omega3_rad_s: float,
    *,
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
) -> dict[str, float]:
    """Map video axes (ω1, ω2, ω3, I1, I2, I3) onto (p, q, r, Ix, Iy, Iz)."""
    i1, i2, i3 = _ordered_principal_moments(i1_kg_m2, i2_kg_m2, i3_kg_m2)
    omega1 = _finite(omega1_rad_s, "omega1_rad_s")
    omega2 = _finite(omega2_rad_s, "omega2_rad_s")
    omega3 = _finite(omega3_rad_s, "omega3_rad_s")
    return {
        "omega1_rad_s": omega1,
        "omega2_rad_s": omega2,
        "omega3_rad_s": omega3,
        "i1_kg_m2": i1,
        "i2_kg_m2": i2,
        "i3_kg_m2": i3,
        "p_rad_s": omega1,
        "q_rad_s": omega2,
        "r_rad_s": omega3,
        "ix_kg_m2": i1,
        "iy_kg_m2": i2,
        "iz_kg_m2": i3,
        "roll_p_rad_s": omega1,
        "pitch_q_rad_s": omega2,
        "yaw_r_rad_s": omega3,
    }


def tennis_racket_euler_omega_dot(
    omega1_rad_s: float,
    omega2_rad_s: float,
    omega3_rad_s: float,
    *,
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
    tau1_nm: float = 0.0,
    tau2_nm: float = 0.0,
    tau3_nm: float = 0.0,
) -> dict[str, float]:
    """Return ω̇ on video axes by calling ``euler_rigid_body_omega_dot_rhs``.

    Torque defaults are zero. This is a name map, not a second Euler RHS.
    """
    mapped = video_axes_to_body_rates(
        omega1_rad_s,
        omega2_rad_s,
        omega3_rad_s,
        i1_kg_m2=i1_kg_m2,
        i2_kg_m2=i2_kg_m2,
        i3_kg_m2=i3_kg_m2,
    )
    tau1 = _finite(tau1_nm, "tau1_nm")
    tau2 = _finite(tau2_nm, "tau2_nm")
    tau3 = _finite(tau3_nm, "tau3_nm")
    rhs = euler_rigid_body_omega_dot_rhs(
        mapped["p_rad_s"],
        mapped["q_rad_s"],
        mapped["r_rad_s"],
        tau1,
        tau2,
        tau3,
        ix_kg_m2=mapped["ix_kg_m2"],
        iy_kg_m2=mapped["iy_kg_m2"],
        iz_kg_m2=mapped["iz_kg_m2"],
    )
    residual = euler_rigid_body_residual(
        mapped["p_rad_s"],
        mapped["q_rad_s"],
        mapped["r_rad_s"],
        rhs["p_dot_rad_s2"],
        rhs["q_dot_rad_s2"],
        rhs["r_dot_rad_s2"],
        tau1,
        tau2,
        tau3,
        ix_kg_m2=mapped["ix_kg_m2"],
        iy_kg_m2=mapped["iy_kg_m2"],
        iz_kg_m2=mapped["iz_kg_m2"],
    )
    out = dict(mapped)
    out.update(
        {
            "omega1_dot_rad_s2": rhs["p_dot_rad_s2"],
            "omega2_dot_rad_s2": rhs["q_dot_rad_s2"],
            "omega3_dot_rad_s2": rhs["r_dot_rad_s2"],
            "p_dot_rad_s2": rhs["p_dot_rad_s2"],
            "q_dot_rad_s2": rhs["q_dot_rad_s2"],
            "r_dot_rad_s2": rhs["r_dot_rad_s2"],
            "tau1_nm": tau1,
            "tau2_nm": tau2,
            "tau3_nm": tau3,
            "tau_x_nm": tau1,
            "tau_y_nm": tau2,
            "tau_z_nm": tau3,
            "residual_norm_nm": residual["residual_norm_nm"],
        }
    )
    return out


def intermediate_axis_growth_rate(
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
    omega_rad_s: float = VIDEO_OMEGA_RAD_S,
) -> float:
    """Return λ = |ω| sqrt((I2−I1)(I3−I2)/(I1 I3)) for spin about axis 2.

    Requires positive, strictly ordered ``I1 < I2 < I3``. For the stable
    min and max axes, use ``principal_axis_spin_stability`` (growth-rate
    squared is negative; reported growth rate is zero).
    """
    i1, i2, i3 = _ordered_principal_moments(i1_kg_m2, i2_kg_m2, i3_kg_m2)
    omega = _finite(omega_rad_s, "omega_rad_s")
    fraction = (i2 - i1) * (i3 - i2) / (i1 * i3)
    return abs(omega) * math.sqrt(fraction)


def principal_axis_spin_stability(
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
    omega_rad_s: float = VIDEO_OMEGA_RAD_S,
    *,
    spin_axis: int = 2,
) -> dict[str, float]:
    """Return linearized σ² and growth for torque-free spin about one principal axis.

    ``growth_rate_s_inv`` is ``sqrt(σ²)`` when ``σ² > 0`` (unstable) and 0
    when ``σ² ≤ 0`` (stable min/max: oscillatory or no exponential growth).
    """
    i1, i2, i3 = _ordered_principal_moments(i1_kg_m2, i2_kg_m2, i3_kg_m2)
    omega = _finite(omega_rad_s, "omega_rad_s")
    axis = _spin_axis(spin_axis)
    omega_sq = omega * omega
    if axis == 1:
        sigma_sq = omega_sq * (i3 - i1) * (i1 - i2) / (i2 * i3)
    elif axis == 2:
        sigma_sq = omega_sq * (i2 - i1) * (i3 - i2) / (i1 * i3)
    else:
        sigma_sq = omega_sq * (i2 - i3) * (i3 - i1) / (i1 * i2)
    unstable = sigma_sq > 0.0
    growth = math.sqrt(sigma_sq) if unstable else 0.0
    return {
        "i1_kg_m2": i1,
        "i2_kg_m2": i2,
        "i3_kg_m2": i3,
        "omega_rad_s": omega,
        "spin_axis": float(axis),
        "growth_rate_squared_s_inv2": sigma_sq,
        "growth_rate_s_inv": growth,
        "lambda_s_inv": growth,
        "unstable": 1.0 if unstable else 0.0,
        "stable": 0.0 if unstable else 1.0,
    }


def torque_free_angular_momentum(
    omega1_rad_s: float,
    omega2_rad_s: float,
    omega3_rad_s: float,
    *,
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
) -> dict[str, float]:
    """Return principal-axis L = (I1 ω1, I2 ω2, I3 ω3) and |L|², |L|."""
    mapped = video_axes_to_body_rates(
        omega1_rad_s,
        omega2_rad_s,
        omega3_rad_s,
        i1_kg_m2=i1_kg_m2,
        i2_kg_m2=i2_kg_m2,
        i3_kg_m2=i3_kg_m2,
    )
    l1 = mapped["i1_kg_m2"] * mapped["omega1_rad_s"]
    l2 = mapped["i2_kg_m2"] * mapped["omega2_rad_s"]
    l3 = mapped["i3_kg_m2"] * mapped["omega3_rad_s"]
    l_sq = l1 * l1 + l2 * l2 + l3 * l3
    out = dict(mapped)
    out.update(
        {
            "l1_kg_m2_s": l1,
            "l2_kg_m2_s": l2,
            "l3_kg_m2_s": l3,
            "l_squared_kg2_m4_s2": l_sq,
            "l_magnitude_kg_m2_s": math.sqrt(l_sq),
        }
    )
    return out


def torque_free_rotational_energy_j(
    omega1_rad_s: float,
    omega2_rad_s: float,
    omega3_rad_s: float,
    *,
    i1_kg_m2: float = VIDEO_I1_KG_M2,
    i2_kg_m2: float = VIDEO_I2_KG_M2,
    i3_kg_m2: float = VIDEO_I3_KG_M2,
    mass_kg: float = 1.0,
) -> dict[str, float]:
    """Return rotational KE from ``rigid_body_kinetic_energy_j`` at zero linear velocity.

    Mass is unused for the rotational term; it is passed through so the
    existing kinetic-energy API can reject a non-positive mass.
    """
    mapped = video_axes_to_body_rates(
        omega1_rad_s,
        omega2_rad_s,
        omega3_rad_s,
        i1_kg_m2=i1_kg_m2,
        i2_kg_m2=i2_kg_m2,
        i3_kg_m2=i3_kg_m2,
    )
    energy = rigid_body_kinetic_energy_j(
        0.0,
        0.0,
        0.0,
        mapped["p_rad_s"],
        mapped["q_rad_s"],
        mapped["r_rad_s"],
        mass_kg=mass_kg,
        ix_kg_m2=mapped["ix_kg_m2"],
        iy_kg_m2=mapped["iy_kg_m2"],
        iz_kg_m2=mapped["iz_kg_m2"],
    )
    out = dict(mapped)
    out.update(
        {
            "mass_kg": energy["mass_kg"],
            "translational_ke_j": energy["translational_ke_j"],
            "rotational_ke_j": energy["rotational_ke_j"],
            "kinetic_energy_j": energy["kinetic_energy_j"],
        }
    )
    return out
