"""1D AFIR-style linear-bias double-well model (stdlib only).

This module is a documented *model*, not the video DFT calculation and not a
quantum-chemical AFIR search. It adds a linear bias so a barrier on a stated
double-well potential can be crossed, then removes the bias and reports the
unbiased energies on that same coordinate path.

Named model
-----------
``afir_linear_bias_double_well``

- Coordinate ``x`` runs from the reactant well ``x = +1`` to the product well
  ``x = -1``.
- Unbiased model potential: ``E(x) = B (x² − 1)²``.
  Minima ``E(±1) = 0``; barrier ``E(0) = B``. Default ``B = 1`` in model
  energy units. ``B`` is not 2.1 eV and is not taken from the video.
- Linear bias that pushes toward smaller ``x`` (fragments closer):
  ``F(x) = E(x) + α x``.
- Critical bias for this potential:
  ``α_crit = 8 B / (3 √3)``, because
  ``E'(x) = 4 B x (x² − 1)`` and ``min_{x ∈ [-1, 1]} E'(x) = −8 B / (3 √3)``.
  For ``α > α_crit``, ``F`` has no interior barrier on the reactant-to-product
  interval: a downhill walk from ``x = +1`` reaches ``x = −1``.
- After the walk, the bias is removed. The unbiased maximum on the same
  1D coordinate path remains ``B``. That pushed path is approximate: it is
  the model coordinate scan, not a refined minimum-energy path. Path and
  pass refinement (for example NEB) is documented as a later step and is
  not implemented here.

What this is not
----------------
- Not DFT, not a 96-orientation scan, and not a reproduction of the video
  display values 2.1 eV, 1.2 eV, 0/96, or 67/96.
- Not Maeda–Morokuma production AFIR: no weighted atom-pair distances, no
  Lennard-Jones ``α(γ)`` map, and no printed video formula or ``γ``.
- ``ssislib.optimization_primitives`` is simulated annealing and routing,
  not AFIR. Existing reaction modules are kinetic ODEs, not AFIR.

Video display values (not recomputed here)
------------------------------------------
Source: https://x.com/gijutsu_himitsu/status/2134487437699396013
Gas-phase CO2 + water toward carbonic acid.

- One water: 0 of 96 orientations reacted; pass height 2.1 eV by DFT.
- Two waters: 67 of 96 became carbonic acid; pass height 1.2 eV; hydrogen
  relay.
- The pushed path is approximate. Remove the force and refine the path
  and pass, for example with NEB.
- No AFIR formula and no gamma parameter are printed.
- No guarantee that every path was found.
"""

from __future__ import annotations

import math

from ssislib.calculus import derivative
from ssislib.vacuum_validation import _finite

MODEL_NAME = "afir_linear_bias_double_well"
REACTANT_X = 1.0
PRODUCT_X = -1.0
DEFAULT_BARRIER_HEIGHT = 1.0
DEFAULT_PATH_SAMPLES = 201

# Video display values. These are labels from the explainer, not model results.
VIDEO_ONE_WATER_ORIENTATIONS_REACTED = 0
VIDEO_ORIENTATION_COUNT = 96
VIDEO_ONE_WATER_PASS_HEIGHT_EV = 2.1
VIDEO_TWO_WATER_ORIENTATIONS_REACTED = 67
VIDEO_TWO_WATER_PASS_HEIGHT_EV = 1.2
VIDEO_AFIR_FORMULA_PRINTED = False
VIDEO_GAMMA_PRINTED = False


def video_afir_display_facts() -> dict[str, float | int | bool | str]:
    """Return the explainer's on-screen values, labeled as video display values."""
    return {
        "source": "video_display_values",
        "reaction": "gas-phase CO2 + water toward carbonic acid",
        "one_water_orientations_reacted": VIDEO_ONE_WATER_ORIENTATIONS_REACTED,
        "orientation_count": VIDEO_ORIENTATION_COUNT,
        "one_water_pass_height_ev": VIDEO_ONE_WATER_PASS_HEIGHT_EV,
        "two_water_orientations_reacted": VIDEO_TWO_WATER_ORIENTATIONS_REACTED,
        "two_water_pass_height_ev": VIDEO_TWO_WATER_PASS_HEIGHT_EV,
        "hydrogen_relay_two_waters": True,
        "pushed_path_is_approximate": True,
        "afir_formula_printed": VIDEO_AFIR_FORMULA_PRINTED,
        "gamma_printed": VIDEO_GAMMA_PRINTED,
        "every_path_found_guaranteed": False,
        "model_reproduces_video_dft": False,
    }


def double_well_model_energy(
    x: float,
    *,
    barrier_height: float = DEFAULT_BARRIER_HEIGHT,
) -> float:
    """Return ``E(x) = B (x² − 1)²`` for the named 1D double-well model."""
    coordinate = _finite(x, "x")
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    return barrier * (coordinate * coordinate - 1.0) ** 2


def linear_bias_model_potential(
    x: float,
    linear_bias: float,
    *,
    barrier_height: float = DEFAULT_BARRIER_HEIGHT,
) -> float:
    """Return the biased model potential ``F(x) = E(x) + α x``."""
    alpha = _finite(linear_bias, "linear_bias")
    return double_well_model_energy(x, barrier_height=barrier_height) + alpha * _finite(x, "x")


def linear_bias_model_slope(
    x: float,
    linear_bias: float,
    *,
    barrier_height: float = DEFAULT_BARRIER_HEIGHT,
) -> float:
    """Return ``F'(x)`` from ``ssislib.calculus.derivative`` of the biased potential."""
    alpha = _finite(linear_bias, "linear_bias")
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    return derivative(
        lambda coordinate: linear_bias_model_potential(
            coordinate, alpha, barrier_height=barrier
        ),
        x,
    )


def critical_linear_bias(*, barrier_height: float = DEFAULT_BARRIER_HEIGHT) -> float:
    """Return ``α_crit = 8 B / (3 √3)`` that flattens the model barrier."""
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    return 8.0 * barrier / (3.0 * math.sqrt(3.0))


def unbiased_model_barrier(*, barrier_height: float = DEFAULT_BARRIER_HEIGHT) -> float:
    """Return the unbiased model barrier ``B = E(0) − E(±1)``."""
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    return double_well_model_energy(0.0, barrier_height=barrier)


def _path_samples(samples: int) -> int:
    if type(samples) is not int or samples < 3:
        raise ValueError("path_samples must be an integer >= 3")
    return samples


def _coordinate_path(samples: int) -> list[float]:
    last = samples - 1
    return [REACTANT_X + (PRODUCT_X - REACTANT_X) * i / last for i in range(samples)]


def apply_then_remove_linear_bias(
    linear_bias: float,
    *,
    barrier_height: float = DEFAULT_BARRIER_HEIGHT,
    path_samples: int = DEFAULT_PATH_SAMPLES,
) -> dict[str, float | bool | str | list[float]]:
    """Apply ``F = E + α x``, walk from reactant to product, then remove the bias.

    The walk is a 1D scan of the named model coordinate. It is not a
    molecular-dynamics trajectory and not NEB. After the bias is removed,
    unbiased energies are reported on that same approximate path.
    """
    alpha = _finite(linear_bias, "linear_bias")
    barrier = _finite(barrier_height, "barrier_height", positive=True)
    samples = _path_samples(path_samples)
    xs = _coordinate_path(samples)
    unbiased = [double_well_model_energy(x, barrier_height=barrier) for x in xs]
    biased = [
        linear_bias_model_potential(x, alpha, barrier_height=barrier) for x in xs
    ]

    stuck_index = 0
    for i in range(1, samples):
        if biased[i] > biased[stuck_index] + 1e-15:
            break
        stuck_index = i
    crossed = stuck_index == samples - 1
    alpha_crit = critical_linear_bias(barrier_height=barrier)
    unbiased_max = max(unbiased)
    return {
        "model_name": MODEL_NAME,
        "barrier_height": barrier,
        "linear_bias": alpha,
        "critical_linear_bias": alpha_crit,
        "bias_exceeds_critical": alpha > alpha_crit,
        "reactant_x": REACTANT_X,
        "product_x": PRODUCT_X,
        "path_x": xs,
        "biased_energy": biased,
        "unbiased_energy_after_removing_bias": unbiased,
        "walk_terminal_x": xs[stuck_index],
        "crossed_to_product": crossed,
        "unbiased_barrier_on_approximate_path": unbiased_max,
        "model_barrier": unbiased_model_barrier(barrier_height=barrier),
        "pushed_path_is_approximate": True,
        "path_refined_by_neb": False,
        "video_dft_reproduced": False,
    }
