"""Discrete Gor'kov trap acceptance along a standing-wave axis (stdlib).

Samples the SSIS closed-form potential/force on a z-grid and accepts that the
pressure-node trap is a potential minimum with restoring force. No phased-array
time-domain solver and no animation engine.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import validate_finite, validate_positive_int
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports


def _ssis():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_gorkov_acoustic_trap",
        Path(__file__).resolve().parents[1] / "vendor/ssis_gorkov_acoustic_trap_reference.py",
    )


def simulate_gorkov_trap_axis(
    *,
    samples: int = 65,
    freq_hz: float = 40_000.0,
    sound_speed_mps: float = 343.0,
    radius_m: float = 5.0e-4,
    pressure_amp_pa: float = 1000.0,
) -> dict[str, Any]:
    """Scan one wavelength and accept trap-center restoring behavior."""
    n = validate_positive_int(samples, "samples")
    if n < 9:
        raise ValueError("samples must be >= 9")
    f = validate_finite(freq_hz, "freq_hz", positive=True)
    c = validate_finite(sound_speed_mps, "sound_speed_mps", positive=True)
    r = validate_finite(radius_m, "radius_m", positive=True)
    p0 = validate_finite(pressure_amp_pa, "pressure_amp_pa", positive=True)
    ref = _ssis()
    lam = ref.wavelength_m(freq_hz=f, sound_speed_mps=c)
    zs = [lam * (i / (n - 1)) for i in range(n)]
    rows = [
        ref.gorkov_potential(
            z,
            freq_hz=f,
            sound_speed_mps=c,
            radius_m=r,
            pressure_amp_pa=p0,
        )
        for z in zs
    ]
    potentials = [row["potential_j"] for row in rows]
    forces = [row["force_z_n"] for row in rows]
    trap = ref.trap_axis_sample(
        freq_hz=f,
        sound_speed_mps=c,
        radius_m=r,
        pressure_amp_pa=p0,
    )
    # Nearest grid index to closed-form trap.
    trap_z = trap["trap_z_m"]
    idx = min(range(n), key=lambda i: abs(zs[i] - trap_z))
    # Discrete second difference of U at idx (minimum ⇒ positive curvature).
    if 0 < idx < n - 1:
        curvature = potentials[idx - 1] - 2.0 * potentials[idx] + potentials[idx + 1]
    else:
        curvature = 0.0
    force_at_trap = abs(forces[idx])
    return {
        "wavelength_m": lam,
        "z_m": zs,
        "potential_j": potentials,
        "force_z_n": forces,
        "trap_index": idx,
        "trap_z_m": trap_z,
        "trap_potential_j": trap["trap_potential_j"],
        "trap_force_abs_n": force_at_trap,
        "closed_form_trap_force_abs_n": abs(trap["trap_force_z_n"]),
        "restoring_product": trap["restoring_product"],
        "curvature_at_trap": curvature,
        "trap_deeper_than_antinode": bool(trap["trap_deeper_than_antinode"]),
        "freq_hz": f,
        "radius_m": r,
    }
