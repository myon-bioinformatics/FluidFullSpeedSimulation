"""Tests for fluidlib.weyl_phase_space_sim (positive and negative cases)."""

from __future__ import annotations

import math

import pytest

from fluidlib.weyl_phase_space_sim import (
    simulate_qudit_harper_walk,
    simulate_weyl_holonomy_loop,
)


@pytest.mark.parametrize(("d", "a", "b"), [(3, 1, 1), (4, 1, 1), (6, 1, 1), (6, 2, 1), (4, 3, 2)])
def test_weyl_holonomy_loop_matches_exact_phase(d: int, a: int, b: int) -> None:
    res = simulate_weyl_holonomy_loop(d, a=a, b=b)
    assert res["model"] == "weyl_holonomy_loop"
    assert res["dimension"] == d
    assert len(res["observations"]) == 5
    expected = math.tau * ((a * b) % d) / d
    assert math.isclose(float(res["expected_phase_rad"]), expected, abs_tol=1e-15)
    assert float(res["phase_error"]) < 1e-12
    assert float(res["max_norm_error"]) < 1e-12


def test_weyl_holonomy_loop_arbitrary_nonuniform_state() -> None:
    state = [(1.0, 0.2), (-0.5, 0.8), (0.3, -0.7), (0.9, 0.4), (-0.2, -0.1), (0.6, -0.5)]
    res = simulate_weyl_holonomy_loop(6, a=1, b=1, initial_state=state)
    assert float(res["phase_error"]) < 1e-12
    assert float(res["max_norm_error"]) < 1e-12
    assert math.isclose(float(res["holonomy_phase_rad"]), math.tau / 6.0, abs_tol=1e-12)


@pytest.mark.parametrize("d", [2, 3, 4, 6])
def test_qudit_harper_walk_conservation(d: int) -> None:
    res = simulate_qudit_harper_walk(
        d,
        duration_s=2.0,
        steps=400,
        coupling_rate=1.0,
        initial_site=0,
        sample_count=9,
    )
    assert res["model"] == "qudit_harper_walk"
    assert len(res["observations"]) == 9
    assert float(res["max_norm_error"]) < 1e-6
    assert float(res["max_energy_error"]) < 1e-6
    assert math.isclose(sum(res["final_probabilities"]), 1.0, abs_tol=1e-6)


def test_negative_inputs() -> None:
    for bad_d in (1, 0, -3, True, 65):
        with pytest.raises(ValueError):
            simulate_weyl_holonomy_loop(bad_d)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        simulate_weyl_holonomy_loop(4, initial_state=[(0.0, 0.0)] * 4)
    with pytest.raises(ValueError):
        simulate_weyl_holonomy_loop(4, initial_state=[(1.0, 0.0)] * 3)
    with pytest.raises(ValueError):
        simulate_weyl_holonomy_loop(4, initial_state=[(float("nan"), 0.0), (1.0, 0.0), (0.0, 0.0), (0.0, 0.0)])
    with pytest.raises(ValueError):
        simulate_qudit_harper_walk(1)
    with pytest.raises(ValueError):
        simulate_qudit_harper_walk(4, duration_s=-1.0)
    with pytest.raises(ValueError):
        simulate_qudit_harper_walk(4, initial_site=4)
    with pytest.raises(ValueError):
        simulate_qudit_harper_walk(4, sample_count=1)
