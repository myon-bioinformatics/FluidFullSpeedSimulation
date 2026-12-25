"""Discrete-time RK4 simulation for carrier-mediated facilitated membrane transport."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_facilitated_transport(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    vol_out_l: float = 1.0,
    vol_in_l: float = 1.0,
    c_out_0: float = 2.0,
    c_in_0: float = 0.0,
    j_max: float = 0.5,
    k_t: float = 0.4,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-compartment carrier-mediated facilitated diffusion via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    v_out = validate_finite(vol_out_l, "vol_out_l", positive=True)
    v_in = validate_finite(vol_in_l, "vol_in_l", positive=True)
    cout = validate_finite(c_out_0, "c_out_0", nonnegative=True)
    cin = validate_finite(c_in_0, "c_in_0", nonnegative=True)
    jmax = validate_finite(j_max, "j_max", positive=True)
    kt = validate_finite(k_t, "k_t", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    m_tot = v_out * cout + v_in * cin
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _flux(so: float, si: float) -> float:
        so_c = max(so, 0.0)
        si_c = max(si, 0.0)
        return jmax * ((so_c / (kt + so_c)) - (si_c / (kt + si_c)))

    def _deriv(so: float, si: float) -> tuple[float, float]:
        j = _flux(so, si)
        return -j / v_out, j / v_in

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "c_out": cout, "c_in": cin, "net_flux": _flux(cout, cin)})

    for step in range(1, n_steps + 1):
        cout, cin = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (cout, cin), dt)

        max_mass_error = max(max_mass_error, abs((v_out * cout + v_in * cin) - m_tot))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "c_out": cout,
                    "c_in": cin,
                    "net_flux": _flux(cout, cin),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_out": cout,
        "c_in": cin,
        "net_flux": _flux(cout, cin),
        "max_mass_error": max_mass_error,
        "samples": numbered_observations(samples),
    }
