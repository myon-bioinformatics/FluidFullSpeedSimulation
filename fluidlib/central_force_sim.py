"""Variable-exponent central-force simulation (github.io #1114, FFS layer).

Attractive acceleration ``-k / r**n`` toward the origin, integrated with
velocity Verlet.  ``n = 2`` is the Kepler case already covered by the
frozen ``kepler_orbit_sim``; ``n = 3`` spirals into the centre for the
same initial conditions (closed form in SSIS
``inverse_cube_orbit_reference``).  Other exponents have no elementary
``r(theta)`` and live here on the numerical side.

Near ``r -> 0`` the local dynamical time ``sqrt(r**(n+1) / k)`` shrinks,
so each step is capped at a fixed fraction of it (adaptive sub-stepping)
and the run stops as ``fallen`` below ``fall_radius_m`` instead of
dividing by a vanishing radius.  Energy (potential ``-k/((n-1) r**(n-1))``,
``k ln r`` for ``n = 1``) and angular momentum drift are recorded.
"""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_nonnegative_int, validate_positive_int

_MAX_STEPS = 2_000_000


def _potential(r: float, k: float, n: float) -> float:
    if n == 1.0:
        return k * math.log(r)
    return -k / ((n - 1.0) * r ** (n - 1.0))


def simulate_central_force(
    duration_s: float = 6.0,
    steps: int = 3000,
    *,
    exponent: float = 3.0,
    k: float = 1.0,
    r0_m: float = 1.0,
    vr0_mps: float = 0.0,
    v_perp0_mps: float = 0.5,
    fall_radius_m: float = 0.01,
    escape_radius_m: float = 100.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate ``-k/r**exponent`` motion from ``(r0, 0)``.

    ``steps`` sets the nominal step ``duration_s / steps``; adaptive
    sub-steps near the centre may take more (reported as
    ``steps_taken``).  Outcome is ``fallen`` / ``escaped`` / ``completed``.
    """
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n = validate_finite(exponent, "exponent", positive=True)
    kk = validate_finite(k, "k", positive=True)
    x = validate_finite(r0_m, "r0_m", positive=True)
    y = 0.0
    vx = validate_finite(vr0_mps, "vr0_mps")
    vy = validate_finite(v_perp0_mps, "v_perp0_mps")
    r_fall = validate_finite(fall_radius_m, "fall_radius_m", positive=True)
    r_escape = validate_finite(escape_radius_m, "escape_radius_m", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if r_fall >= x:
        raise ValueError("fall_radius_m must be < r0_m")
    if r_escape <= x:
        raise ValueError("escape_radius_m must be > r0_m")

    dt_nominal = t_end / n_steps if t_end else 0.0

    def accel(px: float, py: float) -> tuple[float, float, float]:
        r = math.hypot(px, py)
        scale = -kk / r ** (n + 1.0)
        return scale * px, scale * py, r

    def metrics(px, py, pvx, pvy):
        r = math.hypot(px, py)
        energy = 0.5 * (pvx * pvx + pvy * pvy) + _potential(r, kk, n)
        return r, energy, px * pvy - py * pvx

    r0, e0, h0 = metrics(x, y, vx, vy)
    max_e_err = max_h_err = 0.0
    samples: list[dict[str, float]] = []
    sample_every = (t_end / (n_samples - 1)) if n_samples > 1 else None
    next_sample = 0.0

    def maybe_sample(t, px, py, pvx, pvy):
        nonlocal next_sample
        if not n_samples:
            return
        if n_samples == 1:
            if t >= t_end and not samples:
                pass
            else:
                return
        elif t < next_sample:
            return
        r, energy, h = metrics(px, py, pvx, pvy)
        samples.append({
            "time_s": t, "x_m": px, "y_m": py, "vx_mps": pvx, "vy_mps": pvy,
            "radius_m": r, "specific_energy_j_per_kg": energy,
            "specific_angular_momentum_m2_s": h,
        })
        if sample_every:
            while next_sample <= t:
                next_sample += sample_every

    ax, ay, _ = accel(x, y)
    t = 0.0
    taken = 0
    outcome = "completed"
    maybe_sample(t, x, y, vx, vy)
    while t < t_end:
        r = math.hypot(x, y)
        # Cap the step at 1/50 of the local dynamical time near the centre.
        dt_dyn = math.sqrt(r ** (n + 1.0) / kk) / 50.0
        dt = min(dt_nominal, dt_dyn, t_end - t)
        if dt <= 0.0:
            break
        x += vx * dt + 0.5 * ax * dt * dt
        y += vy * dt + 0.5 * ay * dt * dt
        ax_new, ay_new, r_new = accel(x, y)
        vx += 0.5 * (ax + ax_new) * dt
        vy += 0.5 * (ay + ay_new) * dt
        ax, ay = ax_new, ay_new
        t += dt
        taken += 1
        if taken > _MAX_STEPS:
            raise ValueError("adaptive stepping exceeded the step cap; shorten duration_s")
        _, energy, h = metrics(x, y, vx, vy)
        max_e_err = max(max_e_err, abs(energy - e0))
        max_h_err = max(max_h_err, abs(h - h0))
        maybe_sample(t, x, y, vx, vy)
        if r_new <= r_fall:
            outcome = "fallen"
            break
        vr = (x * vx + y * vy) / r_new
        if r_new >= r_escape and vr > 0.0:
            outcome = "escaped"
            break

    r_f, e_f, h_f = metrics(x, y, vx, vy)
    return {
        "duration_s": t_end,
        "time_s": t,
        "steps": n_steps,
        "steps_taken": taken,
        "exponent": n,
        "outcome": outcome,
        "x_m": x, "y_m": y, "vx_mps": vx, "vy_mps": vy,
        "radius_m": r_f,
        "initial_radius_m": r0,
        "initial_energy_j_per_kg": e0,
        "specific_energy_j_per_kg": e_f,
        "max_energy_error_j_per_kg": max_e_err,
        "initial_angular_momentum_m2_s": h0,
        "specific_angular_momentum_m2_s": h_f,
        "max_angular_momentum_error_m2_s": max_h_err,
        "samples": numbered_observations(samples),
    }
