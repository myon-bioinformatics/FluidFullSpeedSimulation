"""Continuous-exponent sweep for central-force orbits (github.io #1114).

The workshop topic compares the inverse-square ellipse (``n = 2``) with
the inverse-cube spiral fall (``n = 3``) at one initial condition.  The
closed form ``r(theta)`` exists only for those two exponents (SSIS owns
it); every exponent between them is numerical, which is this layer.
This module runs the frozen ``central_force_sim`` integrator unchanged
at a ladder of exponents between two endpoints, all from the same
initial condition, and reports per exponent whether the run completed,
fell below the fall radius, or escaped, together with the sampled
radius range and the conservation drift the integrator recorded.

The transition bracket is an observation, not a theorem: it is the
last non-fallen exponent and the first fallen exponent in the ladder
actually run, at the stated duration and step count.  A longer
duration can move it, because a slow spiral needs time to fall.
Energy drift near the fall radius is large in absolute terms because
the potential itself is steep there; read it beside the initial
energy, not as a standalone accuracy claim.
"""

from typing import Any

from .central_force_sim import simulate_central_force
from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int

_OUTCOME_CODE = {"escaped": -1, "completed": 0, "fallen": 1}
_MAX_EXPONENTS = 201


def simulate_central_force_exponent_sweep(
    duration_s: float = 6.0,
    steps: int = 6000,
    *,
    exponent_min: float = 2.0,
    exponent_max: float = 3.0,
    exponent_count: int = 21,
    k: float = 1.0,
    r0_m: float = 1.0,
    vr0_mps: float = 0.0,
    v_perp0_mps: float = 0.5,
    fall_radius_m: float = 0.01,
    escape_radius_m: float = 100.0,
) -> dict[str, Any]:
    """Sweep the force exponent at one fixed initial condition.

    ``steps`` is the nominal step count handed to each exponent's run,
    exactly as in ``simulate_central_force``.  Sampled radius extrema
    come from 121 kept samples per run, so they bracket the true
    periapsis/apoapsis only to sampling resolution.  ``samples`` rows
    are numeric apart from ``outcome`` so the workshop can draw the
    sweep directly: exponent on one axis, final/sampled-minimum radius
    and the fallen flag on the other.
    """
    duration = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    lo = validate_finite(exponent_min, "exponent_min", positive=True)
    hi = validate_finite(exponent_max, "exponent_max", positive=True)
    count = validate_positive_int(exponent_count, "exponent_count")
    if hi < lo:
        raise ValueError("exponent_max must be >= exponent_min")
    if count > _MAX_EXPONENTS:
        raise ValueError(f"exponent_count must be <= {_MAX_EXPONENTS}")
    if count == 1 and hi != lo:
        raise ValueError("exponent_count=1 needs exponent_min == exponent_max")

    exponents = [lo] if count == 1 else [
        lo + (hi - lo) * i / (count - 1) for i in range(count)
    ]
    rows: list[dict[str, Any]] = []
    for exponent in exponents:
        run = simulate_central_force(
            duration,
            n_steps,
            exponent=exponent,
            k=k,
            r0_m=r0_m,
            vr0_mps=vr0_mps,
            v_perp0_mps=v_perp0_mps,
            fall_radius_m=fall_radius_m,
            escape_radius_m=escape_radius_m,
            sample_count=121,
        )
        radii = [sample["radius_m"] for sample in run["samples"]]
        rows.append({
            "exponent": exponent,
            "outcome": run["outcome"],
            "outcome_code": _OUTCOME_CODE[run["outcome"]],
            "fallen": 1 if run["outcome"] == "fallen" else 0,
            "time_s": run["time_s"],
            "final_radius_m": run["radius_m"],
            "sampled_min_radius_m": min(radii) if radii else run["radius_m"],
            "sampled_max_radius_m": max(radii) if radii else run["radius_m"],
            "initial_energy_j_per_kg": run["initial_energy_j_per_kg"],
            "max_energy_error_j_per_kg": run["max_energy_error_j_per_kg"],
            "max_angular_momentum_error_m2_s":
                run["max_angular_momentum_error_m2_s"],
            "steps_taken": run["steps_taken"],
        })

    first_fallen = next((r for r in rows if r["fallen"]), None)
    bracket = None
    if first_fallen is not None:
        before = [r for r in rows
                  if r["exponent"] < first_fallen["exponent"] and not r["fallen"]]
        if before:
            bracket = {
                "last_not_fallen_exponent": before[-1]["exponent"],
                "first_fallen_exponent": first_fallen["exponent"],
            }
    return {
        "duration_s": duration,
        "steps": n_steps,
        "exponent_min": lo,
        "exponent_max": hi,
        "exponent_count": count,
        "fallen_count": sum(r["fallen"] for r in rows),
        "completed_count": sum(r["outcome"] == "completed" for r in rows),
        "escaped_count": sum(r["outcome"] == "escaped" for r in rows),
        "first_fallen_exponent":
            first_fallen["exponent"] if first_fallen else None,
        "transition_bracket": bracket,
        "samples": numbered_observations(rows),
    }
