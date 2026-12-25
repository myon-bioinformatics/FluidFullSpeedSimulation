"""Discrete negative-Poisson lattice compression (still samples, no search).

Three labeled 2D model lattices are pressed by the same compressive strain.
A rhombus widens, a square grid barely changes width, and a rotating square
thins. The printed Poisson ratio is horizontal change divided by vertical
change. Paper values −2.711 and −1.897 and dataset size 965,736 are external
labels, not results of this model. The 965,736-structure search is not rerun.
3D printing is not part of the source video. Standard library only.
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference

# Documented model geometry. Not a reconstruction of the video lattices.
DEFAULT_SIDE = 1.0
DEFAULT_RHOMBUS_HEIGHT = 1.2
DEFAULT_GRID_WIDTH = 1.6
DEFAULT_GRID_HEIGHT = 1.2
DEFAULT_SQUARE_ANGLE_DEG = 25.0
DEFAULT_STRAIN = 0.10
DEFAULT_STEPS = 4

# External paper / video labels. Not fitted, not reproduced by the model.
PAPER_POISSON_A = -2.711
PAPER_POISSON_B = -1.897
PAPER_DATASET_SIZE = 965_736
VIDEO_DEFORM_MAGNIFY = 12
VIDEO_PAPER_MAGNIFY = 6
PRINTING_IN_VIDEO = False

LATTICE_LABELS = ("widen", "barely", "thin")


def _side(side: float) -> float:
    return validate_finite(side, "side", positive=True)


def rhombus_width(height: float, *, side: float = DEFAULT_SIDE) -> float:
    """Width of a rhombus with fixed side and prescribed vertical diagonal."""
    height = validate_finite(height, "height", positive=True)
    side = _side(side)
    half = 0.5 * height
    if half >= side:
        raise ValueError("rhombus height must stay below twice the side")
    return 2.0 * math.sqrt(side * side - half * half)


def grid_width(height: float, *, width: float = DEFAULT_GRID_WIDTH) -> float:
    """Square-grid width stays at the labeled rest width."""
    validate_finite(height, "height", positive=True)
    return validate_finite(width, "width", positive=True)


def rotating_square_extent(angle_rad: float, *, side: float = DEFAULT_SIDE) -> float:
    """Axis-aligned extent of a square rotated by ``angle_rad`` in [0, π/4]."""
    angle_rad = validate_finite(angle_rad, "angle_rad", nonnegative=True)
    side = _side(side)
    if angle_rad > 0.25 * math.pi + 1e-15:
        raise ValueError("rotating-square angle must stay in [0, π/4]")
    return side * (math.cos(angle_rad) + math.sin(angle_rad))


def rotating_square_angle(height: float, *, side: float = DEFAULT_SIDE) -> float:
    """Invert extent = side·(cos θ + sin θ) for θ in [0, π/4]."""
    height = validate_finite(height, "height", positive=True)
    side = _side(side)
    scaled = height / (side * math.sqrt(2.0))
    if scaled < 1.0 / math.sqrt(2.0) - 1e-15 or scaled > 1.0 + 1e-15:
        raise ValueError("rotating-square height is outside [side, side·√2]")
    scaled = min(1.0, max(1.0 / math.sqrt(2.0), scaled))
    return math.asin(scaled) - 0.25 * math.pi


def printed_poisson_ratio(delta_width: float, delta_height: float) -> float:
    """Video wording: horizontal change divided by vertical change.

    The signed-length quotient is the SSIS literal helper. Engineering
    ``ν = −ε_transverse / ε_axial`` is recorded separately.
    """
    ref = load_ssis_reference("poisson_ratio")
    ratio = ref.video_horizontal_over_vertical(delta_width, delta_height)
    return 0.0 if ratio == 0.0 else ratio


def _rest_state(label: str) -> dict[str, float]:
    if label == "widen":
        height = DEFAULT_RHOMBUS_HEIGHT
        return {"height": height, "width": rhombus_width(height)}
    if label == "barely":
        return {"height": DEFAULT_GRID_HEIGHT, "width": DEFAULT_GRID_WIDTH}
    if label == "thin":
        angle = math.radians(DEFAULT_SQUARE_ANGLE_DEG)
        extent = rotating_square_extent(angle)
        return {"height": extent, "width": extent, "angle_rad": angle}
    raise ValueError(f"unknown lattice label: {label}")


def _compressed_width(label: str, height: float) -> float:
    if label == "widen":
        return rhombus_width(height)
    if label == "barely":
        return grid_width(height)
    if label == "thin":
        return rotating_square_extent(rotating_square_angle(height))
    raise ValueError(f"unknown lattice label: {label}")


def compress_lattice(
    label: str,
    *,
    strain: float = DEFAULT_STRAIN,
    steps: int = DEFAULT_STEPS,
) -> dict[str, Any]:
    """Press one labeled lattice in equal height decrements."""
    if label not in LATTICE_LABELS:
        raise ValueError(f"unknown lattice label: {label}")
    strain = validate_finite(strain, "strain", positive=True)
    if strain >= 1.0:
        raise ValueError("strain must be < 1")
    steps = validate_positive_int(steps, "steps")
    rest = _rest_state(label)
    samples = []
    for index in range(steps + 1):
        height = rest["height"] * (1.0 - strain * index / steps)
        width = rest["width"] if index == 0 else _compressed_width(label, height)
        samples.append({
            "step": index,
            "height": height,
            "width": width,
            "delta_height": height - rest["height"],
            "delta_width": width - rest["width"],
        })
    final = samples[-1]
    ref = load_ssis_reference("poisson_ratio")
    lengths = ref.poisson_from_signed_lengths(
        transverse_change=final["delta_width"],
        transverse_original=rest["width"],
        axial_change=final["delta_height"],
        axial_original=rest["height"],
    )
    ratio = printed_poisson_ratio(final["delta_width"], final["delta_height"])
    engineering = lengths["engineering_poisson_ratio"]
    if engineering == 0.0:
        engineering = 0.0
    return {
        "label": label,
        "rest_height": rest["height"],
        "rest_width": rest["width"],
        "final_height": final["height"],
        "final_width": final["width"],
        "delta_height": final["delta_height"],
        "delta_width": final["delta_width"],
        "printed_ratio": ratio,
        "engineering_poisson_ratio": engineering,
        "samples": numbered_observations(samples),
    }


def simulate_negative_poisson(
    *,
    strain: float = DEFAULT_STRAIN,
    steps: int = DEFAULT_STEPS,
) -> dict[str, Any]:
    """Accept equal discrete compression of the three labeled model lattices."""
    lattices = {
        label: compress_lattice(label, strain=strain, steps=steps)
        for label in LATTICE_LABELS
    }
    widen = lattices["widen"]
    barely = lattices["barely"]
    thin = lattices["thin"]
    ref = load_ssis_reference("poisson_ratio")
    facts = ref.video_poisson_display_facts()
    return {
        "strain": float(strain),
        "steps": int(steps),
        "lattices": lattices,
        "widen_ratio": widen["printed_ratio"],
        "barely_ratio": barely["printed_ratio"],
        "thin_ratio": thin["printed_ratio"],
        "widen_engineering": widen["engineering_poisson_ratio"],
        "barely_engineering": barely["engineering_poisson_ratio"],
        "thin_engineering": thin["engineering_poisson_ratio"],
        "widen_accepted": widen["delta_width"] > 0.0 and widen["engineering_poisson_ratio"] > 0.0,
        "barely_accepted": abs(barely["delta_width"]) <= 1e-15,
        "thin_accepted": thin["delta_width"] < 0.0 and thin["engineering_poisson_ratio"] < 0.0,
        "equal_strain": True,
        "paper_poisson_a": ref.PAPER_OPTIMIZED_NU21,
        "paper_poisson_b": ref.PAPER_TRAINING_MINIMUM_NU21,
        "paper_dataset_size": ref.PAPER_DATASET_SIZE,
        "paper_values_are_model_results": False,
        "search_rerun": False,
        "printing_in_video": facts["video_itself_says_3d_printed"],
        "video_deform_magnify": VIDEO_DEFORM_MAGNIFY,
        "video_paper_magnify": VIDEO_PAPER_MAGNIFY,
        "model_matches_paper_a": False,
        "model_matches_paper_b": False,
        "video_facts": facts,
    }


def width_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polylines of lattice width versus compression step."""
    data = res if res is not None else simulate_negative_poisson()
    elements = []
    for label in LATTICE_LABELS:
        samples = data["lattices"][label]["samples"]
        elements.append({
            "type": "polyline",
            "name": label,
            "points": [(row["step"], row["width"]) for row in samples],
        })
    return {
        "title": "三格子の幅（離散圧縮）",
        "x_title": "圧縮ステップ",
        "y_title": "幅",
        "anchors": {
            "widen始点": (
                data["lattices"]["widen"]["samples"][0]["step"],
                data["lattices"]["widen"]["samples"][0]["width"],
            ),
            "thin終点": (
                data["lattices"]["thin"]["samples"][-1]["step"],
                data["lattices"]["thin"]["samples"][-1]["width"],
            ),
        },
        "elements": elements,
    }
