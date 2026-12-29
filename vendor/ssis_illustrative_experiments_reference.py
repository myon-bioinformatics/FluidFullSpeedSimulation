"""Labeled references for five illustrative physics experiments (stdlib only).

Source: https://x.com/rwphysics/status/2134352289829937424 quoting
https://x.com/PhilosophyOfPhy/status/2134144407477932335

Footer printed: "Illustrative models - Time scales vary by experiment".
The animation is not a measurement.

1. Waves that return. Caption: a vertical jolt sends part of the wave
   back toward its source. Labels seen: OUTWARD, VERTICAL JOLT,
   REFOCUSING. No wave speed, depth, or reflection coefficient is
   printed. ``returning_wave_split_model`` is a labeled circular-wave
   split, not the video's dispersion law.
2. Lifting crystal. Label NaCl · TIME-LAPSE. Caption: as brine
   evaporates, tiny salt crystals grow underneath and lift the cube.
   No mass, height, or growth rate is printed. No crystallization
   kinetics are invented here.
3. Wavy tear. Caption: the tool moves straight ahead; the crack
   swerves. No wavelength or speed is printed. No fracture wavelength
   is invented here.
4. Falling chain. Already implemented in
   ``ssislib.falling_chain_reference.falling_chain_scale``. The video
   writes ``F = 3Mg·x/L`` while falling and ``F = Mg`` at rest. The
   module letter ``y`` is the same fallen-length fraction as video
   ``x``. Verified sampled-frame labels: 1.59 Mg during the fall and
   1.00 Mg at rest. No other scale readings are registered.
5. Delayed snap. Labels RELAXING then RELEASED. Caption: the rubber
   shell slowly relaxes, then suddenly springs back. No energy or
   delay time is printed. ``delayed_snap_bistable_model`` reuses the
   AFIR double-well energy as a labeled bistable model.
"""

from __future__ import annotations

import math

from ssislib.afir_linear_bias_reference import (
    DEFAULT_BARRIER_HEIGHT,
    PRODUCT_X,
    REACTANT_X,
    double_well_model_energy,
)
from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.falling_chain_reference import falling_chain_scale
from ssislib.vacuum_validation import _finite

FOOTER_LABEL = "Illustrative models - Time scales vary by experiment"
VIDEO_FALLING_SCALE_LABEL = 1.59
VIDEO_REST_SCALE_LABEL = 1.00
VIDEO_CHAIN_FALLING_FORMULA = "F = 3Mg·x/L"
VIDEO_CHAIN_REST_FORMULA = "F = Mg"
RETURNING_WAVE_MODEL_NAME = "labeled_circular_returning_wave"
DELAYED_SNAP_MODEL_NAME = "labeled_bistable_delayed_snap"


def video_five_experiments_display_facts() -> dict[str, object]:
    """Return on-screen labels and captions; these are not measurements."""
    return {
        "source": "https://x.com/rwphysics/status/2134352289829937424",
        "quoted_source": "https://x.com/PhilosophyOfPhy/status/2134144407477932335",
        "footer": FOOTER_LABEL,
        "animation_is_measurement": False,
        "waves_that_return": {
            "caption": "A vertical jolt sends part of the wave back toward its source.",
            "labels": ("OUTWARD", "VERTICAL JOLT", "REFOCUSING"),
            "wave_speed_printed": False,
            "depth_printed": False,
            "reflection_coefficient_printed": False,
            "dispersion_law_printed": False,
        },
        "lifting_crystal": {
            "label": "NaCl · TIME-LAPSE",
            "caption": "As brine evaporates, tiny salt crystals grow underneath and lift the cube.",
            "mass_printed": False,
            "height_printed": False,
            "growth_rate_printed": False,
            "crystallization_kinetics_invented": False,
        },
        "wavy_tear": {
            "caption": "The tool moves straight ahead. The crack swerves from side to side.",
            "wavelength_printed": False,
            "speed_printed": False,
            "fracture_wavelength_invented": False,
        },
        "falling_chain": {
            "falling_formula": VIDEO_CHAIN_FALLING_FORMULA,
            "rest_formula": VIDEO_CHAIN_REST_FORMULA,
            "video_fallen_length_letter": "x",
            "module_fallen_length_letter": "y",
            "x_over_L_equals_y_over_L": True,
            "verified_falling_scale_label_mg": VIDEO_FALLING_SCALE_LABEL,
            "verified_rest_scale_label_mg": VIDEO_REST_SCALE_LABEL,
            "other_scale_readings_registered": False,
        },
        "delayed_snap": {
            "labels": ("RELAXING", "RELEASED"),
            "caption": "The rubber shell slowly relaxes, then suddenly springs back.",
            "energy_printed": False,
            "delay_time_printed": False,
        },
    }


def falling_chain_video_reference(
    time_s: float,
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
) -> dict[str, float | bool | str]:
    """Return the existing falling-chain scale, with video ``x`` identified as ``y``."""
    state = falling_chain_scale(
        time_s, mass_kg=mass_kg, length_m=length_m, gravity=gravity
    )
    length = float(length_m)
    fallen = float(state["fallen_length_m"])
    mass = float(mass_kg)
    gravity_val = float(gravity)
    frac = fallen / length
    video_force = (
        3.0 * mass * gravity_val * frac if state["falling"] else mass * gravity_val
    )
    return {
        **state,
        "video_fallen_length_letter": "x",
        "module_fallen_length_letter": "y",
        "fallen_length_fraction": frac,
        "video_force_n": video_force,
        "verified_falling_scale_label_mg": VIDEO_FALLING_SCALE_LABEL,
        "verified_rest_scale_label_mg": VIDEO_REST_SCALE_LABEL,
    }


def returning_wave_split_model(
    radius: float,
    time_s: float,
    *,
    wave_speed: float,
    jolt_time_s: float,
    reflection_fraction: float,
) -> dict[str, float | str | bool]:
    """Return a labeled circular outgoing/returning wave split.

    ``wave_speed``, ``jolt_time_s``, and ``reflection_fraction`` are model
    inputs. They are not printed on the video and are not a dispersion law.
    """
    r = _finite(radius, "radius", nonnegative=True)
    t = _finite(time_s, "time_s", nonnegative=True)
    speed = _finite(wave_speed, "wave_speed", positive=True)
    t_jolt = _finite(jolt_time_s, "jolt_time_s", nonnegative=True)
    reflection = _finite(reflection_fraction, "reflection_fraction", nonnegative=True)
    if reflection > 1.0:
        raise ValueError("reflection_fraction must lie in [0, 1]")

    outgoing_radius = speed * t
    returning = t >= t_jolt
    returning_radius = speed * (t - t_jolt) if returning else 0.0
    return {
        "model_name": RETURNING_WAVE_MODEL_NAME,
        "labeled_model": True,
        "video_measurement": False,
        "dispersion_law_claimed": False,
        "radius": r,
        "time_s": t,
        "wave_speed": speed,
        "jolt_time_s": t_jolt,
        "reflection_fraction": reflection,
        "outgoing_radius": outgoing_radius,
        "returning": returning,
        "returning_radius": returning_radius,
        "on_outgoing_front": math.isclose(r, outgoing_radius, rel_tol=0.0, abs_tol=1e-12),
        "on_returning_front": returning
        and math.isclose(r, returning_radius, rel_tol=0.0, abs_tol=1e-12),
    }


def delayed_snap_bistable_model(
    coordinate: float,
    *,
    barrier_height: float = DEFAULT_BARRIER_HEIGHT,
) -> dict[str, float | str | bool]:
    """Return the labeled bistable double-well used for the delayed-snap shell.

    Reuses ``double_well_model_energy``. The barrier and well coordinates
    are model values, not a printed energy or delay time.
    """
    x = _finite(coordinate, "coordinate")
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    energy = double_well_model_energy(x, barrier_height=barrier)
    if x > 0.0:
        well = "relaxing_well"
    elif x < 0.0:
        well = "released_well"
    else:
        well = "barrier"
    return {
        "model_name": DELAYED_SNAP_MODEL_NAME,
        "labeled_model": True,
        "video_measurement": False,
        "energy_printed": False,
        "delay_time_printed": False,
        "coordinate": x,
        "barrier_height": barrier,
        "energy": energy,
        "relaxing_well": REACTANT_X,
        "released_well": PRODUCT_X,
        "well": well,
        "energy_at_relaxing_well": double_well_model_energy(
            REACTANT_X, barrier_height=barrier
        ),
        "energy_at_released_well": double_well_model_energy(
            PRODUCT_X, barrier_height=barrier
        ),
        "energy_at_barrier": double_well_model_energy(0.0, barrier_height=barrier),
    }
