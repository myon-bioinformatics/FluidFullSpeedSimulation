"""Physics closed forms for 6DOF rigid-body body-frame twist (stdlib only).

Owns surge/sway/heave + roll/pitch/yaw naming with SI units, principal-axis
kinetic energy, Euler's rigid-body residual/RHS, and ZYX (aircraft) body-rate
↔ Euler-angle-rate kinematics. Still-panel samples use prescribed sinusoidal
twist with closed-form integrals — no ODE integrator and no animation.

Pure DOF counting, SO(3)/SE(3) identities, and body↔inertial frame algebra
belong in Aoi. Discrete sim acceptance and still projections belong in
FluidFullSpeedSimulation. Quaternion algebra and unit-circle trig guides are
not duplicated here.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

# Reject ZYX inverse kinematics when |cos θ| is below this (gimbal lock).
_GIMBAL_LOCK_COS_MIN = 1.0e-12


def body_linear_rates_mps(
    surge_u_mps: float,
    sway_v_mps: float,
    heave_w_mps: float,
) -> dict[str, float]:
    """Return body-frame linear rates (u, v, w) with surge/sway/heave names [m/s]."""
    u = _finite(surge_u_mps, "surge_u_mps")
    v = _finite(sway_v_mps, "sway_v_mps")
    w = _finite(heave_w_mps, "heave_w_mps")
    return {
        "surge_u_mps": u,
        "sway_v_mps": v,
        "heave_w_mps": w,
        "u_mps": u,
        "v_mps": v,
        "w_mps": w,
        "speed_mps": math.sqrt(u * u + v * v + w * w),
    }


def body_angular_rates_rad_s(
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
) -> dict[str, float]:
    """Return body-frame angular rates (p, q, r) with roll/pitch/yaw names [rad/s]."""
    p = _finite(roll_p_rad_s, "roll_p_rad_s")
    q = _finite(pitch_q_rad_s, "pitch_q_rad_s")
    r = _finite(yaw_r_rad_s, "yaw_r_rad_s")
    return {
        "roll_p_rad_s": p,
        "pitch_q_rad_s": q,
        "yaw_r_rad_s": r,
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
        "spin_rate_rad_s": math.sqrt(p * p + q * q + r * r),
    }


def body_twist_map(
    surge_u_mps: float,
    sway_v_mps: float,
    heave_w_mps: float,
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
) -> dict[str, float]:
    """Combine body-frame linear and angular rates into one physics units map."""
    linear = body_linear_rates_mps(surge_u_mps, sway_v_mps, heave_w_mps)
    angular = body_angular_rates_rad_s(roll_p_rad_s, pitch_q_rad_s, yaw_r_rad_s)
    out = dict(linear)
    out.update(angular)
    return out


def _principal_inertia(
    ix_kg_m2: float,
    iy_kg_m2: float,
    iz_kg_m2: float,
) -> tuple[float, float, float]:
    return (
        _finite(ix_kg_m2, "ix_kg_m2", positive=True),
        _finite(iy_kg_m2, "iy_kg_m2", positive=True),
        _finite(iz_kg_m2, "iz_kg_m2", positive=True),
    )


def rigid_body_kinetic_energy_j(
    surge_u_mps: float,
    sway_v_mps: float,
    heave_w_mps: float,
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
    *,
    mass_kg: float = 1.0,
    ix_kg_m2: float = 1.0,
    iy_kg_m2: float = 1.0,
    iz_kg_m2: float = 1.0,
) -> dict[str, float]:
    """Return T = ½ m |v|² + ½ ω · (I ω) for principal inertia I = diag(Ix,Iy,Iz)."""
    linear = body_linear_rates_mps(surge_u_mps, sway_v_mps, heave_w_mps)
    angular = body_angular_rates_rad_s(roll_p_rad_s, pitch_q_rad_s, yaw_r_rad_s)
    m = _finite(mass_kg, "mass_kg", positive=True)
    ix, iy, iz = _principal_inertia(ix_kg_m2, iy_kg_m2, iz_kg_m2)
    u, v, w = linear["u_mps"], linear["v_mps"], linear["w_mps"]
    p, q, r = angular["p_rad_s"], angular["q_rad_s"], angular["r_rad_s"]
    ke_trans = 0.5 * m * (u * u + v * v + w * w)
    ke_rot = 0.5 * (ix * p * p + iy * q * q + iz * r * r)
    return {
        "mass_kg": m,
        "ix_kg_m2": ix,
        "iy_kg_m2": iy,
        "iz_kg_m2": iz,
        "translational_ke_j": ke_trans,
        "rotational_ke_j": ke_rot,
        "kinetic_energy_j": ke_trans + ke_rot,
        "u_mps": u,
        "v_mps": v,
        "w_mps": w,
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
    }


def euler_rigid_body_residual(
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
    p_dot_rad_s2: float,
    q_dot_rad_s2: float,
    r_dot_rad_s2: float,
    tau_x_nm: float,
    tau_y_nm: float,
    tau_z_nm: float,
    *,
    ix_kg_m2: float = 1.0,
    iy_kg_m2: float = 1.0,
    iz_kg_m2: float = 1.0,
) -> dict[str, float]:
    """Residual of I ω̇ + ω × (I ω) − τ on principal axes [N·m].

    Components are zero when Euler's equations hold. This is not a timestepping
    simulator — callers supply ω, ω̇ and τ.
    """
    p = _finite(roll_p_rad_s, "roll_p_rad_s")
    q = _finite(pitch_q_rad_s, "pitch_q_rad_s")
    r = _finite(yaw_r_rad_s, "yaw_r_rad_s")
    p_dot = _finite(p_dot_rad_s2, "p_dot_rad_s2")
    q_dot = _finite(q_dot_rad_s2, "q_dot_rad_s2")
    r_dot = _finite(r_dot_rad_s2, "r_dot_rad_s2")
    tx = _finite(tau_x_nm, "tau_x_nm")
    ty = _finite(tau_y_nm, "tau_y_nm")
    tz = _finite(tau_z_nm, "tau_z_nm")
    ix, iy, iz = _principal_inertia(ix_kg_m2, iy_kg_m2, iz_kg_m2)

    # ω × (I ω) = ((Iz−Iy) q r, (Ix−Iz) r p, (Iy−Ix) p q)
    rx = ix * p_dot + (iz - iy) * q * r - tx
    ry = iy * q_dot + (ix - iz) * r * p - ty
    rz = iz * r_dot + (iy - ix) * p * q - tz
    return {
        "residual_x_nm": rx,
        "residual_y_nm": ry,
        "residual_z_nm": rz,
        "residual_norm_nm": math.sqrt(rx * rx + ry * ry + rz * rz),
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
        "p_dot_rad_s2": p_dot,
        "q_dot_rad_s2": q_dot,
        "r_dot_rad_s2": r_dot,
        "tau_x_nm": tx,
        "tau_y_nm": ty,
        "tau_z_nm": tz,
        "ix_kg_m2": ix,
        "iy_kg_m2": iy,
        "iz_kg_m2": iz,
    }


def euler_rigid_body_omega_dot_rhs(
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
    tau_x_nm: float = 0.0,
    tau_y_nm: float = 0.0,
    tau_z_nm: float = 0.0,
    *,
    ix_kg_m2: float = 1.0,
    iy_kg_m2: float = 1.0,
    iz_kg_m2: float = 1.0,
) -> dict[str, float]:
    """Return ω̇ = I⁻¹ (τ − ω × (I ω)) on principal axes [rad/s²]."""
    p = _finite(roll_p_rad_s, "roll_p_rad_s")
    q = _finite(pitch_q_rad_s, "pitch_q_rad_s")
    r = _finite(yaw_r_rad_s, "yaw_r_rad_s")
    tx = _finite(tau_x_nm, "tau_x_nm")
    ty = _finite(tau_y_nm, "tau_y_nm")
    tz = _finite(tau_z_nm, "tau_z_nm")
    ix, iy, iz = _principal_inertia(ix_kg_m2, iy_kg_m2, iz_kg_m2)

    p_dot = (tx - (iz - iy) * q * r) / ix
    q_dot = (ty - (ix - iz) * r * p) / iy
    r_dot = (tz - (iy - ix) * p * q) / iz
    residual = euler_rigid_body_residual(
        p,
        q,
        r,
        p_dot,
        q_dot,
        r_dot,
        tx,
        ty,
        tz,
        ix_kg_m2=ix,
        iy_kg_m2=iy,
        iz_kg_m2=iz,
    )
    return {
        "p_dot_rad_s2": p_dot,
        "q_dot_rad_s2": q_dot,
        "r_dot_rad_s2": r_dot,
        "tau_x_nm": tx,
        "tau_y_nm": ty,
        "tau_z_nm": tz,
        "ix_kg_m2": ix,
        "iy_kg_m2": iy,
        "iz_kg_m2": iz,
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
        "residual_norm_nm": residual["residual_norm_nm"],
    }


def _reject_gimbal_lock(theta_rad: float) -> float:
    theta = _finite(theta_rad, "theta_rad")
    if abs(math.cos(theta)) < _GIMBAL_LOCK_COS_MIN:
        raise ValueError("gimbal lock: |θ| too close to π/2 for ZYX inverse kinematics")
    return theta


def body_rates_from_zyx_euler_rates(
    phi_dot_rad_s: float,
    theta_dot_rad_s: float,
    psi_dot_rad_s: float,
    *,
    phi_rad: float,
    theta_rad: float,
) -> dict[str, float]:
    """Map ZYX Euler-angle rates (φ̇, θ̇, ψ̇) to body rates (p, q, r).

    Aircraft convention: yaw ψ about Z, pitch θ about Y, roll φ about X
    (intrinsic ZYX). Forward map is defined for all finite θ; inverse rejects
    gimbal lock separately.
    """
    phi = _finite(phi_rad, "phi_rad")
    theta = _finite(theta_rad, "theta_rad")
    phi_dot = _finite(phi_dot_rad_s, "phi_dot_rad_s")
    theta_dot = _finite(theta_dot_rad_s, "theta_dot_rad_s")
    psi_dot = _finite(psi_dot_rad_s, "psi_dot_rad_s")
    sin_phi, cos_phi = math.sin(phi), math.cos(phi)
    sin_th, cos_th = math.sin(theta), math.cos(theta)
    p = phi_dot - psi_dot * sin_th
    q = theta_dot * cos_phi + psi_dot * cos_th * sin_phi
    r = -theta_dot * sin_phi + psi_dot * cos_th * cos_phi
    return {
        "phi_rad": phi,
        "theta_rad": theta,
        "phi_dot_rad_s": phi_dot,
        "theta_dot_rad_s": theta_dot,
        "psi_dot_rad_s": psi_dot,
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
        "roll_p_rad_s": p,
        "pitch_q_rad_s": q,
        "yaw_r_rad_s": r,
    }


def zyx_euler_rates_from_body_rates(
    roll_p_rad_s: float,
    pitch_q_rad_s: float,
    yaw_r_rad_s: float,
    *,
    phi_rad: float,
    theta_rad: float,
) -> dict[str, float]:
    """Map body rates (p, q, r) to ZYX Euler-angle rates (φ̇, θ̇, ψ̇).

    Rejects gimbal lock when |cos θ| is below a tiny threshold (|θ| → π/2).
    """
    p = _finite(roll_p_rad_s, "roll_p_rad_s")
    q = _finite(pitch_q_rad_s, "pitch_q_rad_s")
    r = _finite(yaw_r_rad_s, "yaw_r_rad_s")
    phi = _finite(phi_rad, "phi_rad")
    theta = _reject_gimbal_lock(theta_rad)
    sin_phi, cos_phi = math.sin(phi), math.cos(phi)
    cos_th = math.cos(theta)
    tan_th = math.sin(theta) / cos_th
    phi_dot = p + (q * sin_phi + r * cos_phi) * tan_th
    theta_dot = q * cos_phi - r * sin_phi
    psi_dot = (q * sin_phi + r * cos_phi) / cos_th
    return {
        "phi_rad": phi,
        "theta_rad": theta,
        "p_rad_s": p,
        "q_rad_s": q,
        "r_rad_s": r,
        "phi_dot_rad_s": phi_dot,
        "theta_dot_rad_s": theta_dot,
        "psi_dot_rad_s": psi_dot,
    }


def _sinusoid_state(amplitude: float, omega: float, time_s: float, phase: float) -> tuple[float, float]:
    """Return (value, time-integral from 0) for A sin(ω t + φ) with ω ≠ 0.

    ∫_0^t A sin(ω s + φ) ds = (A/ω) (cos φ − cos(ω t + φ)).
    """
    value = amplitude * math.sin(omega * time_s + phase)
    integral = (amplitude / omega) * (math.cos(phase) - math.cos(omega * time_s + phase))
    return value, integral


def six_dof_sinusoidal_twist_samples(
    *,
    times_s: tuple[float, ...] | list[float] = (0.0, 0.25, 0.5, 0.75, 1.0),
    omega_rad_s: float = 2.0 * math.pi,
    u_amp_mps: float = 1.0,
    v_amp_mps: float = 0.5,
    w_amp_mps: float = 0.25,
    p_amp_rad_s: float = 0.2,
    q_amp_rad_s: float = 0.1,
    r_amp_rad_s: float = 0.05,
    phase_rad: float = 0.0,
    mass_kg: float = 1.0,
    ix_kg_m2: float = 2.0,
    iy_kg_m2: float = 3.0,
    iz_kg_m2: float = 4.0,
) -> list[dict[str, float]]:
    """Sample pose + twist rows for still panels under prescribed sinusoidal twist.

    Body rates (u,v,w,p,q,r) = amp · sin(ω t + φ). Body-path position and
    principal-axis angles are the closed-form integrals of those rates from
    t = 0 (identity start). This is pure kinematics for panel rows — not an
    inertial SE(3) free-motion trajectory and not an ODE solve. Attitude for
    the ZYX rate map is taken as the integrated (φ,θ,ψ); |θ| must stay clear
    of gimbal lock for the optional Euler-rate columns.
    """
    if type(times_s) not in (list, tuple) or not times_s:
        raise ValueError("times_s must be a nonempty list or tuple")
    omega = _finite(omega_rad_s, "omega_rad_s", positive=True)
    phase = _finite(phase_rad, "phase_rad")
    u_amp = _finite(u_amp_mps, "u_amp_mps")
    v_amp = _finite(v_amp_mps, "v_amp_mps")
    w_amp = _finite(w_amp_mps, "w_amp_mps")
    p_amp = _finite(p_amp_rad_s, "p_amp_rad_s")
    q_amp = _finite(q_amp_rad_s, "q_amp_rad_s")
    r_amp = _finite(r_amp_rad_s, "r_amp_rad_s")
    m = _finite(mass_kg, "mass_kg", positive=True)
    ix, iy, iz = _principal_inertia(ix_kg_m2, iy_kg_m2, iz_kg_m2)

    rows: list[dict[str, float]] = []
    for raw_t in times_s:
        t = _finite(raw_t, "time_s", nonnegative=True)
        u, x = _sinusoid_state(u_amp, omega, t, phase)
        v, y = _sinusoid_state(v_amp, omega, t, phase)
        w, z = _sinusoid_state(w_amp, omega, t, phase)
        p, phi = _sinusoid_state(p_amp, omega, t, phase)
        q, theta = _sinusoid_state(q_amp, omega, t, phase)
        r, psi = _sinusoid_state(r_amp, omega, t, phase)
        energy = rigid_body_kinetic_energy_j(
            u,
            v,
            w,
            p,
            q,
            r,
            mass_kg=m,
            ix_kg_m2=ix,
            iy_kg_m2=iy,
            iz_kg_m2=iz,
        )
        twist = body_twist_map(u, v, w, p, q, r)
        # Near-identity body-rate ≈ Euler-rate path used for the integrated
        # angles; report exact ZYX Euler rates from the current (φ,θ) pose.
        euler = zyx_euler_rates_from_body_rates(p, q, r, phi_rad=phi, theta_rad=theta)
        row = {
            "time_s": t,
            "x_m": x,
            "y_m": y,
            "z_m": z,
            "phi_rad": phi,
            "theta_rad": theta,
            "psi_rad": psi,
            "kinetic_energy_j": energy["kinetic_energy_j"],
            "translational_ke_j": energy["translational_ke_j"],
            "rotational_ke_j": energy["rotational_ke_j"],
            "phi_dot_rad_s": euler["phi_dot_rad_s"],
            "theta_dot_rad_s": euler["theta_dot_rad_s"],
            "psi_dot_rad_s": euler["psi_dot_rad_s"],
        }
        row.update(twist)
        rows.append(row)
    return rows
