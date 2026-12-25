"""Discrete descent on the SSIS AFIR-style linear-bias double-well (no DFT).

Walks the vendored model potential F(x) = E(x) + α x by gradient descent.
The tilted barrier and the unbiased barrier are still samples of that model.
Video labels 0/96, 67/96, 2.1 eV and 1.2 eV stay video labels. Standard
library only; no animation.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_ETA = 0.05
DEFAULT_STEPS = 80
DEFAULT_BIAS_MARGIN = 0.1
DEFAULT_WEAK_BIAS = 0.2
DEFAULT_PATH_SAMPLES = 9
VIDEO_ONE_WATER_TRIALS = "0/96"
VIDEO_TWO_WATER_TRIALS = "67/96"
VIDEO_ONE_WATER_EV = 2.1
VIDEO_TWO_WATER_EV = 1.2


def _ssis():
    return load_ssis_reference("afir_linear_bias")


def descend_linear_bias(
    linear_bias: float,
    *,
    eta: float = DEFAULT_ETA,
    steps: int = DEFAULT_STEPS,
    start_x: float = 1.0,
) -> dict[str, Any]:
    """Gradient descent on the vendored biased potential from the reactant well."""
    ref = _ssis()
    alpha = validate_finite(linear_bias, "linear_bias")
    eta = validate_finite(eta, "eta", positive=True)
    steps = validate_positive_int(steps, "steps")
    x = validate_finite(start_x, "start_x")
    samples = [{
        "step": 0,
        "x": x,
        "biased_energy": ref.linear_bias_model_potential(x, alpha),
        "unbiased_energy": ref.double_well_model_energy(x),
        "slope": ref.linear_bias_model_slope(x, alpha),
    }]
    for index in range(1, steps + 1):
        slope = samples[-1]["slope"]
        x = x - eta * slope
        samples.append({
            "step": index,
            "x": x,
            "biased_energy": ref.linear_bias_model_potential(x, alpha),
            "unbiased_energy": ref.double_well_model_energy(x),
            "slope": ref.linear_bias_model_slope(x, alpha),
        })
    return {
        "linear_bias": alpha,
        "eta": eta,
        "steps": steps,
        "samples": numbered_observations(samples),
        "terminal_x": samples[-1]["x"],
        "min_x": min(row["x"] for row in samples),
        "crossed_barrier": min(row["x"] for row in samples) < 0.0,
    }


def simulate_afir_model(
    *,
    eta: float = DEFAULT_ETA,
    steps: int = DEFAULT_STEPS,
    path_samples: int = DEFAULT_PATH_SAMPLES,
) -> dict[str, Any]:
    """Accept tilted-barrier descent and the unbiased barrier after removing the force."""
    ref = _ssis()
    path_samples = validate_positive_int(path_samples, "path_samples")
    if path_samples < 3:
        raise ValueError("path_samples must be at least 3")
    alpha_crit = ref.critical_linear_bias()
    strong = descend_linear_bias(alpha_crit + DEFAULT_BIAS_MARGIN, eta=eta, steps=steps)
    weak = descend_linear_bias(DEFAULT_WEAK_BIAS, eta=eta, steps=steps)
    scan = ref.apply_then_remove_linear_bias(
        alpha_crit + DEFAULT_BIAS_MARGIN, path_samples=max(path_samples, 3))
    xs = [
        ref.REACTANT_X + (ref.PRODUCT_X - ref.REACTANT_X) * i / (path_samples - 1)
        for i in range(path_samples)
    ]
    tilted = [ref.linear_bias_model_potential(x, alpha_crit + DEFAULT_BIAS_MARGIN) for x in xs]
    unbiased = [ref.double_well_model_energy(x) for x in xs]
    facts = ref.video_afir_display_facts()
    return {
        "eta": float(eta),
        "steps": int(steps),
        "critical_linear_bias": alpha_crit,
        "strong": strong,
        "weak": weak,
        "strong_crossed": strong["crossed_barrier"],
        "weak_returned": (not weak["crossed_barrier"]) and weak["terminal_x"] > 0.0,
        "model_barrier": ref.unbiased_model_barrier(),
        "unbiased_barrier_on_scan": scan["unbiased_barrier_on_approximate_path"],
        "scan_crossed": scan["crossed_to_product"],
        "path_x": xs,
        "tilted_energy": tilted,
        "unbiased_energy": unbiased,
        "video_one_water_trials": VIDEO_ONE_WATER_TRIALS,
        "video_two_water_trials": VIDEO_TWO_WATER_TRIALS,
        "video_one_water_ev": VIDEO_ONE_WATER_EV,
        "video_two_water_ev": VIDEO_TWO_WATER_EV,
        "video_facts": facts,
        "dft_run": False,
        "model_reproduces_video_dft": False,
        "vendor_path": str(ssis_vendor_path("afir_linear_bias_reference")),
    }


def tilted_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    data = res if res is not None else simulate_afir_model()
    points = list(zip(data["path_x"], data["tilted_energy"]))
    return {
        "title": "傾けた模型障壁",
        "x_title": "x",
        "y_title": "F(x)=E(x)+αx",
        "anchors": {"反応物": points[0], "生成物": points[-1]},
        "elements": [{"type": "polyline", "name": "tilted", "points": points}],
    }


def unbiased_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    data = res if res is not None else simulate_afir_model()
    points = list(zip(data["path_x"], data["unbiased_energy"]))
    return {
        "title": "力を外した模型障壁",
        "x_title": "x",
        "y_title": "E(x)=B(x²−1)²",
        "anchors": {"反応物": points[0], "峠": (0.0, data["model_barrier"])},
        "elements": [{"type": "polyline", "name": "unbiased", "points": points}],
    }
