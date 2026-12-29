"""Discrete acceptance for the seven new explainers (no animation)."""

from __future__ import annotations

import math
from typing import Any

from .rk4 import rk4_step
from .ssis_fresnel_afir_bind import load_ssis_reference


def _deflection_deg(impact: float, step: float = 2.0e-4) -> float:
    radius = impact
    for _ in range(40):
        value = radius ** 3 - impact * impact * radius + 2.0 * impact * impact
        deriv = 3.0 * radius * radius - impact * impact
        radius -= value / deriv
    ray = (1.0 / radius, 0.0)
    phi = 0.0
    while ray[0] > 0.0 and phi < 20.0:
        ray = rk4_step(lambda _phi, y: (y[1], 3.0 * y[0] * y[0] - y[0]), phi, ray, step)
        phi += step
    return math.degrees(2.0 * phi - math.pi)


def simulate_seven_posts() -> dict[str, Any]:
    flux = load_ssis_reference("flux_quantum")
    ray = load_ssis_reference("schwarzschild_ray")
    mechanism = load_ssis_reference("mechanism_train")
    bends = tuple(_deflection_deg(impact) for impact in (10.0, 8.0, 6.0))
    printed = ray.schwarzschild_ray_facts()["printed_bends_deg"]
    quintic = [10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5 for u in (0.0, 0.5, 1.0)]
    return {
        "flux_11_wb": flux.pinned_flux_wb(11),
        "flux_quantum_wb": flux.flux_quantum_wb(),
        "bends_deg": bends,
        "bend_errors_deg": tuple(abs(actual - shown) for actual, shown in zip(bends, printed, strict=True)),
        "critical_impact": ray.schwarzschild_ray_facts()["critical_impact_over_gm_c2"],
        "ring_teeth": mechanism.mechanism_train_facts()["ring_teeth"],
        "cam_turn_deg": mechanism.mechanism_train_facts()["cam_drive_deg"] + mechanism.mechanism_train_facts()["cam_dwell_deg"],
        "quintic": tuple(quintic),
        "probability_expectation": 2.2,
        "vision_softmax_sum": 0.91 + 0.06 + 0.03,
        "vision_attention_sum": (
            0.02 + 0.04 + 0.03 + 0.05 + 0.55 + 0.12 + 0.03 + 0.12 + 0.04
        ),
        "synapse_steps": 5,
        "animation_played": False,
    }
