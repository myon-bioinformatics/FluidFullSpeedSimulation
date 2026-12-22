"""Flux-quantum closed form for the pinned-vortex superconductor figure.

Source: https://x.com/mathemetica/status/2134988742586966193

Each vortex carries one flux quantum

    Phi_0 = h / (2 e)

about 2.07e-15 Wb. N pinned vortices carry N Phi_0. The figure shows
N = 11 on the opening pose and N = 10 after a hop, each time with
Phi = N Phi_0. The one-vortex panel prints a changing Phi(R); one frame
shows 0.97 Phi_0. That fraction is a display sample, not a second
quantum. Planck's constant and the elementary charge are reused from
``exam_science_common``.

This module does not solve a Ginzburg-Landau field. Aoi owns the identity
checks. No levitation animation.
"""

from __future__ import annotations

from ssislib.exam_science_common import E_CHARGE, H_PLANCK
from ssislib.vacuum_validation import _finite

__all__ = (
    "PRINTED_FLUX_QUANTUM_WB",
    "flux_quantum_facts",
    "flux_quantum_wb",
    "pinned_flux_wb",
)

PRINTED_FLUX_QUANTUM_WB = 2.07e-15
PRINTED_VORTEX_COUNT = 11
PRINTED_SINGLE_VORTEX_FRACTION = 0.97


def flux_quantum_wb() -> float:
    """Return Phi_0 = h / (2 e) in webers."""
    return H_PLANCK / (2.0 * E_CHARGE)


def pinned_flux_wb(vortex_count) -> float:
    """Return N Phi_0 for a positive integer vortex count."""
    if type(vortex_count) is not int or vortex_count <= 0:
        raise ValueError("vortex_count must be a positive integer")
    return vortex_count * flux_quantum_wb()


def flux_quantum_facts() -> dict[str, str | float | int | bool | tuple[int, int]]:
    """Return the printed flux labels."""
    quantum = flux_quantum_wb()
    return {
        "kind": "flux-quantum",
        "formula": "Phi_0 = h / (2 e)",
        "flux_quantum_wb": quantum,
        "printed_flux_quantum_wb": PRINTED_FLUX_QUANTUM_WB,
        "printed_vortex_count": PRINTED_VORTEX_COUNT,
        "printed_total_flux": "11 Phi = 11 Phi_0",
        "printed_single_vortex_fraction": PRINTED_SINGLE_VORTEX_FRACTION,
        "single_vortex_fraction_varies": True,
        "single_vortex_fraction_is_exact_quantum": False,
        "printed_vortex_counts": (10, 11),
        "ginzburg_landau_solver": False,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }


def flux_matches_printed_rounding(flux_wb=None) -> bool:
    """Return whether Phi_0 rounds to the printed 2.07e-15 Wb."""
    value = flux_quantum_wb() if flux_wb is None else _finite(flux_wb, "flux_wb", positive=True)
    return round(value, 17) == PRINTED_FLUX_QUANTUM_WB
