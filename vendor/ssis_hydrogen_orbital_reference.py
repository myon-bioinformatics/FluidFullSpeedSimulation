"""Hydrogen orbital closed forms for the twenty real states in the moving-plane figure.

Source: https://x.com/mathemetica/status/2135122638431211599

The figure prints the complex form

    psi_nlm = sqrt((2/(n a0))^3 (n-l-1)! / (2n (n+l)!))
              exp(-rho/2) rho^l L_{n-l-1}^{2l+1}(rho) Y_l^m(theta, phi)

with rho = 2 r / (n a0). The twenty tiles are the real orbitals with
m >= 0: n from 1 to 4, and for each n the pairs (l, m) with 0 <= m <= l.
That count is sum_{n=1}^4 n(n+1)/2 = 20. Negative m is the sine partner
of the same |m| and is accepted by the evaluator, but it is not a
separate tile.

Radial probability is r^2 |R_nl|^2. Radial nodes of R_nl are n-l-1.
On the equatorial plane theta = pi/2, the associated Legendre factor
P_l^m(0) vanishes when l-m is odd, so those real orbitals are blank
there. Aoi owns the identity checks. This module does not ray-march a
volume renderer and does not animate the cutting plane.

Bohr level energies stay in ``bohr_hydrogen_reference``. Lengths here
are in units of the Bohr radius a0 unless a caller scales them.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

__all__ = (
    "FIGURE_STATES",
    "equatorial_blank",
    "hydrogen_orbital_facts",
    "hydrogen_wavefunction",
    "radial_node_count",
    "radial_probability",
    "radial_wavefunction",
    "real_spherical_harmonic",
)

FIGURE_STATES = (
    (1, 0, 0),
    (2, 0, 0), (2, 1, 0), (2, 1, 1),
    (3, 0, 0), (3, 1, 0), (3, 1, 1), (3, 2, 0), (3, 2, 1), (3, 2, 2),
    (4, 0, 0), (4, 1, 0), (4, 1, 1), (4, 2, 0), (4, 2, 1),
    (4, 2, 2), (4, 3, 0), (4, 3, 1), (4, 3, 2), (4, 3, 3),
)


def _quantum(n, l, m) -> tuple[int, int, int]:
    if type(n) is not int or type(l) is not int or type(m) is not int:
        raise ValueError("n, l, and m must be integers")
    if n < 1 or l < 0 or l >= n or abs(m) > l:
        raise ValueError("quantum numbers must satisfy n >= 1, 0 <= l < n, |m| <= l")
    return n, l, m


def _assoc_legendre(l: int, m: int, x: float) -> float:
    """Return P_l^m(x) for m >= 0, including the Condon-Shortley phase."""
    pmm = 1.0
    if m > 0:
        root = math.sqrt(max(0.0, (1.0 - x) * (1.0 + x)))
        odd = 1.0
        for _ in range(m):
            pmm *= -odd * root
            odd += 2.0
    if l == m:
        return pmm
    pmmp1 = x * (2 * m + 1) * pmm
    if l == m + 1:
        return pmmp1
    pll = 0.0
    previous = pmm
    current = pmmp1
    for ll in range(m + 2, l + 1):
        pll = ((2 * ll - 1) * x * current - (ll + m - 1) * previous) / (ll - m)
        previous, current = current, pll
    return pll


def _associated_laguerre(k: int, alpha: int, x: float) -> float:
    total = 0.0
    for j in range(k + 1):
        total += ((-1) ** j) * math.comb(k + alpha, k - j) * (x ** j) / math.factorial(j)
    return total


def radial_wavefunction(n: int, l: int, radius, *, a0=1.0) -> float:
    """Return the hydrogen radial function R_nl(r) in units where a0 = 1 by default."""
    n, l, _ = _quantum(n, l, 0)
    r = _finite(radius, "radius", nonnegative=True)
    bohr = _finite(a0, "a0", positive=True)
    rho = 2.0 * r / (n * bohr)
    prefactor = math.sqrt(
        (2.0 / (n * bohr)) ** 3
        * math.factorial(n - l - 1)
        / (2.0 * n * math.factorial(n + l))
    )
    return prefactor * math.exp(-0.5 * rho) * (rho ** l) * _associated_laguerre(n - l - 1, 2 * l + 1, rho)


def radial_probability(n: int, l: int, radius, *, a0=1.0) -> float:
    """Return r^2 |R_nl(r)|^2, the radial probability density."""
    r = _finite(radius, "radius", nonnegative=True)
    radial = radial_wavefunction(n, l, r, a0=a0)
    return r * r * radial * radial


def real_spherical_harmonic(l: int, m: int, theta, phi) -> float:
    """Return the real spherical harmonic. m > 0 is cosine, m < 0 is sine, m = 0 is zonal."""
    if type(l) is not int or type(m) is not int or l < 0 or abs(m) > l:
        raise ValueError("spherical-harmonic indices must satisfy l >= 0 and |m| <= l")
    polar = _finite(theta, "theta")
    azimuth = _finite(phi, "phi")
    order = abs(m)
    legendre = _assoc_legendre(l, order, math.cos(polar))
    if m == 0:
        return math.sqrt((2 * l + 1) / (4.0 * math.pi)) * legendre
    norm = math.sqrt(2.0) * ((-1) ** order) * math.sqrt(
        (2 * l + 1) / (4.0 * math.pi) * math.factorial(l - order) / math.factorial(l + order)
    )
    angular = math.cos(order * azimuth) if m > 0 else math.sin(order * azimuth)
    return norm * legendre * angular


def hydrogen_wavefunction(n: int, l: int, m: int, radius, theta, phi, *, a0=1.0) -> float:
    """Return the real hydrogen orbital psi_nlm at spherical coordinates."""
    n, l, m = _quantum(n, l, m)
    return radial_wavefunction(n, l, radius, a0=a0) * real_spherical_harmonic(l, m, theta, phi)


def radial_node_count(n: int, l: int) -> int:
    """Return the number of radial nodes, n - l - 1."""
    n, l, _ = _quantum(n, l, 0)
    return n - l - 1


def equatorial_blank(n: int, l: int, m: int) -> bool:
    """Return whether the equatorial slice of this real orbital is identically zero."""
    _, l, m = _quantum(n, l, m)
    return (l - m) % 2 == 1


def hydrogen_orbital_facts() -> dict[str, str | int | bool]:
    """Return labels for the twenty-tile hydrogen figure."""
    return {
        "kind": "hydrogen-orbital",
        "figure_state_count": len(FIGURE_STATES),
        "radial_coordinate": "rho = 2 r / (n a0)",
        "wavefunction": "psi = R_nl(r) Y_lm(theta, phi)",
        "colour": "|psi|^2, each tile scaled to its own maximum",
        "radial_nodes": "n - l - 1",
        "equatorial_blank": "l - m odd",
        "tiles_are_real_orbitals_with_m_nonnegative": True,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
