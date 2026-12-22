"""Closed-form Fourier-mode reference for 1D heat diffusion with Dirichlet zero boundaries.

A single sine mode stays ``heat_diffusion_1d_mode``. A finite sine series
uses the same decay rate alpha (n pi / L)^2 on each mode. The square-wave
harmonic sum is a separate identity and is not evaluated here.
"""

import math

from ssislib.math_primitives import first_order_relaxation
from ssislib.vacuum_validation import _finite


def heat_diffusion_1d_mode(
    time_s: float,
    *,
    length_m: float = 1.0,
    diffusivity_m2_s: float = 1.0e-4,
    t_amp_k: float = 100.0,
    mode_n: int = 1,
) -> dict[str, float]:
    """Return exact peak temperature and decay time constant for mode n."""
    t = _finite(time_s, "time_s", nonnegative=True)
    length = _finite(length_m, "length_m", positive=True)
    alpha = _finite(diffusivity_m2_s, "diffusivity_m2_s", positive=True)
    amp = _finite(t_amp_k, "t_amp_k")
    if isinstance(mode_n, bool) or not isinstance(mode_n, int) or mode_n <= 0:
        raise ValueError("mode_n must be a positive integer")

    k_n = (mode_n * math.pi) / length
    decay_rate = alpha * k_n * k_n
    tau = 1.0 / decay_rate
    peak_t = first_order_relaxation(amp, 0.0, decay_rate, t)

    return {
        "time_s": t,
        "tau_s": tau,
        "peak_temperature_k": peak_t,
    }


def heat_diffusion_1d_series(
    time_s: float,
    position_m: float,
    modes,
    *,
    length_m: float = 1.0,
    diffusivity_m2_s: float = 1.0e-4,
) -> float:
    """Return the Dirichlet sine series sum A_n sin(n pi x / L) exp(-alpha (n pi / L)^2 t)."""
    t = _finite(time_s, "time_s", nonnegative=True)
    x = _finite(position_m, "position_m")
    length = _finite(length_m, "length_m", positive=True)
    alpha = _finite(diffusivity_m2_s, "diffusivity_m2_s", positive=True)
    if x < 0.0 or x > length:
        raise ValueError("position_m must lie in [0, length_m]")
    if not isinstance(modes, (list, tuple)) or not modes:
        raise ValueError("modes must be a nonempty sequence of (mode_n, amplitude)")
    total = 0.0
    seen = set()
    for item in modes:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("each mode must be a pair (mode_n, amplitude)")
        mode_n, amplitude = item
        if isinstance(mode_n, bool) or not isinstance(mode_n, int) or mode_n <= 0:
            raise ValueError("mode_n must be a positive integer")
        if mode_n in seen:
            raise ValueError("mode numbers must be unique")
        seen.add(mode_n)
        amp = _finite(amplitude, "amplitude")
        wave = mode_n * math.pi / length
        total += amp * math.sin(wave * x) * math.exp(-alpha * wave * wave * t)
    return total
