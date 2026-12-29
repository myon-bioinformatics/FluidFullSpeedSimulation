"""Discrete time-stepping & area-conservation check for the 2019 UTokyo inverted pendulum.

Integrates the linearized equation of motion l * theta'' = g * theta - a(t)
using midpoint / velocity-Verlet steps for a two-phase cosine angle target
(theta0 -> -theta1 -> 0) and checks the cart velocity-area cancellation
when theta1 = theta0 * T1 / (T1 + T2).
"""

from __future__ import annotations

import math

from fluidlib.exam_science_common import STANDARD_GRAVITY_MPS2


def simulate_inverted_pendulum(
    theta0: float,
    length: float,
    *,
    theta1: float | None = None,
    g: float = STANDARD_GRAVITY_MPS2,
    half_period: float = 0.5,
    steps_per_phase: int = 100,
) -> dict:
    """Integrate cart velocity and rod angle over 2 * half_period."""
    if theta0 <= 0 or length <= 0 or g <= 0 or half_period <= 0 or steps_per_phase < 4:
        raise ValueError("invalid physical or discretization parameters")
    if theta1 is None:
        theta1 = 0.5 * theta0

    dt = half_period / steps_per_phase
    omega = math.pi / half_period

    # The two phases have fixed coefficients. Share one cosine evaluation
    # between angle and angular acceleration at each midpoint.
    omega_sq = omega ** 2
    c1, a1 = 0.5 * (theta0 - theta1), 0.5 * (theta0 + theta1)
    c2 = a2 = -0.5 * theta1

    def accel_at(t: float) -> float:
        if t <= half_period:
            center, amplitude, tau = c1, a1, t
        else:
            center, amplitude, tau = c2, a2, t - half_period
        cosine = math.cos(omega * tau)
        th = center + amplitude * cosine
        th_dd = -amplitude * omega_sq * cosine
        return g * th - length * th_dd

    # Midpoint integration of cart velocity and rod state
    th = float(theta0)
    th_dot = 0.0
    v_cart = 0.0
    x_cart = 0.0

    for step in range(2 * steps_per_phase):
        t_mid = (step + 0.5) * dt
        a_mid = accel_at(t_mid)
        v_cart_next = v_cart + a_mid * dt
        x_cart += 0.5 * (v_cart + v_cart_next) * dt
        v_cart = v_cart_next

        # Midpoint step for rod: theta'' = (g * theta - a) / length
        th_mid = th + 0.5 * dt * th_dot
        th_dot_mid = th_dot + 0.5 * dt * ((g * th - a_mid) / length)
        th += dt * th_dot_mid
        th_dot += dt * ((g * th_mid - a_mid) / length)

    return {
        "theta0": theta0,
        "theta1": theta1,
        "steps_per_phase": steps_per_phase,
        "final_theta": th,
        "final_theta_dot": th_dot,
        "final_cart_vel": v_cart,
        "final_cart_pos": x_cart,
    }
