"""Still acceptance for five illustrative experiments (no animation).

Waves that return, a lifting NaCl crystal, a wavy tear, and a delayed snap
keep only the printed labels. No wave speed, growth rate, wavelength, or
snap delay is invented. The falling chain reuses ``simulate_falling_chain``
and the vendored SSIS closed form. Video readings 1.59 Mg and 1.00 Mg stay
video labels.
"""

from __future__ import annotations

from typing import Any

from .exam_science_common import STANDARD_GRAVITY_MPS2
from .falling_chain_sim import simulate_falling_chain
from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_CHAIN_STEPS = 2000
DEFAULT_CHAIN_SAMPLES = 5
VIDEO_CHAIN_FALLING_MG = 1.59
VIDEO_CHAIN_REST_MG = 1.00
VIDEO_CHAIN_FALLING_FORMULA = "F = 3Mg·x/L"
VIDEO_CHAIN_REST_FORMULA = "F = Mg"
FOOTER_LABEL = "Illustrative models · Time scales vary by experiment"
WAVE_STATES = ("OUTWARD", "VERTICAL JOLT", "REFOCUSING")
CRYSTAL_CAPTION = "As brine evaporates, tiny salt crystals grow underneath and lift the cube."
TEAR_CAPTION = "The tool moves straight ahead. The crack swerves from side to side."
SNAP_STATES = ("RELAXING", "RELEASED")
CHAIN_CAPTION = "Stopping the falling links can push the reading above the chain's weight."


def _ssis():
    return load_ssis_reference("falling_chain")


def _facts():
    return load_ssis_reference("illustrative_experiments")


def falling_chain_closed_samples(
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
    sample_count: int = DEFAULT_CHAIN_SAMPLES,
) -> list[dict[str, Any]]:
    """Sample the vendored closed-form scale mass at existing time fractions."""
    ref = _ssis()
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(gravity, "gravity", positive=True)
    sample_count = validate_positive_int(sample_count, "sample_count")
    if sample_count < 2:
        raise ValueError("sample_count must be at least 2")
    t_end = ref.falling_chain_scale(0.0, mass_kg=mass, length_m=length, gravity=g)["fall_duration_s"]
    times = [t_end * i / (sample_count - 1) for i in range(sample_count)]
    times.append(1.25 * t_end)
    rows = []
    for time_s in times:
        row = ref.falling_chain_scale(time_s, mass_kg=mass, length_m=length, gravity=g)
        rows.append({
            "time_s": row["time_s"],
            "falling": row["falling"],
            "fallen_length_m": row["fallen_length_m"],
            "scale_mass_kg": row["scale_mass_kg"],
            "max_scale_mass_kg": row["max_scale_mass_kg"],
        })
    return rows


def observe_five_magic_experiments(
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
    steps: int = DEFAULT_CHAIN_STEPS,
    sample_count: int = DEFAULT_CHAIN_SAMPLES,
) -> dict[str, Any]:
    """Accept labeled stills; reuse the existing falling-chain discrete sim."""
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(gravity, "gravity", positive=True)
    steps = validate_positive_int(steps, "steps")
    if steps < 10:
        raise ValueError("steps must be an integer >= 10")
    chain = simulate_falling_chain(
        mass_kg=mass, length_m=length, gravity=g, steps=steps)
    samples = falling_chain_closed_samples(
        mass_kg=mass, length_m=length, gravity=g, sample_count=sample_count)
    rest = samples[-1]
    peak_closed = samples[-2]
    facts = _facts().video_five_experiments_display_facts()
    waves = facts["waves_that_return"]
    crystal = facts["lifting_crystal"]
    tear = facts["wavy_tear"]
    snap = facts["delayed_snap"]
    chain_facts = facts["falling_chain"]
    return {
        "wave_states": tuple(waves["labels"]),
        "crystal_label": crystal["label"],
        "crystal_caption": crystal["caption"],
        "tear_caption": tear["caption"],
        "snap_states": tuple(snap["labels"]),
        "chain_caption": CHAIN_CAPTION,
        "footer_label": facts["footer"],
        "printed_wave_speed": bool(waves["wave_speed_printed"]),
        "printed_crystal_rate": bool(crystal["growth_rate_printed"]),
        "printed_wavelength": bool(tear["wavelength_printed"]),
        "printed_snap_delay": bool(snap["delay_time_printed"]),
        "invented_wave_speed": False,
        "invented_crystal_growth": bool(crystal["crystallization_kinetics_invented"]),
        "invented_wavelength": bool(tear["fracture_wavelength_invented"]),
        "invented_snap_delay": False,
        "animation_is_measurement": bool(facts["animation_is_measurement"]),
        "illustrative_vendor_path": str(ssis_vendor_path("illustrative_experiments_reference")),
        "chain": chain,
        "chain_samples": numbered_observations(samples),
        "closed_peak_scale_mass_kg": peak_closed["scale_mass_kg"],
        "closed_rest_scale_mass_kg": rest["scale_mass_kg"],
        "closed_max_scale_mass_kg": peak_closed["max_scale_mass_kg"],
        "discrete_peak_scale_mass_kg": chain["peak_scale_mass_kg"],
        "discrete_mean_scale_mass_kg": chain["mean_scale_mass_kg"],
        "video_falling_mg": chain_facts["verified_falling_scale_label_mg"],
        "video_rest_mg": chain_facts["verified_rest_scale_label_mg"],
        "video_falling_formula": chain_facts["falling_formula"],
        "video_rest_formula": chain_facts["rest_formula"],
        "model_reproduces_video_1_59": False,
        "vendor_path": str(ssis_vendor_path("falling_chain_reference")),
        "reused_falling_chain_sim": True,
    }


def chain_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still scale-mass samples from the SSIS closed form (no animation)."""
    data = res if res is not None else observe_five_magic_experiments()
    points = [(row["time_s"], row["scale_mass_kg"]) for row in data["chain_samples"]]
    if len(points) < 2:
        raise ValueError("chain still needs at least two samples")
    return {
        "title": "落下鎖の秤読み（閉形式標本）",
        "x_title": "t / s",
        "y_title": "scale mass / M",
        "anchors": {
            "落下中": points[-2],
            "静止": points[-1],
        },
        "elements": [{"type": "polyline", "name": "scale_mass", "points": points}],
    }
