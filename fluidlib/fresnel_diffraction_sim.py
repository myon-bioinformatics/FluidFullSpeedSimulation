"""Discrete Fresnel knife-edge intensity acceptance (still samples, no spiral animation).

Samples intensity I = 1/2 |chord|² on a documented t-grid and compares each
sample with the vendored SSIS closed form. The Cornu spiral is not animated.
The first-peak label 1.37 is a video display value, not a fitted model output.
Standard library only.
"""

from __future__ import annotations

from typing import Any

from .simulation_inputs import validate_finite
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_T_SAMPLES = (-2.0, -1.0, 0.0, 0.5, 1.22, 2.0, 4.0, 8.0)
DEFAULT_INTENSITY_TOL = 1e-12
DEFAULT_PEAK_LABEL_TOL = 5e-3
VIDEO_FIRST_PEAK_LABEL = 1.37


def _ssis():
    return load_ssis_reference("fresnel_diffraction")


def discrete_chord_intensity(c: float, s: float) -> float:
    """On-screen rule I = 1/2 |chord|² with chord to the opposite eye (−1/2, −1/2)."""
    c = validate_finite(c, "c")
    s = validate_finite(s, "s")
    dc = c - (-0.5)
    ds = s - (-0.5)
    return 0.5 * (dc * dc + ds * ds)


def simulate_fresnel_diffraction(
    *,
    t_samples: tuple[float, ...] = DEFAULT_T_SAMPLES,
) -> dict[str, Any]:
    """Accept discrete intensity samples against the vendored closed form."""
    if type(t_samples) not in (list, tuple) or not t_samples:
        raise ValueError("t_samples must be a nonempty list or tuple")
    ref = _ssis()
    rows = []
    max_error = 0.0
    for raw_t in t_samples:
        t = validate_finite(raw_t, "t")
        closed = ref.fresnel_knife_edge_intensity(t)
        sample = discrete_chord_intensity(closed["c"], closed["s"])
        err = abs(sample - closed["intensity"])
        max_error = max(max_error, err)
        rows.append({
            "t": t,
            "c": closed["c"],
            "s": closed["s"],
            "sample_intensity": sample,
            "closed_intensity": closed["intensity"],
            "abs_error": err,
        })
    edge = ref.fresnel_knife_edge_intensity(0.0)
    peak = ref.fresnel_first_intensity_peak()
    summary = ref.fresnel_shadow_edge_and_open_light()
    peak_vs_label = abs(peak["peak_intensity"] - VIDEO_FIRST_PEAK_LABEL)
    return {
        "t_samples": tuple(float(t) for t in t_samples),
        "rows": rows,
        "max_intensity_error": max_error,
        "intensity_tolerance": DEFAULT_INTENSITY_TOL,
        "intensity_accepted": max_error <= DEFAULT_INTENSITY_TOL,
        "shadow_edge_intensity": edge["intensity"],
        "shadow_edge_accepted": abs(edge["intensity"] - 0.25) <= DEFAULT_INTENSITY_TOL,
        "peak_t": peak["peak_t"],
        "peak_intensity": peak["peak_intensity"],
        "video_first_peak_label": VIDEO_FIRST_PEAK_LABEL,
        "peak_vs_video_label": peak_vs_label,
        "peak_label_is_video_display": True,
        "peak_matches_video_digits": peak_vs_label <= DEFAULT_PEAK_LABEL_TOL,
        "open_light_intensity": summary["open_light_intensity"],
        "sine_square_infinite_integral": summary["sine_square_infinite_integral"],
        "spiral_animated": False,
        "vendor_path": str(ssis_vendor_path("fresnel_diffraction_reference")),
    }


def intensity_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polyline of knife-edge intensity versus t. Not a spiral animation."""
    data = res if res is not None else simulate_fresnel_diffraction()
    points = [(row["t"], row["closed_intensity"]) for row in data["rows"]]
    return {
        "title": "フレネル回折の強度曲線",
        "x_title": "t",
        "y_title": "I = 1/2 |chord|²",
        "anchors": {"影の縁": points[data["t_samples"].index(0.0)] if 0.0 in data["t_samples"] else points[0],
                    "標本終点": points[-1]},
        "elements": [{"type": "polyline", "name": "intensity", "points": points}],
    }
