"""Independent Ritter dry-bed shallow-water reference (stdlib only).

Transferred from FluidFullSpeedSimulation at
ab88f77c39da712283f5b65ea93a8f6760b3cf4e; retained under the MIT license in
LICENSE.ffss-MIT. Copyright (c) 2026 myon. SPDX-License-Identifier: MIT

This is the analytic, one-dimensional, horizontal, frictionless, dry-bed
dam-break idealization with an initially resting semi-infinite reservoir.
Coordinates/depths are metres, time seconds and g metres per second squared.
The functions do not run, fit or validate a particular simulation engine.
See https://wolf.hece.uliege.be/tutorials/wolfgpu_ritter.html.
"""

import math


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value


def _celerity(h0, g):
    # Separate roots avoid an unnecessary overflow/underflow in g*h0.
    speed = math.sqrt(g) * math.sqrt(h0)
    if not math.isfinite(speed) or speed <= 0:
        raise ValueError("wave celerity must be finite and positive")
    return speed


def ritter_depth(x, t, h0, g=9.80665):
    """Return water depth at x,t for Ritter's idealized dry-bed release.

    h0 and g must be positive; t must be nonnegative. At t=0 the chosen
    discontinuity convention is h0 for x<0 and zero for x>=0. At t>0 the
    rarefaction spans [-sqrt(g*h0)*t, 2*sqrt(g*h0)*t]. A zero or nonfinite
    floating-point wave scale is rejected rather than silently clipped.
    """
    x = _finite(x, "x")
    t = _finite(t, "t", nonnegative=True)
    h0 = _finite(h0, "h0", positive=True)
    g = _finite(g, "g", positive=True)
    if t == 0:
        return h0 if x < 0 else 0.0
    scale = _celerity(h0, g) * t
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("wave scale must be finite and positive")
    position = x / scale
    # An overflow of x/scale unambiguously lies outside the finite fan.
    if position <= -1:
        return h0
    if position >= 2:
        return 0.0
    relative_depth = ((2.0 - position) / 3.0) ** 2
    return h0 * relative_depth


def ritter_isoline_speed(fraction, h0, g=9.80665):
    """Return the signed speed of the h/h0=fraction contour.

    fraction must lie in [0,1]. Endpoints select the dry front (0) and
    the upstream edge of the rarefaction (1), not every point on their
    constant-depth plateaus. An interior contour is at x=speed*t.
    """
    fraction = _finite(fraction, "fraction", nonnegative=True)
    if fraction > 1:
        raise ValueError("fraction must be in [0,1]")
    h0 = _finite(h0, "h0", positive=True)
    g = _finite(g, "g", positive=True)
    speed = (2.0 - 3.0 * math.sqrt(fraction)) * _celerity(h0, g)
    if not math.isfinite(speed):
        raise ValueError("isoline speed must be finite")
    return speed
