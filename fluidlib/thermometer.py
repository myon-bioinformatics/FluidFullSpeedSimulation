"""Static Celsius thermometer; no simulation steps or generic UI state."""
from __future__ import annotations

import math
from html import escape

from fluidlib.fluids import get_fluid, temperature_range


def _temperature(value, name):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite Celsius temperature")
    try:
        valid = math.isfinite(value) and value >= -273.15
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError(f"{name} must be finite and at or above absolute zero")
    return value


def thermometer_spec(temp_c, *, minimum_c=None, maximum_c=None, fluid=None):
    """Return an exact reading and normalized column height, without rounding the reading.

    Without a fluid, the default display range is 0..100 °C. With a fluid,
    the default is its existing property-table range and the reading must
    also be supported by that table. Explicit display bounds must be paired.
    Out-of-range readings fail rather than silently saturate the display.
    """
    temp_c = _temperature(temp_c, "temp_c")
    if (minimum_c is None) != (maximum_c is None):
        raise ValueError("give both display bounds or neither")
    medium = None
    if fluid is not None:
        if not isinstance(fluid, str):
            raise ValueError("fluid must be a known fluid key")
        try:
            medium = get_fluid(fluid, temp_c=temp_c)
        except KeyError as exc:
            raise ValueError(str(exc)) from exc
    if minimum_c is None:
        minimum_c, maximum_c = temperature_range(medium.key) if medium else (0, 100)
    minimum_c = _temperature(minimum_c, "minimum_c")
    maximum_c = _temperature(maximum_c, "maximum_c")
    if not minimum_c < maximum_c:
        raise ValueError("minimum_c must be less than maximum_c")
    if not minimum_c <= temp_c <= maximum_c:
        raise ValueError("temperature is outside the display range")
    return {
        "schema": "ffss-thermometer/1", "unit": "°C", "temp_c": temp_c,
        "minimum_c": minimum_c, "maximum_c": maximum_c,
        "fraction": (temp_c - minimum_c) / (maximum_c - minimum_c),
        "fluid": medium.key if medium else None,
        "placeholder": medium.placeholder if medium else False,
    }


def thermometer_svg(temp_c, *, minimum_c=None, maximum_c=None, fluid=None):
    """Static bulb/column glyph. Generic tick layouts and UI remain with PSWB."""
    spec = thermometer_spec(temp_c, minimum_c=minimum_c, maximum_c=maximum_c, fluid=fluid)
    reading = escape(f"{spec['temp_c']} °C")
    lo = escape(f"{spec['minimum_c']} °C")
    hi = escape(f"{spec['maximum_c']} °C")
    # The capillary spans y=24..184. The bulb is not part of the reading scale.
    height = 160 * spec["fraction"]
    top = 184 - height
    description = escape(f"Temperature {spec['temp_c']} °C; range "
                         f"{spec['minimum_c']} to {spec['maximum_c']} °C", quote=True)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" role="img" '
        f'aria-label="{description}">'
        f'<title>{description}</title>'
        '<rect x="38" y="16" width="24" height="184" rx="12" '
        'fill="#e2e8f0" stroke="#475569" stroke-width="2"/>'
        f'<rect x="45" y="{top:.3f}" width="10" height="{height:.3f}" '
        'fill="#dc2626"/>'
        '<circle cx="50" cy="200" r="20" fill="#dc2626" stroke="#475569" stroke-width="2"/>'
        '<rect x="45" y="184" width="10" height="16" fill="#dc2626"/>'
        '<g fill="currentColor" font-family="sans-serif" font-size="13">'
        '<path d="M66 24h8 M66 184h8" stroke="currentColor" fill="none"/>'
        f'<text x="80" y="28">{hi}</text><text x="80" y="188">{lo}</text>'
        f'<text x="80" y="120" font-size="20" font-weight="bold">{reading}</text>'
        '</g></svg>'
    )
