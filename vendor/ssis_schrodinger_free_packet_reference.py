"""Free Schrödinger Gaussian-packet closed forms with ħ = m = 1 (stdlib only).

Source: https://x.com/anish2good/status/2134203152065081700
(The handle https://x.com/matheorems is not this explainer.)

Printed
-------
- ``iħ ∂Ψ/∂t = -(ħ²/2m) ∂²Ψ/∂x²``
- free particle, spreading wave packet
- Height = Re(Ψ), Depth = Im(Ψ), Length = x
- ``ρ(x,t) = |Ψ(x,t)|²``
- ``∫ ρ dx = 1`` from ``-∞`` to ``∞``
- ``ħ = m = 1``
- ``σ(t) = σ0 √(1 + (t / (2 σ0²))²)``
- x axis from -10.5 to 10.5
- verified sigma labels: 0.80 at the start and 1.38 near the end
- caption: "Phase rotates. Probability spreads. Total probability stays one."
- 3:2 polyrhythm is presentation, not a physics input

The printed width is the ħ = m = 1 free-packet position standard
deviation. Intermediate sigma ticks other than 0.80 and 1.38 are not
claimed as independently read. Those two numbers are labels, not fitted
simulation output.

``ssislib.klein_gordon_reference`` is a different dispersion relation and
is not overloaded. The exam-science SI width
``gaussian_wavepacket_spread`` uses Planck units; this module is the
ħ = m = 1 packet. Probability integrals reuse
``ssislib.calculus.integrate_simpson``.
"""

from __future__ import annotations

import cmath
import math

from ssislib.calculus import integrate_simpson
from ssislib.vacuum_validation import _finite

HBAR = 1.0
MASS = 1.0
VIDEO_SIGMA_START_LABEL = 0.80
VIDEO_SIGMA_END_LABEL = 1.38
VIDEO_X_AXIS_MIN = -10.5
VIDEO_X_AXIS_MAX = 10.5
VIDEO_CAPTION = "Phase rotates. Probability spreads. Total probability stays one."
DEFAULT_SIGMA0 = VIDEO_SIGMA_START_LABEL
DEFAULT_NORM_HALF_WIDTH = 40.0
DEFAULT_SIMPSON_STEPS = 4000


def printed_sigma_formula(time_s: float, sigma0: float = DEFAULT_SIGMA0) -> float:
    """Return the printed width ``σ(t) = σ0 √(1 + (t / (2 σ0²))²)``."""
    t = _finite(time_s, "time_s")
    sig0 = _finite(sigma0, "sigma0", positive=True)
    return sig0 * math.sqrt(1.0 + (t / (2.0 * sig0 * sig0)) ** 2)


def free_packet_spreading_time(sigma0: float = DEFAULT_SIGMA0) -> float:
    """Return the ħ = m = 1 spreading time ``2 σ0²``."""
    sig0 = _finite(sigma0, "sigma0", positive=True)
    return (2.0 * MASS * sig0 * sig0) / HBAR


def free_gaussian_packet_width(
    time_s: float,
    *,
    sigma0: float = DEFAULT_SIGMA0,
) -> dict[str, float | bool]:
    """Return the free-packet width and confirm it matches the printed formula."""
    t = _finite(time_s, "time_s")
    sig0 = _finite(sigma0, "sigma0", positive=True)
    tau = free_packet_spreading_time(sig0)
    sigma = sig0 * math.sqrt(1.0 + (t / tau) ** 2)
    printed = printed_sigma_formula(t, sig0)
    return {
        "time_s": t,
        "sigma0": sig0,
        "hbar": HBAR,
        "mass": MASS,
        "spreading_time": tau,
        "sigma": sigma,
        "printed_sigma": printed,
        "printed_formula_matches_hbar_m_1": sigma == printed,
    }


def free_gaussian_packet(
    x: float,
    time_s: float,
    *,
    sigma0: float = DEFAULT_SIGMA0,
    k0: float = 0.0,
    x0: float = 0.0,
) -> dict[str, float]:
    """Return Re(Ψ), Im(Ψ), ρ, and the printed height/depth/length map.

    ``k0`` is an optional mean wave number. The video shows the envelope
    moving, but it does not print ``k0``. Default ``k0 = 0`` is the rest
    packet used by the printed width formula.
    """
    position = _finite(x, "x")
    t = _finite(time_s, "time_s")
    sig0 = _finite(sigma0, "sigma0", positive=True)
    mean_k = _finite(k0, "k0")
    center0 = _finite(x0, "x0")
    psi = _packet_value(position, t, sig0, mean_k, center0)
    rho = (psi.real * psi.real) + (psi.imag * psi.imag)
    width = free_gaussian_packet_width(t, sigma0=sig0)
    return {
        "x": position,
        "time_s": t,
        "sigma0": sig0,
        "k0": mean_k,
        "x0": center0,
        "re": psi.real,
        "im": psi.imag,
        "rho": rho,
        "height": psi.real,
        "depth": psi.imag,
        "length": position,
        "sigma": float(width["sigma"]),
        "center": center0 + mean_k * t,
    }


def free_gaussian_packet_norm(
    time_s: float,
    *,
    sigma0: float = DEFAULT_SIGMA0,
    k0: float = 0.0,
    x0: float = 0.0,
    half_width: float = DEFAULT_NORM_HALF_WIDTH,
    steps: int = DEFAULT_SIMPSON_STEPS,
) -> dict[str, float]:
    """Return ``∫ ρ dx`` on a finite window via ``integrate_simpson``."""
    t = _finite(time_s, "time_s")
    sig0 = _finite(sigma0, "sigma0", positive=True)
    mean_k = _finite(k0, "k0")
    center0 = _finite(x0, "x0")
    half = _finite(half_width, "half_width", positive=True)
    if type(steps) is not int or steps < 2 or steps % 2 != 0:
        raise ValueError("steps must be a positive even integer")
    center = center0 + mean_k * t
    integral = integrate_simpson(
        lambda position: free_gaussian_packet(
            position, t, sigma0=sig0, k0=mean_k, x0=center0
        )["rho"],
        center - half,
        center + half,
        steps=steps,
    )
    return {
        "time_s": t,
        "sigma0": sig0,
        "half_width": half,
        "integral": integral,
        "printed_total_probability": 1.0,
    }


def schrodinger_packet_display_facts() -> dict[str, float | str | bool]:
    """Return printed Schrödinger-packet labels, not fitted simulation output."""
    width0 = free_gaussian_packet_width(0.0, sigma0=VIDEO_SIGMA_START_LABEL)
    return {
        "source": "https://x.com/anish2good/status/2134203152065081700",
        "wrong_source_matheorems": False,
        "equation": "iħ ∂Ψ/∂t = -(ħ²/2m) ∂²Ψ/∂x²",
        "hbar": HBAR,
        "mass": MASS,
        "printed_sigma_formula": "σ(t) = σ0 √(1 + (t / (2 σ0²))²)",
        "printed_formula_matches_hbar_m_1": bool(
            width0["printed_formula_matches_hbar_m_1"]
        ),
        "x_axis_min": VIDEO_X_AXIS_MIN,
        "x_axis_max": VIDEO_X_AXIS_MAX,
        "sigma_start_label": VIDEO_SIGMA_START_LABEL,
        "sigma_end_label": VIDEO_SIGMA_END_LABEL,
        "sigma_labels_are_fitted_simulation": False,
        "every_intermediate_sigma_tick_independently_read": False,
        "caption": VIDEO_CAPTION,
        "polyrhythm_is_physics_input": False,
        "audio_engine_added": False,
        "klein_gordon_overloaded": False,
    }


def _packet_value(
    x: float,
    t: float,
    sigma0: float,
    k0: float,
    x0: float,
) -> complex:
    tau = t / free_packet_spreading_time(sigma0)
    gamma = 1.0 + 1j * tau
    xi = x - x0 - k0 * t
    pref = (2.0 * math.pi * sigma0 * sigma0) ** (-0.25) / cmath.sqrt(gamma)
    envelope = cmath.exp(-(xi * xi) / (4.0 * sigma0 * sigma0 * gamma))
    boost = cmath.exp(1j * k0 * (x - x0) - 0.5j * k0 * k0 * t)
    return pref * envelope * boost
