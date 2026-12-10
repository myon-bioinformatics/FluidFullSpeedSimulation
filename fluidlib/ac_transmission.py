"""Discrete AC cycle power-conservation & step-up transmission model."""

from __future__ import annotations

import math


def simulate_ac_transmission(
    power_w: float,
    source_v: float,
    step_up_ratio: float,
    line_resistance_ohm: float,
    *,
    steps: int = 32,
) -> dict:
    """Sample one AC cycle across step-up transformer, resistive line, and step-down."""
    if type(steps) is not int or not 4 <= steps <= 1_000_000:
        raise ValueError("steps must be an integer in 4..1000000")
    inputs = (power_w, source_v, step_up_ratio, line_resistance_ohm)
    try:
        finite_inputs = all(type(value) in (int, float) and math.isfinite(value) for value in inputs)
    except OverflowError as error:
        raise ValueError("AC transmission parameters must be finite") from error
    if not finite_inputs or power_w < 0 or source_v <= 0 or step_up_ratio <= 0 or line_resistance_ohm < 0:
        raise ValueError("invalid AC transmission parameters")

    v_line_rms = source_v * step_up_ratio
    i_line_rms = power_w / v_line_rms
    v_peak = math.sqrt(2.0) * v_line_rms
    i_peak = math.sqrt(2.0) * i_line_rms

    total_in = 0.0
    total_loss = 0.0
    total_delivered = 0.0
    max_balance_err = 0.0

    for k in range(steps):
        phase = 2.0 * math.pi * k / steps
        s = math.sin(phase)
        v_inst = v_peak * s
        i_inst = i_peak * s
        p_in = v_inst * i_inst
        p_loss = (i_inst ** 2) * line_resistance_ohm
        p_deliv = p_in - p_loss
        max_balance_err = max(max_balance_err, abs(p_in - (p_loss + p_deliv)))
        total_in += p_in
        total_loss += p_loss
        total_delivered += p_deliv

    avg_in = total_in / steps
    avg_loss = total_loss / steps
    avg_delivered = total_delivered / steps
    return {
        "line_voltage_v": v_line_rms,
        "line_current_a": i_line_rms,
        "avg_power_in_w": avg_in,
        "avg_loss_w": avg_loss,
        "avg_delivered_w": avg_delivered,
        "max_step_balance_error_w": max_balance_err,
    }
