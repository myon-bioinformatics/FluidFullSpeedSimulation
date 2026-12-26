"""Shared fixed-size RK4 stepping extracted from FFSS's MIT-licensed models.

This standalone module owns numerical stage construction and finite-value checks.
Models own their equations, admissible step sizes, physical bounds, observations
and conservation checks. No trajectory is retained by a step.
"""

import math
from collections.abc import Callable, Iterable, Sequence
from itertools import islice

__all__ = ["rk4_step"]


def _number(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    try:
        converted = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} must be finite") from exc
    if not math.isfinite(converted):
        raise ValueError(f"{name} must be finite")
    return converted


def _numbers(values: tuple, label: str) -> tuple[float, ...]:
    """``_number`` for each component; finite floats pass through without the per-value checks."""
    if all(type(value) is float for value in values) and all(map(math.isfinite, values)):
        return values
    return tuple(_number(value, f"{label}[{i}]") for i, value in enumerate(values))


def rk4_step(
    rhs: Callable[[float, tuple[float, ...]], Iterable[float]],
    t: float,
    state: Sequence[float],
    dt: float,
) -> tuple[float, ...]:
    """Advance ``state`` once for ``y' = rhs(t, y)`` and return a new tuple.

    ``rhs`` receives an immutable state and must return exactly as many finite
    slopes as there are state components. At most dimension + 1 slope values
    are consumed, so an overlong or unbounded result is rejected promptly.
    Positive and negative finite steps are supported. A zero step validates
    and returns the initial state without evaluating ``rhs``.

    Finite arithmetic does not establish stability or accuracy. Callers must
    impose model-specific step limits and verify convergence independently.
    """
    time = _number(t, "RK4 time")
    step_size = _number(dt, "RK4 time step")
    if not callable(rhs):
        raise ValueError("rhs must be callable")
    if isinstance(state, (str, bytes)) or not isinstance(state, Sequence):
        raise ValueError("RK4 state must be a non-empty sequence")
    initial = _numbers(tuple(state), "RK4 state")
    if not initial:
        raise ValueError("RK4 state must be a non-empty sequence")
    if step_size == 0.0:
        return initial
    dimension = len(initial)

    def evaluate(label: str, at: float, values: tuple[float, ...]) -> tuple[float, ...]:
        # The caller supplies already checked time and state. Slopes are
        # external input at every stage and must still be checked here.
        derivatives = rhs(at, values)
        try:
            rates = iter(derivatives)
        except TypeError as exc:
            raise ValueError(f"{label}: rhs must return {dimension} components") from exc
        limited = tuple(islice(rates, dimension + 1))
        if len(limited) != dimension:
            raise ValueError(f"{label}: rhs must return {dimension} components")
        return _numbers(limited, f"{label} derivative")

    # The initial time and state have already been normalized to finite
    # built-in floats. The midpoint is immutable and shared by k2 and k3,
    # but their distinct intermediate states must each be checked.
    k1 = evaluate("k1", time, initial)
    midpoint = _number(time + 0.5 * step_size, "k2 time")
    k2 = evaluate(
        "k2", midpoint,
        _numbers(
            tuple(initial[i] + 0.5 * step_size * k1[i] for i in range(dimension)),
            "k2 state",
        ),
    )
    k3 = evaluate(
        "k3", midpoint,
        _numbers(
            tuple(initial[i] + 0.5 * step_size * k2[i] for i in range(dimension)),
            "k3 state",
        ),
    )
    k4 = evaluate(
        "k4", _number(time + step_size, "k4 time"),
        _numbers(
            tuple(initial[i] + step_size * k3[i] for i in range(dimension)),
            "k4 state",
        ),
    )
    return _numbers(
        tuple(initial[i] + (step_size / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) for i in range(dimension)),
        "RK4 result",
    )
