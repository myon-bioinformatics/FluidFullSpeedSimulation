"""Continuous-exponent central-force sweep (github.io #1114, FFS layer)."""

import pytest

from fluidlib.central_force_exponent_sweep_sim import (
    simulate_central_force_exponent_sweep,
)
from fluidlib.central_force_sim import simulate_central_force


def test_default_sweep_separates_ellipse_from_spiral_fall():
    result = simulate_central_force_exponent_sweep()
    rows = result["samples"]
    assert len(rows) == 21
    assert rows[0]["exponent"] == 2.0
    assert rows[-1]["exponent"] == 3.0
    # Inverse square: bound ellipse, periapsis 1/7 m at this condition.
    assert rows[0]["outcome"] == "completed"
    assert rows[0]["sampled_min_radius_m"] == pytest.approx(1 / 7, abs=0.01)
    assert rows[0]["sampled_max_radius_m"] == pytest.approx(1.0, abs=0.01)
    # Inverse cube: spiral fall well inside the 6 s window.
    assert rows[-1]["outcome"] == "fallen"
    assert rows[-1]["fallen"] == 1
    assert rows[-1]["time_s"] == pytest.approx(1.1546, abs=0.01)
    assert result["fallen_count"] + result["completed_count"] \
        + result["escaped_count"] == 21
    bracket = result["transition_bracket"]
    assert bracket is not None
    assert bracket["last_not_fallen_exponent"] < bracket["first_fallen_exponent"]
    assert result["first_fallen_exponent"] == bracket["first_fallen_exponent"]
    # The bracket endpoints really have the outcomes it claims.
    by_exponent = {row["exponent"]: row for row in rows}
    assert by_exponent[bracket["last_not_fallen_exponent"]]["fallen"] == 0
    assert by_exponent[bracket["first_fallen_exponent"]]["fallen"] == 1


def test_sweep_rows_match_the_frozen_integrator():
    result = simulate_central_force_exponent_sweep(
        6.0, 6000, exponent_min=2.5, exponent_max=2.5, exponent_count=1)
    row = result["samples"][0]
    direct = simulate_central_force(6.0, 6000, exponent=2.5)
    assert row["outcome"] == direct["outcome"]
    assert row["final_radius_m"] == pytest.approx(direct["radius_m"])
    assert row["initial_energy_j_per_kg"] == pytest.approx(
        direct["initial_energy_j_per_kg"])
    assert result["transition_bracket"] is None


def test_conservation_drift_is_small_on_the_ellipse_endpoint():
    result = simulate_central_force_exponent_sweep(
        6.0, 6000, exponent_min=2.0, exponent_max=2.0, exponent_count=1)
    row = result["samples"][0]
    assert row["max_energy_error_j_per_kg"] < 1e-3
    assert row["max_angular_momentum_error_m2_s"] < 1e-9


def test_fall_time_is_stable_when_steps_double():
    coarse = simulate_central_force_exponent_sweep(
        6.0, 3000, exponent_min=3.0, exponent_max=3.0, exponent_count=1)
    fine = simulate_central_force_exponent_sweep(
        6.0, 12000, exponent_min=3.0, exponent_max=3.0, exponent_count=1)
    assert coarse["samples"][0]["time_s"] == pytest.approx(
        fine["samples"][0]["time_s"], abs=0.01)


@pytest.mark.parametrize("kwargs", [
    {"exponent_min": 3.0, "exponent_max": 2.0},
    {"exponent_count": 0},
    {"exponent_count": 202},
    {"exponent_count": 1},  # default range is not a single exponent
    {"exponent_min": 0.0},
    {"duration_s": 0.0},
])
def test_invalid_sweep_inputs_raise(kwargs):
    with pytest.raises(ValueError):
        simulate_central_force_exponent_sweep(**kwargs)
