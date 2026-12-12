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
    initial = tuple(_number(value, f"RK4 state[{i}]") for i, value in enumerate(state))
    if not initial:
        raise ValueError("RK4 state must be a non-empty sequence")
    if step_size == 0.0:
        return initial
    dimension = len(initial)

    def evaluate(label: str, at: float, values: tuple[float, ...]) -> tuple[float, ...]:
        at = _number(at, f"{label} time")
        checked = tuple(_number(value, f"{label} state[{i}]") for i, value in enumerate(values))
        derivatives = rhs(at, checked)
        try:
            rates = iter(derivatives)
        except TypeError as exc:
            raise ValueError(f"{label}: rhs must return {dimension} components") from exc
        limited = tuple(islice(rates, dimension + 1))
        if len(limited) != dimension:
            raise ValueError(f"{label}: rhs must return {dimension} components")
        return tuple(_number(value, f"{label} derivative[{i}]") for i, value in enumerate(limited))

    k1 = evaluate("k1", time, initial)
    k2 = evaluate(
        "k2", time + 0.5 * step_size,
        tuple(initial[i] + 0.5 * step_size * k1[i] for i in range(dimension)),
    )
    k3 = evaluate(
        "k3", time + 0.5 * step_size,
        tuple(initial[i] + 0.5 * step_size * k2[i] for i in range(dimension)),
    )
    k4 = evaluate(
        "k4", time + step_size,
        tuple(initial[i] + step_size * k3[i] for i in range(dimension)),
    )
    return tuple(
        _number(
            initial[i] + (step_size / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]),
            f"RK4 result[{i}]",
        )
        for i in range(dimension)
    )
