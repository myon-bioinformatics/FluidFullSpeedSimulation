"""Poisson-ratio strain conventions and a labeled re-entrant model (stdlib only).

Engineering definition used for signed strains
----------------------------------------------
``ε = ΔL / L0`` (engineering / nominal strain).

``ν = −ε_transverse / ε_axial``.

A pressed specimen has ``ε_axial < 0``. An auxetic lattice that gets thinner
under that press also has ``ε_transverse < 0``, so the engineering ratio is
negative. The same engineering sign holds in tension.

Video wording and sign ambiguity
--------------------------------
The explainer writes Poisson ratio = horizontal change ÷ vertical change
(``横の変化 ÷ 縦の変化``) and shows a pressed auxetic lattice getting thinner.
That wording does not print whether “change” is a signed length change, a
signed strain, or a magnitude, and it does not print the engineering minus
sign. If both signed changes of a pressed auxetic lattice are negative, the
literal quotient is positive, which cannot be the video’s displayed negative
values. This module therefore keeps three quantities separate:

1. ``video_horizontal_over_vertical`` — the literal quotient of the two
   supplied changes, with no added minus sign.
2. ``engineering_poisson_ratio`` — ``ν = −ε_transverse / ε_axial``.
3. Video / paper display values — recorded as published or on-screen
   numbers, not as a recomputed lattice homogenization.

The video itself only says “2023”. Matching published values (calculation,
not a fabricated measurement) are from Nature Communications 2023,
DOI 10.1038/s41467-023-42068-x: dataset 965,736, optimized ``ν21 = −2.711``,
training-set minimum ``ν21,min = −1.897``. This module does not run that
965,736-structure search, does not implement a VAE, and does not invent
the optimized truss geometry.

The caption says the lattice could be 3D printed; the video does not report
a print or a measured Poisson ratio. The video says the paper is calculation
only.

Optional re-entrant model
-------------------------
``reentrant_honeycomb_poisson_ratio_model`` is the textbook 2D Gibson–Ashby
hinging/bending ratio
``ν12 = cos²θ / ((h/l + sin θ) sin θ)``.
It is a labeled model, not the paper lattice.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

# Video display / caption facts. The video names only the year 2023.
VIDEO_YEAR_LABEL = "2023"
VIDEO_PRESSED_AUXETIC_GETS_THINNER = True
VIDEO_REPORTS_CALCULATION_ONLY = True
VIDEO_REPORTS_FABRICATED_MEASUREMENT = False
VIDEO_CAPTION_SAYS_COULD_BE_3D_PRINTED = True
VIDEO_ITSELF_SAYS_3D_PRINTED = False
VIDEO_WORDING_HORIZONTAL_OVER_VERTICAL = "横の変化 ÷ 縦の変化"

# Matching published values from Zheng et al., Nat. Commun. 14, 7563 (2023).
# DOI 10.1038/s41467-023-42068-x. Not recomputed here.
PAPER_DOI = "10.1038/s41467-023-42068-x"
PAPER_DATASET_SIZE = 965736
PAPER_OPTIMIZED_NU21 = -2.711
PAPER_TRAINING_MINIMUM_NU21 = -1.897


def video_poisson_display_facts() -> dict[str, float | int | bool | str]:
    """Return video wording and the matching published values, kept separate."""
    return {
        "video_year_label": VIDEO_YEAR_LABEL,
        "video_wording": VIDEO_WORDING_HORIZONTAL_OVER_VERTICAL,
        "video_wording_sign_is_ambiguous": True,
        "video_pressed_auxetic_gets_thinner": VIDEO_PRESSED_AUXETIC_GETS_THINNER,
        "video_says_calculation_only": VIDEO_REPORTS_CALCULATION_ONLY,
        "video_reports_fabricated_measurement": VIDEO_REPORTS_FABRICATED_MEASUREMENT,
        "caption_says_could_be_3d_printed": VIDEO_CAPTION_SAYS_COULD_BE_3D_PRINTED,
        "video_itself_says_3d_printed": VIDEO_ITSELF_SAYS_3D_PRINTED,
        "matching_paper_doi": PAPER_DOI,
        "matching_paper_dataset_size": PAPER_DATASET_SIZE,
        "matching_paper_optimized_nu21": PAPER_OPTIMIZED_NU21,
        "matching_paper_training_minimum_nu21": PAPER_TRAINING_MINIMUM_NU21,
        "paper_values_recomputed": False,
        "optimized_truss_geometry_invented": False,
    }


def engineering_strain(length_change: float, original_length: float) -> float:
    """Return engineering strain ``ε = ΔL / L0`` with signed ``ΔL``."""
    delta = _finite(length_change, "length_change")
    length0 = _finite(original_length, "original_length", positive=True)
    return delta / length0


def engineering_poisson_ratio(
    transverse_strain: float,
    axial_strain: float,
) -> float:
    """Return the engineering ratio ``ν = −ε_transverse / ε_axial``."""
    eps_t = _finite(transverse_strain, "transverse_strain")
    eps_a = _finite(axial_strain, "axial_strain")
    if eps_a == 0.0:
        raise ValueError("axial_strain must be nonzero")
    return -eps_t / eps_a


def video_horizontal_over_vertical(
    horizontal_change: float,
    vertical_change: float,
) -> float:
    """Return the video’s literal quotient horizontal change ÷ vertical change.

    No engineering minus sign is applied. Signs of the inputs are the
    caller's responsibility; the video wording does not define them.
    """
    horizontal = _finite(horizontal_change, "horizontal_change")
    vertical = _finite(vertical_change, "vertical_change")
    if vertical == 0.0:
        raise ValueError("vertical_change must be nonzero")
    return horizontal / vertical


def poisson_from_signed_lengths(
    *,
    transverse_change: float,
    transverse_original: float,
    axial_change: float,
    axial_original: float,
) -> dict[str, float]:
    """Return strains and the engineering Poisson ratio from signed length changes."""
    eps_t = engineering_strain(transverse_change, transverse_original)
    eps_a = engineering_strain(axial_change, axial_original)
    return {
        "transverse_strain": eps_t,
        "axial_strain": eps_a,
        "engineering_poisson_ratio": engineering_poisson_ratio(eps_t, eps_a),
        "video_literal_horizontal_over_vertical": video_horizontal_over_vertical(
            transverse_change, axial_change
        ),
    }


def pressed_auxetic_engineering_example(
    *,
    axial_original: float = 1.0,
    axial_change: float = -0.10,
    transverse_original: float = 1.0,
    transverse_change: float = -0.04,
) -> dict[str, float | bool]:
    """Return a pressed-auxetic sign check: both strains negative, ``ν < 0``.

    Defaults are a labeled illustration, not a measurement and not the
    paper lattice. The video only requires that a pressed auxetic lattice
    gets thinner.
    """
    axial0 = _finite(axial_original, "axial_original", positive=True)
    trans0 = _finite(transverse_original, "transverse_original", positive=True)
    d_axial = _finite(axial_change, "axial_change")
    d_trans = _finite(transverse_change, "transverse_change")
    if d_axial >= 0.0:
        raise ValueError("pressed example requires axial_change < 0")
    if d_trans >= 0.0:
        raise ValueError("pressed auxetic example requires transverse_change < 0")
    row = poisson_from_signed_lengths(
        transverse_change=d_trans,
        transverse_original=trans0,
        axial_change=d_axial,
        axial_original=axial0,
    )
    row.update(
        {
            "pressed": True,
            "got_thinner": True,
            "engineering_poisson_ratio_is_negative": row["engineering_poisson_ratio"]
            < 0.0,
            "video_literal_quotient_is_positive": row[
                "video_literal_horizontal_over_vertical"
            ]
            > 0.0,
        }
    )
    return row


def reentrant_honeycomb_poisson_ratio_model(
    h_over_l: float,
    theta_rad: float,
) -> dict[str, float | str | bool]:
    """Return the textbook 2D re-entrant honeycomb ``ν12`` model.

    ``ν12 = cos²θ / ((h/l + sin θ) sin θ)`` with ``θ`` the inclined-strut
    angle from the horizontal. Negative ``θ`` is re-entrant / auxetic.
    This is a labeled model, not the Nature Communications lattice.
    """
    ratio = _finite(h_over_l, "h_over_l", positive=True)
    theta = _finite(theta_rad, "theta_rad")
    sine = math.sin(theta)
    cosine = math.cos(theta)
    denom_geom = ratio + sine
    if sine == 0.0:
        raise ValueError("theta_rad must give a nonzero sin(theta)")
    if denom_geom <= 0.0:
        raise ValueError("h_over_l + sin(theta) must be positive")
    nu12 = (cosine * cosine) / (denom_geom * sine)
    return {
        "model_name": "gibson_ashby_reentrant_honeycomb_2d",
        "h_over_l": ratio,
        "theta_rad": theta,
        "nu12": nu12,
        "auxetic": nu12 < 0.0,
        "is_paper_lattice": False,
    }
