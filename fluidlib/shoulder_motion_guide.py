"""Still summary views of the four shoulder movement app modes (no animation).

The source app (nabe_ai_dev_pt, shoulder movement verification app,
https://x.com/nabe_ai_dev_pt/status/2136456780381372462) offers four view modes
for each motion: 3D kinematics with the scapulohumeral rhythm, CT/MRI axial
cross-sections with muscle areas, calculated X-ray views, and an agonist EMG
chart. This guide turns the samples of ``fluidlib.shoulder_motion_sim`` into
non-animated summary records of those four modes.
"""

from __future__ import annotations

from typing import Any

from fluidlib.shoulder_motion_sim import (
    CROSS_SECTION_DEPTH_CM,
    CROSS_SECTION_MUSCLES,
    EMG_MUSCLES,
    PRESET_ORDER,
    PRESETS,
    REFERENCE_CSA_CM2,
    SOURCE_URL,
    TRUNK_CSA_CM2,
    XRAY_VIEWS,
    preset_catalog,
    preset_name,
    simulate_shoulder_motion,
    simulate_shoulder_motion_presets,
)

APP_MODES: tuple[str, ...] = (
    "kinematics_rhythm",
    "ct_mri_cross_section",
    "calculated_xray",
    "agonist_emg",
)

APP_MODE_LABELS: dict[str, str] = {
    "kinematics_rhythm": "3D kinematics and scapulohumeral rhythm",
    "ct_mri_cross_section": "CT/MRI axial cross-section",
    "calculated_xray": "Calculated X-ray views",
    "agonist_emg": "Agonist EMG peak table",
}

XRAY_VIEW_LABELS: dict[str, str] = {
    "true_ap": "True AP",
    "true_lateral": "True Lateral",
    "scapular_y": "Scapular Y",
}


def _round(value: float | None, digits: int = 6) -> float | None:
    return None if value is None else round(float(value), digits)


def _run(preset: str, result: dict[str, Any] | None) -> dict[str, Any]:
    preset = preset_name(preset)
    if result is None:
        return simulate_shoulder_motion(preset)
    if result.get("schema") == "shoulder-motion-presets/v1":
        return result["presets"][preset]
    if result.get("preset") != preset:
        raise ValueError("result belongs to another preset")
    return result


def _peak_row(run: dict[str, Any]) -> dict[str, Any]:
    return run["samples"][run["peak_index"]]


def kinematics_rhythm_view(preset: str = "flexion", result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Mode 1: rest, peak and end angles with the scapulohumeral rhythm."""
    run = _run(preset, result)
    rows = run["samples"]
    keys = (
        "elevation_deg", "flexion_deg", "abduction_deg", "external_rotation_deg",
        "scapular_upward_rotation_deg", "scapular_internal_rotation_deg",
        "scapular_posterior_tilt_deg", "glenohumeral_elevation_deg",
        "scapulohumeral_rhythm_ratio", "subacromial_clearance_mm",
    )

    def snap(row: dict[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {"time_s": _round(row["time_s"]), "step": row["step"]}
        for key in keys:
            out[key] = _round(row[key])
        out["humeral_head_impingement"] = row["humeral_head_impingement"]
        return out

    narrowest = min(rows, key=lambda row: (row["subacromial_clearance_mm"], row["time_s"]))
    return {
        "mode": "kinematics_rhythm",
        "label": APP_MODE_LABELS["kinematics_rhythm"],
        "preset": run["preset"],
        "rest": snap(rows[0]),
        "peak": snap(_peak_row(run)),
        "end": snap(rows[-1]),
        "narrowest_clearance": snap(narrowest),
        "peak_rhythm_ratio": _round(run["peak_rhythm_ratio"]),
        "min_subacromial_clearance_mm": _round(run["min_subacromial_clearance_mm"]),
        "impingement_detected": run["impingement_detected"],
        "returned_to_rest": run["returned_to_rest"],
    }


def cross_section_view(preset: str = "flexion", result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Mode 2: axial muscle CSA profile at rest, peak and the largest upper-arm CSA."""
    run = _run(preset, result)
    rows = run["samples"]

    def profile(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "time_s": _round(row["time_s"]),
            "elevation_deg": _round(row["elevation_deg"]),
            "arm_in_slice_fraction": _round(row["arm_in_slice_fraction"]),
            "muscles_cm2": {
                muscle: _round(row["csa_" + muscle + "_cm2"]) for muscle in CROSS_SECTION_MUSCLES
            },
            "upper_arm_total_cm2": _round(row["upper_arm_csa_total_cm2"]),
        }

    largest = max(rows, key=lambda row: (row["upper_arm_csa_total_cm2"], -row["time_s"]))
    return {
        "mode": "ct_mri_cross_section",
        "label": APP_MODE_LABELS["ct_mri_cross_section"],
        "preset": run["preset"],
        "slice_depth_below_joint_cm": CROSS_SECTION_DEPTH_CM,
        "reference_csa_cm2": dict(REFERENCE_CSA_CM2),
        "trunk_csa_cm2": dict(TRUNK_CSA_CM2),
        "rest": profile(rows[0]),
        "peak": profile(_peak_row(run)),
        "largest_upper_arm": profile(largest),
    }


def xray_view_summary(preset: str = "flexion", result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Mode 3: Beer-Lambert attenuation of the three calculated X-ray views."""
    run = _run(preset, result)
    rows = run["samples"]
    peak = _peak_row(run)
    views = []
    for view in XRAY_VIEWS:
        prefix = "xray_" + view + "_"
        views.append({
            "view": view,
            "label": XRAY_VIEW_LABELS[view],
            "rest_attenuation": _round(rows[0][prefix + "attenuation"]),
            "peak_attenuation": _round(peak[prefix + "attenuation"]),
            "rest_transmission": _round(rows[0][prefix + "transmission"], 9),
            "peak_transmission": _round(peak[prefix + "transmission"], 9),
            "peak_optical_density": _round(peak[prefix + "optical_density"]),
            "peak_path_length_cm": _round(peak[prefix + "path_length_cm"]),
            "min_transmission": _round(min(row[prefix + "transmission"] for row in rows), 9),
            "max_transmission": _round(max(row[prefix + "transmission"] for row in rows), 9),
        })
    return {
        "mode": "calculated_xray",
        "label": APP_MODE_LABELS["calculated_xray"],
        "preset": run["preset"],
        "law": "I / I0 = exp(-(mu_soft * L_soft + mu_bone * L_bone))",
        "views": views,
    }


def emg_peak_table(preset: str = "flexion", result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Mode 4: agonist EMG peak activation (%) of each shoulder muscle."""
    run = _run(preset, result)
    rows = run["samples"]
    table = []
    for muscle in EMG_MUSCLES:
        key = "emg_" + muscle + "_percent"
        peak_row = max(rows, key=lambda row: (row[key], -row["time_s"]))
        table.append({
            "muscle": muscle,
            "rest_percent": _round(rows[0][key]),
            "peak_percent": _round(run["emg_peak_percent"][muscle]),
            "peak_time_s": _round(peak_row["time_s"]),
        })
    ranked = sorted(table, key=lambda item: (-item["peak_percent"], item["muscle"]))
    return {
        "mode": "agonist_emg",
        "label": APP_MODE_LABELS["agonist_emg"],
        "preset": run["preset"],
        "table": table,
        "top_agonist": ranked[0]["muscle"],
        "ranked_muscles": [item["muscle"] for item in ranked],
    }


def preset_guide(preset: str = "flexion", result: dict[str, Any] | None = None) -> dict[str, Any]:
    """All four app modes for one preset."""
    run = _run(preset, result)
    return {
        "preset": run["preset"],
        "label": PRESETS[run["preset"]]["label"],
        "modes": {
            "kinematics_rhythm": kinematics_rhythm_view(run["preset"], run),
            "ct_mri_cross_section": cross_section_view(run["preset"], run),
            "calculated_xray": xray_view_summary(run["preset"], run),
            "agonist_emg": emg_peak_table(run["preset"], run),
        },
    }


def guide_summary(result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Static guide over all five presets and the four app modes."""
    data = result if result is not None else simulate_shoulder_motion_presets()
    if data.get("schema") != "shoulder-motion-presets/v1":
        raise ValueError("result must come from simulate_shoulder_motion_presets")
    return {
        "schema": "shoulder-motion-guide/v1",
        "source": SOURCE_URL,
        "app_modes": [{"mode": mode, "label": APP_MODE_LABELS[mode]} for mode in APP_MODES],
        "preset_catalog": preset_catalog(),
        "presets": {preset: preset_guide(preset, data) for preset in PRESET_ORDER},
        "summary": list(data["summary"]),
        "animation_played": False,
    }
