"""Composable plasma-hub multi-organ physiological network simulation (RK4)."""

from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def perfusion_exchange_rates(
    *,
    flow_l_per_min: float,
    plasma_volume_l: float,
    organ_volume_l: float,
    organ_to_plasma_partition: float = 1.0,
) -> dict[str, float]:
    """Convert a well-mixed perfusion path to organ exchange rates in min⁻¹.

    Solute enters at flow times plasma concentration and returns at flow
    times organ concentration divided by the organ-to-plasma partition.
    Merge the returned coefficients into an organ's specification.
    """
    flow = validate_finite(flow_l_per_min, "flow_l_per_min", nonnegative=True)
    plasma_volume = validate_finite(plasma_volume_l, "plasma_volume_l", positive=True)
    organ_volume = validate_finite(organ_volume_l, "organ_volume_l", positive=True)
    partition = validate_finite(organ_to_plasma_partition, "organ_to_plasma_partition", positive=True)
    effective_volume = validate_finite(organ_volume * partition, "effective organ volume", positive=True)
    return {
        "from_plasma_rate": validate_finite(flow / plasma_volume, "from_plasma_rate"),
        "to_plasma_rate": validate_finite(flow / effective_volume, "to_plasma_rate"),
    }


def default_human_organ_network() -> dict[str, dict[str, float]]:
    """Return baseline multi-organ nodes (kidney, liver, skin, lung) connected via plasma."""
    return {
        "kidney": {
            "initial_amount": 0.5,
            "production_rate": 0.0,
            "clearance_rate": 0.25,
            "from_plasma_rate": 0.4,
            "to_plasma_rate": 0.3,
        },
        "liver": {
            "initial_amount": 1.0,
            "production_rate": 0.3,
            "clearance_rate": 0.15,
            "from_plasma_rate": 0.35,
            "to_plasma_rate": 0.2,
        },
        "skin": {
            "initial_amount": 0.2,
            "production_rate": 0.1,
            "clearance_rate": 0.02,
            "from_plasma_rate": 0.15,
            "to_plasma_rate": 0.12,
        },
        "lung": {
            "initial_amount": 0.3,
            "production_rate": 0.0,
            "clearance_rate": 0.01,
            "from_plasma_rate": 0.5,
            "to_plasma_rate": 0.48,
        },
    }


def simulate_organ_network(
    duration_min: float = 120.0,
    steps: int = 1200,
    *,
    plasma_initial_amount: float = 2.0,
    plasma_production_rate: float = 0.0,
    plasma_clearance_rate: float = 0.0,
    organs: dict[str, dict[str, float]] | None = None,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate coupled multi-organ solute exchange and clearance via RK4."""
    t_end = validate_finite(duration_min, "duration_min", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a_p = validate_finite(plasma_initial_amount, "plasma_initial_amount", nonnegative=True)
    p_prod = validate_finite(plasma_production_rate, "plasma_production_rate", nonnegative=True)
    p_clear = validate_finite(plasma_clearance_rate, "plasma_clearance_rate", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    specs = organs if organs is not None else default_human_organ_network()
    if not specs:
        raise ValueError("organs must not be empty")

    names = sorted(specs.keys())
    if {"plasma", "cleared"} & set(names):
        raise ValueError("organ name would overwrite a plasma or clearance observation")
    params: list[tuple[float, float, float, float]] = []
    organ_vals: list[float] = []
    total_prod_rate = p_prod
    for name in names:
        cfg = specs[name]
        init_i = validate_finite(cfg.get("initial_amount", 0.0), f"{name}.initial_amount", nonnegative=True)
        prod_i = validate_finite(cfg.get("production_rate", 0.0), f"{name}.production_rate", nonnegative=True)
        cl_i = validate_finite(cfg.get("clearance_rate", 0.0), f"{name}.clearance_rate", nonnegative=True)
        k_pi = validate_finite(cfg.get("from_plasma_rate", 0.0), f"{name}.from_plasma_rate", nonnegative=True)
        k_ip = validate_finite(cfg.get("to_plasma_rate", 0.0), f"{name}.to_plasma_rate", nonnegative=True)
        organ_vals.append(init_i)
        params.append((prod_i, cl_i, k_pi, k_ip))
        total_prod_rate += prod_i

    total0 = a_p + sum(organ_vals)
    cleared_total = 0.0
    dt = t_end / n_steps
    max_err = 0.0

    def _deriv(cp: float, orgs: list[float]) -> tuple[float, list[float], float]:
        d_cp = p_prod - p_clear * cp
        d_orgs: list[float] = []
        cl_rate = p_clear * cp
        for idx, (prod_i, cl_i, k_pi, k_ip) in enumerate(params):
            val = orgs[idx]
            flux_in = k_pi * cp
            flux_out = k_ip * val
            elim = cl_i * val
            d_cp += flux_out - flux_in
            d_orgs.append(prod_i + flux_in - flux_out - elim)
            cl_rate += elim
        return d_cp, d_orgs, cl_rate

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        row = {"step": 0, "time_min": 0.0, "plasma_amount": a_p, "cleared_amount": cleared_total}
        for idx, name in enumerate(names):
            row[f"{name}_amount"] = organ_vals[idx]
        samples.append(row)

    for step in range(1, n_steps + 1):
        k1_p, k1_o, k1_c = _deriv(a_p, organ_vals)
        k2_p, k2_o, k2_c = _deriv(
            a_p + 0.5 * dt * k1_p,
            [v + 0.5 * dt * dv for v, dv in zip(organ_vals, k1_o)],
        )
        k3_p, k3_o, k3_c = _deriv(
            a_p + 0.5 * dt * k2_p,
            [v + 0.5 * dt * dv for v, dv in zip(organ_vals, k2_o)],
        )
        k4_p, k4_o, k4_c = _deriv(
            a_p + dt * k3_p,
            [v + dt * dv for v, dv in zip(organ_vals, k3_o)],
        )

        a_p += (dt / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)
        organ_vals = [
            v + (dt / 6.0) * (d1 + 2.0 * d2 + 2.0 * d3 + d4)
            for v, d1, d2, d3, d4 in zip(organ_vals, k1_o, k2_o, k3_o, k4_o)
        ]
        cleared_total += (dt / 6.0) * (k1_c + 2.0 * k2_c + 2.0 * k3_c + k4_c)

        t_now = step * dt
        expected_total = total0 + total_prod_rate * t_now
        current_total = a_p + sum(organ_vals) + cleared_total
        max_err = max(max_err, abs(current_total - expected_total))

        if step in sample_idx:
            row = {"step": step, "time_min": t_now, "plasma_amount": a_p, "cleared_amount": cleared_total}
            for idx, name in enumerate(names):
                row[f"{name}_amount"] = organ_vals[idx]
            samples.append(row)

    return {
        "plasma_amount": a_p,
        "organ_amounts": {name: organ_vals[idx] for idx, name in enumerate(names)},
        "cleared_amount": cleared_total,
        "max_mass_balance_error": max_err,
        "samples": samples,
    }
