"""Shoulder kinematics, imaging and EMG samples for the shoulder movement app (stdlib).

Deterministic, time-stepped samples of a raise-and-return shoulder cycle
(default ``0.0 -> 6.2 s``) for the motion presets shown in the source app:
``flexion`` (up to 170 deg), ``abduction``, ``external_rotation_1st``,
``pnf_d1`` and ``pnf_d2``.

Each sample records

* upper-arm angles ``flexion_deg``, ``abduction_deg``, ``external_rotation_deg``
  and the humerothoracic ``elevation_deg``,
* scapular kinematics ``scapular_upward_rotation_deg``,
  ``scapular_internal_rotation_deg``, ``scapular_posterior_tilt_deg``,
* the scapulohumeral rhythm ratio ``elevation / scapular upward rotation``
  (about 2.7 : 1 at 170 deg flexion with 62 deg scapular upward rotation),
* the subacromial clearance ``subacromial_clearance_mm`` and the
  ``humeral_head_impingement`` flag,
* an axial cross-section muscle CSA profile (six upper-arm muscles:
  biceps long/short head, coracobrachialis, triceps long/lateral/medial head),
* simulated X-ray Beer-Lambert attenuation along True AP, True Lateral and
  Scapular Y view rays,
* agonist EMG activation percentages (0..100) of ten shoulder muscles.

The kinematics are a stylized model fitted to the readouts of the source app
(flexion: elevation 7 -> 170 deg, external rotation 12 -> 62 deg, scapular
upward rotation 14 -> 62 deg, internal rotation 25 -> 20 deg, posterior tilt
-12 -> 23 deg). They are educational model values, not clinical measurements.
Source: https://x.com/nabe_ai_dev_pt/status/2136456780381372462 (nabe_ai_dev_pt,
shoulder movement verification app). This module keeps discrete samples; it
does not play the animation.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_positive_int

SOURCE_URL = "https://x.com/nabe_ai_dev_pt/status/2136456780381372462"
DEFAULT_DURATION_S = 6.2
DEFAULT_SAMPLE_COUNT = 63

# Rest posture (arm hanging), read from the source app at 0 s of flexion.
REST_ELEVATION_DEG = 7.0
REST_EXTERNAL_ROTATION_DEG = 12.0
REST_SCAPULAR_UPWARD_ROTATION_DEG = 14.0
REST_SCAPULAR_INTERNAL_ROTATION_DEG = 25.0
REST_SCAPULAR_POSTERIOR_TILT_DEG = -12.0

PEAK_FLEXION_DEG = 170.0
PEAK_FLEXION_EXTERNAL_ROTATION_DEG = 62.0
PEAK_FLEXION_SCAPULAR_UPWARD_ROTATION_DEG = 62.0
PEAK_SCAPULAR_INTERNAL_ROTATION_DEG = 20.0
PEAK_SCAPULAR_POSTERIOR_TILT_DEG = 23.0

REST_SUBACROMIAL_CLEARANCE_MM = 11.0
DEFAULT_IMPINGEMENT_THRESHOLD_MM = 6.0
MIN_SUBACROMIAL_CLEARANCE_MM = 0.5

# Axial cross-section: 18.4 cm below the joint centre (T12 level in the app).
CROSS_SECTION_DEPTH_CM = 18.4
CROSS_SECTION_MUSCLES: tuple[str, ...] = (
    "biceps_long_head",
    "biceps_short_head",
    "coracobrachialis",
    "triceps_long_head",
    "triceps_lateral_head",
    "triceps_medial_head",
)
# Reference CSA (cm^2) of each upper-arm muscle when the slice crosses the arm.
REFERENCE_CSA_CM2: dict[str, float] = {
    "biceps_long_head": 1.1,
    "biceps_short_head": 1.8,
    "coracobrachialis": 0.2,
    "triceps_long_head": 1.6,
    "triceps_lateral_head": 1.5,
    "triceps_medial_head": 2.2,
}
TRUNK_CSA_CM2: dict[str, float] = {"latissimus_dorsi": 1.2, "trapezius": 0.3}

XRAY_VIEWS: tuple[str, ...] = ("true_ap", "true_lateral", "scapular_y")
# Linear attenuation coefficients (1/cm) at diagnostic X-ray energy, model values.
MU_SOFT_TISSUE_PER_CM = 0.20
MU_BONE_PER_CM = 0.55

EMG_MUSCLES: tuple[str, ...] = (
    "serratus_anterior_upper",
    "serratus_anterior_lower",
    "teres_minor",
    "teres_major",
    "trapezius_upper",
    "trapezius_middle",
    "trapezius_lower",
    "deltoid_anterior",
    "latissimus_dorsi",
    "pectoralis_major",
)
EMG_BASELINE_PERCENT = 5.0

PRESET_ORDER: tuple[str, ...] = (
    "flexion",
    "abduction",
    "external_rotation_1st",
    "pnf_d1",
    "pnf_d2",
)

# Peak posture of each preset at the middle of the raise-and-return cycle.
# ``plane_deg`` is the plane of elevation: 0 = frontal (abduction), 90 = sagittal
# (flexion); negative planes are behind the frontal plane (extension side).
PRESETS: dict[str, dict[str, Any]] = {
    "flexion": {
        "label": "Flexion",
        "app_label": "1 flexion",
        "peak_elevation_deg": 170.0,
        "plane_start_deg": 90.0,
        "plane_peak_deg": 90.0,
        "peak_external_rotation_deg": 62.0,
        "scapular_upward_gain": 1.0,
    },
    "abduction": {
        "label": "Abduction",
        "app_label": "3 abduction",
        "peak_elevation_deg": 170.0,
        "plane_start_deg": 0.0,
        "plane_peak_deg": 0.0,
        "peak_external_rotation_deg": 55.0,
        "scapular_upward_gain": 1.0,
    },
    "external_rotation_1st": {
        "label": "External rotation (1st position, arm at side)",
        "app_label": "8 external/internal rotation (hanging 1st)",
        "peak_elevation_deg": REST_ELEVATION_DEG,
        "plane_start_deg": 0.0,
        "plane_peak_deg": 0.0,
        "peak_external_rotation_deg": 70.0,
        "scapular_upward_gain": 1.0,
    },
    "pnf_d1": {
        "label": "PNF diagonal 1 (flexion, adduction, external rotation)",
        "app_label": "21 diagonal 1 (PNF D1)",
        "peak_elevation_deg": 150.0,
        "plane_start_deg": -30.0,
        "plane_peak_deg": 120.0,
        "peak_external_rotation_deg": 50.0,
        "scapular_upward_gain": 0.95,
    },
    "pnf_d2": {
        "label": "PNF diagonal 2 (flexion, abduction, external rotation)",
        "app_label": "22 diagonal 2 (PNF D2)",
        "peak_elevation_deg": 160.0,
        "plane_start_deg": 45.0,
        "plane_peak_deg": 30.0,
        "peak_external_rotation_deg": 55.0,
        "scapular_upward_gain": 1.0,
    },
}

# Peak EMG activation (%) of each muscle at the top of each preset's raise.
EMG_PEAK_PERCENT: dict[str, dict[str, float]] = {
    "flexion": {
        "serratus_anterior_upper": 45.0, "serratus_anterior_lower": 60.0,
        "teres_minor": 25.0, "teres_major": 12.0,
        "trapezius_upper": 55.0, "trapezius_middle": 35.0, "trapezius_lower": 50.0,
        "deltoid_anterior": 80.0, "latissimus_dorsi": 10.0, "pectoralis_major": 40.0,
    },
    "abduction": {
        "serratus_anterior_upper": 50.0, "serratus_anterior_lower": 65.0,
        "teres_minor": 22.0, "teres_major": 10.0,
        "trapezius_upper": 60.0, "trapezius_middle": 40.0, "trapezius_lower": 55.0,
        "deltoid_anterior": 55.0, "latissimus_dorsi": 8.0, "pectoralis_major": 20.0,
    },
    "external_rotation_1st": {
        "serratus_anterior_upper": 12.0, "serratus_anterior_lower": 12.0,
        "teres_minor": 60.0, "teres_major": 8.0,
        "trapezius_upper": 15.0, "trapezius_middle": 20.0, "trapezius_lower": 15.0,
        "deltoid_anterior": 15.0, "latissimus_dorsi": 8.0, "pectoralis_major": 10.0,
    },
    "pnf_d1": {
        "serratus_anterior_upper": 50.0, "serratus_anterior_lower": 62.0,
        "teres_minor": 24.0, "teres_major": 12.0,
        "trapezius_upper": 50.0, "trapezius_middle": 32.0, "trapezius_lower": 48.0,
        "deltoid_anterior": 75.0, "latissimus_dorsi": 10.0, "pectoralis_major": 55.0,
    },
    "pnf_d2": {
        "serratus_anterior_upper": 52.0, "serratus_anterior_lower": 64.0,
        "teres_minor": 24.0, "teres_major": 10.0,
        "trapezius_upper": 58.0, "trapezius_middle": 38.0, "trapezius_lower": 54.0,
        "deltoid_anterior": 65.0, "latissimus_dorsi": 8.0, "pectoralis_major": 25.0,
    },
}

# Fraction of the upper arm crossed by the fixed T12-level axial slice, by
# elevation (deg): the hanging arm lies in the slice, raising it carries the
# upper arm out of the slice.
_ARM_IN_SLICE: tuple[tuple[float, float], ...] = (
    (0.0, 1.0), (20.0, 1.0), (60.0, 0.55), (100.0, 0.15), (140.0, 0.0), (180.0, 0.0),
)


def preset_name(name: str) -> str:
    """Return the canonical preset name or raise ``ValueError``."""
    if not isinstance(name, str) or name not in PRESETS:
        raise ValueError("preset must be one of " + ", ".join(PRESET_ORDER))
    return name


def preset_catalog() -> list[dict[str, Any]]:
    """Describe the five motion presets."""
    rows = []
    for name in PRESET_ORDER:
        spec = PRESETS[name]
        rows.append({
            "preset": name,
            "label": spec["label"],
            "app_label": spec["app_label"],
            "peak_elevation_deg": spec["peak_elevation_deg"],
            "plane_peak_deg": spec["plane_peak_deg"],
            "peak_external_rotation_deg": spec["peak_external_rotation_deg"],
        })
    return rows


def motion_phase(time_s: float, duration_s: float = DEFAULT_DURATION_S) -> float:
    """Raise-and-return progress in ``[0, 1]``: 0 at both ends, 1 at mid cycle."""
    time_s = validate_finite(time_s, "time_s")
    duration_s = validate_finite(duration_s, "duration_s", positive=True)
    if time_s < 0.0 or time_s > duration_s:
        raise ValueError("time_s must be within [0, duration_s]")
    return 0.5 * (1.0 - math.cos(2.0 * math.pi * time_s / duration_s))


def _lerp(a: float, b: float, s: float) -> float:
    return a + (b - a) * s


def _interp_table(table: tuple[tuple[float, float], ...], x: float) -> float:
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in itertools.pairwise(table):
        if x <= x1:
            return _lerp(y0, y1, (x - x0) / (x1 - x0))
    return table[-1][1]


def arm_angles(preset: str, phase: float) -> dict[str, float]:
    """Upper-arm angles and plane of elevation at a raise progress ``phase``."""
    spec = PRESETS[preset_name(preset)]
    phase = validate_finite(phase, "phase")
    elevation = _lerp(REST_ELEVATION_DEG, spec["peak_elevation_deg"], phase)
    plane = _lerp(spec["plane_start_deg"], spec["plane_peak_deg"], phase)
    external = _lerp(REST_EXTERNAL_ROTATION_DEG, spec["peak_external_rotation_deg"], phase)
    # Signed components of the elevation in the sagittal and frontal planes;
    # they stay valid above 90 deg, where the arm passes overhead.
    flexion = elevation * math.sin(math.radians(plane))
    abduction = elevation * math.cos(math.radians(plane))
    return {
        "elevation_deg": elevation,
        "plane_of_elevation_deg": plane,
        "flexion_deg": flexion,
        "abduction_deg": abduction,
        "external_rotation_deg": external,
    }


def scapular_kinematics(preset: str, elevation_deg: float, phase: float) -> dict[str, float]:
    """Scapular upward rotation, internal rotation and posterior tilt."""
    spec = PRESETS[preset_name(preset)]
    span = PEAK_FLEXION_DEG - REST_ELEVATION_DEG
    gain = (PEAK_FLEXION_SCAPULAR_UPWARD_ROTATION_DEG - REST_SCAPULAR_UPWARD_ROTATION_DEG) / span
    elevation_gain = max(0.0, elevation_deg - REST_ELEVATION_DEG)
    upward = REST_SCAPULAR_UPWARD_ROTATION_DEG + gain * spec["scapular_upward_gain"] * elevation_gain
    lift = min(1.0, elevation_gain / span)
    internal = _lerp(REST_SCAPULAR_INTERNAL_ROTATION_DEG, PEAK_SCAPULAR_INTERNAL_ROTATION_DEG, lift)
    posterior = _lerp(REST_SCAPULAR_POSTERIOR_TILT_DEG, PEAK_SCAPULAR_POSTERIOR_TILT_DEG, lift)
    if preset == "external_rotation_1st":
        # Arm stays at the side: the scapula retracts (less internal rotation)
        # instead of rotating upward.
        internal = _lerp(REST_SCAPULAR_INTERNAL_ROTATION_DEG, 20.0, phase)
        posterior = _lerp(REST_SCAPULAR_POSTERIOR_TILT_DEG, -8.0, phase)
    return {
        "scapular_upward_rotation_deg": upward,
        "scapular_internal_rotation_deg": internal,
        "scapular_posterior_tilt_deg": posterior,
    }


def scapulohumeral_rhythm_ratio(elevation_deg: float, scapular_upward_rotation_deg: float) -> float | None:
    """Humerothoracic elevation divided by scapular upward rotation (``None`` if undefined)."""
    elevation_deg = validate_finite(elevation_deg, "elevation_deg")
    upward = validate_finite(scapular_upward_rotation_deg, "scapular_upward_rotation_deg")
    if upward <= 1e-9:
        return None
    return elevation_deg / upward


def subacromial_clearance_mm(
    elevation_deg: float,
    scapular_upward_rotation_deg: float,
    scapular_internal_rotation_deg: float,
    scapular_posterior_tilt_deg: float,
    *,
    upward_rotation_scale: float = 1.0,
) -> float:
    """Model acromiohumeral distance (mm).

    The space narrows as the humerus elevates through the mid-range and as the
    scapula rotates internally or tilts anteriorly; scapular upward rotation
    and posterior tilt open it. ``upward_rotation_scale`` below 1 models
    reduced scapular upward rotation, which lets the humeral head migrate
    upward and narrows the space. ``scapular_upward_rotation_deg`` is the
    nominal (unscaled) upward rotation.
    """
    elevation_deg = validate_finite(elevation_deg, "elevation_deg")
    validate_finite(scapular_upward_rotation_deg, "scapular_upward_rotation_deg")
    internal = validate_finite(scapular_internal_rotation_deg, "scapular_internal_rotation_deg")
    posterior = validate_finite(scapular_posterior_tilt_deg, "scapular_posterior_tilt_deg")
    scale = validate_finite(upward_rotation_scale, "upward_rotation_scale", nonnegative=True)
    span = PEAK_FLEXION_DEG - REST_ELEVATION_DEG
    elevation_gain = max(0.0, elevation_deg - REST_ELEVATION_DEG)
    lift = min(1.0, elevation_gain / span)
    upward_delta = scale * max(0.0, scapular_upward_rotation_deg - REST_SCAPULAR_UPWARD_ROTATION_DEG)
    nominal_upward_delta = max(0.0, scapular_upward_rotation_deg - REST_SCAPULAR_UPWARD_ROTATION_DEG)
    internal_delta = internal - REST_SCAPULAR_INTERNAL_ROTATION_DEG
    posterior_delta = posterior - REST_SCAPULAR_POSTERIOR_TILT_DEG
    # Superior migration of the humeral head is largest in the mid-range.
    migration = 4.0 * math.sin(math.pi * min(1.0, elevation_gain / span)) ** 0.8
    clearance = (
        REST_SUBACROMIAL_CLEARANCE_MM
        - migration
        + 0.035 * upward_delta * lift
        - 0.14 * (nominal_upward_delta - upward_delta) * lift
        - 0.060 * max(0.0, internal_delta)
        + 0.020 * posterior_delta * lift
    )
    return max(MIN_SUBACROMIAL_CLEARANCE_MM, clearance)


def arm_in_slice_fraction(elevation_deg: float) -> float:
    """Fraction of the upper arm crossed by the fixed axial slice (1 hanging, 0 overhead)."""
    return _interp_table(_ARM_IN_SLICE, validate_finite(elevation_deg, "elevation_deg"))


def cross_section_csa(elevation_deg: float, activation: float) -> dict[str, float]:
    """Axial CSA (cm^2) of the six upper-arm muscles at the T12-level slice."""
    fraction = arm_in_slice_fraction(elevation_deg)
    activation = validate_finite(activation, "activation", nonnegative=True)
    bulge = 1.0 + 0.10 * min(1.0, activation)
    return {
        muscle: REFERENCE_CSA_CM2[muscle] * fraction * bulge
        for muscle in CROSS_SECTION_MUSCLES
    }


def beer_lambert_transmission(attenuation: float) -> float:
    """``I / I0 = exp(-attenuation)``."""
    attenuation = validate_finite(attenuation, "attenuation", nonnegative=True)
    return math.exp(-attenuation)


# View geometry: (soft-tissue thickness cm, bone thickness cm) of the thorax at rest.
_VIEW_THORAX = {
    "true_ap": (22.0, 3.0),
    "true_lateral": (32.0, 3.5),
    "scapular_y": (26.0, 4.5),
}


def xray_view(view: str, elevation_deg: float, external_rotation_deg: float) -> dict[str, float]:
    """Simulated Beer-Lambert attenuation of one X-ray view ray through the shoulder."""
    if view not in _VIEW_THORAX:
        raise ValueError("view must be one of " + ", ".join(XRAY_VIEWS))
    elevation_deg = validate_finite(elevation_deg, "elevation_deg")
    external_rotation_deg = validate_finite(external_rotation_deg, "external_rotation_deg")
    soft, bone = _VIEW_THORAX[view]
    lift = min(1.0, max(0.0, elevation_deg / 180.0))
    rotation = math.radians(external_rotation_deg)
    # The humeral head and proximal shaft overlap the glenoid differently per view.
    if view == "true_ap":
        bone_extra = 2.2 + 1.4 * lift * math.cos(rotation) ** 2
        soft_extra = 4.0 * (1.0 - 0.3 * lift)
    elif view == "true_lateral":
        bone_extra = 1.6 + 2.0 * lift
        soft_extra = 3.0 + 1.5 * lift
    else:
        bone_extra = 3.0 + 1.2 * lift * math.sin(rotation) ** 2 + 0.8 * lift
        soft_extra = 3.5 + 0.5 * lift
    soft_path = soft + soft_extra
    bone_path = bone + bone_extra
    attenuation = MU_SOFT_TISSUE_PER_CM * soft_path + MU_BONE_PER_CM * bone_path
    transmission = beer_lambert_transmission(attenuation)
    return {
        "soft_tissue_path_cm": soft_path,
        "bone_path_cm": bone_path,
        "path_length_cm": soft_path + bone_path,
        "attenuation": attenuation,
        "transmission": transmission,
        "optical_density": -math.log10(transmission),
    }


def emg_activation(preset: str, phase: float) -> dict[str, float]:
    """Agonist EMG activation (%) of the ten shoulder muscles at raise progress ``phase``."""
    preset = preset_name(preset)
    phase = validate_finite(phase, "phase")
    peaks = EMG_PEAK_PERCENT[preset]
    drive = max(0.0, phase) ** 1.15
    out = {}
    for muscle in EMG_MUSCLES:
        value = EMG_BASELINE_PERCENT + (peaks[muscle] - EMG_BASELINE_PERCENT) * drive
        out[muscle] = min(100.0, max(0.0, value))
    return out


def _sample_count(sample_count: int) -> int:
    count = validate_positive_int(sample_count, "sample_count")
    if count < 2:
        raise ValueError("sample_count must be at least 2")
    return count


def shoulder_state(
    preset: str = "flexion",
    phase: float = 0.0,
    *,
    upward_rotation_scale: float = 1.0,
    impingement_threshold_mm: float = DEFAULT_IMPINGEMENT_THRESHOLD_MM,
) -> dict[str, Any]:
    """All shoulder readouts at one raise progress ``phase`` in ``[0, 1]``."""
    preset = preset_name(preset)
    phase = validate_finite(phase, "phase")
    if phase < 0.0 or phase > 1.0:
        raise ValueError("phase must be within [0, 1]")
    scale = validate_finite(upward_rotation_scale, "upward_rotation_scale", nonnegative=True)
    threshold = validate_finite(impingement_threshold_mm, "impingement_threshold_mm", positive=True)
    arm = arm_angles(preset, phase)
    scapula = scapular_kinematics(preset, arm["elevation_deg"], phase)
    upward = scapula["scapular_upward_rotation_deg"]
    effective_upward = REST_SCAPULAR_UPWARD_ROTATION_DEG + scale * (
        upward - REST_SCAPULAR_UPWARD_ROTATION_DEG
    )
    clearance = subacromial_clearance_mm(
        arm["elevation_deg"],
        upward,
        scapula["scapular_internal_rotation_deg"],
        scapula["scapular_posterior_tilt_deg"],
        upward_rotation_scale=scale,
    )
    emg = emg_activation(preset, phase)
    activation = sum(emg.values()) / (100.0 * len(emg))
    csa = cross_section_csa(arm["elevation_deg"], activation)
    row: dict[str, Any] = {
        "phase": phase,
        "elevation_deg": arm["elevation_deg"],
        "plane_of_elevation_deg": arm["plane_of_elevation_deg"],
        "flexion_deg": arm["flexion_deg"],
        "abduction_deg": arm["abduction_deg"],
        "external_rotation_deg": arm["external_rotation_deg"],
        "scapular_upward_rotation_deg": effective_upward,
        "scapular_internal_rotation_deg": scapula["scapular_internal_rotation_deg"],
        "scapular_posterior_tilt_deg": scapula["scapular_posterior_tilt_deg"],
        "glenohumeral_elevation_deg": arm["elevation_deg"] - (
            effective_upward - REST_SCAPULAR_UPWARD_ROTATION_DEG
        ),
        "scapulohumeral_rhythm_ratio": scapulohumeral_rhythm_ratio(
            arm["elevation_deg"], effective_upward
        ),
        "subacromial_clearance_mm": clearance,
        "humeral_head_impingement": clearance < threshold,
        "arm_in_slice_fraction": arm_in_slice_fraction(arm["elevation_deg"]),
        "cross_section_depth_cm": CROSS_SECTION_DEPTH_CM,
    }
    for muscle in CROSS_SECTION_MUSCLES:
        row["csa_" + muscle + "_cm2"] = csa[muscle]
    row["upper_arm_csa_total_cm2"] = sum(csa.values())
    for view in XRAY_VIEWS:
        shot = xray_view(view, arm["elevation_deg"], arm["external_rotation_deg"])
        for key, value in shot.items():
            row["xray_" + view + "_" + key] = value
    for muscle in EMG_MUSCLES:
        row["emg_" + muscle + "_percent"] = emg[muscle]
    row["emg_mean_percent"] = sum(emg.values()) / len(emg)
    return row


def simulate_shoulder_motion(
    preset: str = "flexion",
    *,
    duration_s: float = DEFAULT_DURATION_S,
    sample_count: int = DEFAULT_SAMPLE_COUNT,
    upward_rotation_scale: float = 1.0,
    impingement_threshold_mm: float = DEFAULT_IMPINGEMENT_THRESHOLD_MM,
) -> dict[str, Any]:
    """Time-step one raise-and-return shoulder cycle of ``preset``."""
    preset = preset_name(preset)
    duration_s = validate_finite(duration_s, "duration_s", positive=True)
    count = _sample_count(sample_count)
    scale = validate_finite(upward_rotation_scale, "upward_rotation_scale", nonnegative=True)
    threshold = validate_finite(impingement_threshold_mm, "impingement_threshold_mm", positive=True)
    samples: list[dict[str, Any]] = []
    middle = (count - 1) / 2
    for index in range(count):
        time_s = duration_s * index / (count - 1)
        phase = motion_phase(time_s, duration_s)
        row: dict[str, Any] = {"time_s": time_s}
        row.update(shoulder_state(
            preset, phase,
            upward_rotation_scale=scale,
            impingement_threshold_mm=threshold,
        ))
        if index < middle:
            row["motion_direction"] = "raise"
        elif index > middle:
            row["motion_direction"] = "return"
        else:
            row["motion_direction"] = "peak"
        samples.append(row)
    samples = numbered_observations(samples)
    if preset == "external_rotation_1st":
        peak = max(samples, key=lambda row: (row["external_rotation_deg"], -row["time_s"]))
    else:
        peak = max(samples, key=lambda row: (row["elevation_deg"], -row["time_s"]))
    clearances = [row["subacromial_clearance_mm"] for row in samples]
    ratios = [
        row["scapulohumeral_rhythm_ratio"]
        for row in samples
        if row["scapulohumeral_rhythm_ratio"] is not None
    ]
    emg_peaks = {
        muscle: max(row["emg_" + muscle + "_percent"] for row in samples)
        for muscle in EMG_MUSCLES
    }
    return {
        "schema": "shoulder-motion/v1",
        "source": SOURCE_URL,
        "preset": preset,
        "label": PRESETS[preset]["label"],
        "duration_s": duration_s,
        "sample_count": count,
        "upward_rotation_scale": scale,
        "impingement_threshold_mm": threshold,
        "samples": samples,
        "peak_index": peak["step"],
        "peak_time_s": peak["time_s"],
        "peak_elevation_deg": peak["elevation_deg"],
        "peak_scapular_upward_rotation_deg": peak["scapular_upward_rotation_deg"],
        "peak_rhythm_ratio": peak["scapulohumeral_rhythm_ratio"],
        "min_rhythm_ratio": min(ratios) if ratios else None,
        "max_rhythm_ratio": max(ratios) if ratios else None,
        "min_subacromial_clearance_mm": min(clearances),
        "impingement_detected": any(row["humeral_head_impingement"] for row in samples),
        "impingement_sample_count": sum(1 for row in samples if row["humeral_head_impingement"]),
        "emg_peak_percent": emg_peaks,
        "returned_to_rest": all(
            abs(samples[0][key] - samples[-1][key]) <= 1e-9
            for key in ("elevation_deg", "flexion_deg", "abduction_deg", "external_rotation_deg")
        ),
        "animation_played": False,
    }


def simulate_shoulder_motion_presets(
    *,
    duration_s: float = DEFAULT_DURATION_S,
    sample_count: int = DEFAULT_SAMPLE_COUNT,
    upward_rotation_scale: float = 1.0,
    impingement_threshold_mm: float = DEFAULT_IMPINGEMENT_THRESHOLD_MM,
) -> dict[str, Any]:
    """Run every motion preset and summarize peak elevation, rhythm and clearance."""
    runs = {
        preset: simulate_shoulder_motion(
            preset,
            duration_s=duration_s,
            sample_count=sample_count,
            upward_rotation_scale=upward_rotation_scale,
            impingement_threshold_mm=impingement_threshold_mm,
        )
        for preset in PRESET_ORDER
    }
    summary = [
        {
            "preset": preset,
            "label": runs[preset]["label"],
            "peak_elevation_deg": runs[preset]["peak_elevation_deg"],
            "peak_scapular_upward_rotation_deg": runs[preset]["peak_scapular_upward_rotation_deg"],
            "peak_rhythm_ratio": runs[preset]["peak_rhythm_ratio"],
            "min_subacromial_clearance_mm": runs[preset]["min_subacromial_clearance_mm"],
            "impingement_detected": runs[preset]["impingement_detected"],
        }
        for preset in PRESET_ORDER
    ]
    return {
        "schema": "shoulder-motion-presets/v1",
        "source": SOURCE_URL,
        "preset_order": PRESET_ORDER,
        "presets": runs,
        "summary": summary,
        "animation_played": False,
    }
