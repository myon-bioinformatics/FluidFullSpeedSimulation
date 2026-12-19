"""Arbitrary-dimension impulse-momentum reflection and continuous collision primitives (stdlib only)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from ssislib.math_primitives import _tolerance, balance_residual, MACHINE_EPS, normalized_pair
from ssislib.vacuum_validation import _finite

__all__ = (
    "EPS_CONTACT_GAP",
    "EPS_NORMAL_APPROACH",
    "box_walls",
    "collide_rigid_boundary",
    "collide_spheres",
    "polygon_segments",
    "reflect_vector",
    "toi_moving_spheres",
    "toi_sphere_cavity",
    "toi_sphere_hyperplane",
    "toi_sphere_segment",
    "trace_bounces",
)

EPS_CONTACT_GAP: float = 64.0 * MACHINE_EPS
EPS_NORMAL_APPROACH: float = 16.0 * MACHINE_EPS


def _vector(seq: Any, name: str, *, dim: int | None = None) -> tuple[float, ...]:
    if isinstance(seq, (str, bytes, bytearray)) or not isinstance(seq, Sequence):
        raise ValueError(f"{name} must be a non-empty coordinate sequence")
    if not seq:
        raise ValueError(f"{name} must be non-empty")
    if dim is not None and len(seq) != dim:
        raise ValueError(f"{name} must have dimension {dim}")
    return tuple(_finite(v, f"{name}[{i}]") for i, v in enumerate(seq))


def _unit_vector(seq: Any, name: str, *, dim: int | None = None) -> tuple[float, ...]:
    vec = _vector(seq, name, dim=dim)
    norm = math.hypot(*vec)
    if not math.isfinite(norm) or norm == 0.0:
        raise ValueError(f"{name} must be a non-zero finite vector")
    return tuple(x / norm for x in vec)


def _restitution(value: Any, name: str = "restitution") -> float:
    e = _finite(value, name, nonnegative=True)
    if e > 1.0:
        raise ValueError(f"{name} must be in [0, 1]")
    return e


def reflect_vector(
    vector: Sequence[float],
    normal: Sequence[float],
    *,
    restitution: float = 1.0,
) -> tuple[float, ...]:
    """Reflect ``vector`` across a hyperplane with unit normal ``normal`` and restitution ``e`` in ``[0, 1]``.

    Decomposes velocity into tangential and normal parts so purely axial and
    inelastic ``e = 0`` projections incur no spurious normal-direction drift.
    """
    v = _vector(vector, "vector")
    n = _unit_vector(normal, "normal", dim=len(v))
    e = _restitution(restitution)
    v_n = math.sumprod(v, n)
    v_tan = tuple(vi - v_n * ni for vi, ni in zip(v, n, strict=True))
    return tuple(vt - e * v_n * ni for vt, ni in zip(v_tan, n, strict=True))


def collide_rigid_boundary(
    velocity: Sequence[float],
    normal: Sequence[float],
    *,
    restitution: float = 1.0,
    mass: float = 1.0,
    boundary_velocity: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Resolve unilateral rigid-boundary impact with signed external work in the laboratory frame."""
    v = _vector(velocity, "velocity")
    dim = len(v)
    n = _unit_vector(normal, "normal", dim=dim)
    e = _restitution(restitution)
    m = _finite(mass, "mass", positive=True)
    vb = (0.0,) * dim if boundary_velocity is None else _vector(boundary_velocity, "boundary_velocity", dim=dim)

    u = tuple(vi - vbi for vi, vbi in zip(v, vb, strict=True))
    v_n = math.sumprod(u, n)
    ke_before = 0.5 * m * math.sumprod(v, v)

    if v_n >= 0.0:
        return {
            "collided": False,
            "normal": n,
            "normal_speed_before": 0.0,
            "boundary_velocity": vb,
            "velocity_after": v,
            "impulse": (0.0,) * dim,
            "impulse_magnitude": 0.0,
            "kinetic_energy_before": ke_before,
            "kinetic_energy_after": ke_before,
            "dissipated_energy": 0.0,
            "external_work": 0.0,
            "energy_balance_residual": 0.0,
        }

    u_tan = tuple(ui - v_n * ni for ui, ni in zip(u, n, strict=True))
    v_after = tuple(vbi + uti - e * v_n * ni for vbi, uti, ni in zip(vb, u_tan, n, strict=True))
    j_n = -(1.0 + e) * m * v_n
    impulse = tuple(j_n * ni for ni in n)
    ke_after = 0.5 * m * math.sumprod(v_after, v_after)
    dissipated = 0.5 * m * (1.0 - e) * (1.0 + e) * (v_n * v_n)
    work = math.sumprod(impulse, vb)

    return {
        "collided": True,
        "normal": n,
        "normal_speed_before": -v_n,
        "boundary_velocity": vb,
        "velocity_after": v_after,
        "impulse": impulse,
        "impulse_magnitude": j_n,
        "kinetic_energy_before": ke_before,
        "kinetic_energy_after": ke_after,
        "dissipated_energy": dissipated,
        "external_work": work,
        "energy_balance_residual": balance_residual(ke_before, ke_after, work, -dissipated),
    }


def collide_spheres(
    pos1: Sequence[float],
    vel1: Sequence[float],
    mass1: float,
    pos2: Sequence[float],
    vel2: Sequence[float],
    mass2: float,
    *,
    restitution: float = 1.0,
    normal: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Resolve oblique or head-on N-D two-sphere collision conserving linear momentum."""
    p1 = _vector(pos1, "pos1")
    dim = len(p1)
    v1 = _vector(vel1, "vel1", dim=dim)
    p2 = _vector(pos2, "pos2", dim=dim)
    v2 = _vector(vel2, "vel2", dim=dim)
    m1 = _finite(mass1, "mass1", positive=True)
    m2 = _finite(mass2, "mass2", positive=True)
    e = _restitution(restitution)

    if normal is not None:
        n = _unit_vector(normal, "normal", dim=dim)
    else:
        n = _unit_vector(tuple(b - a for a, b in zip(p1, p2, strict=True)), "pos2 - pos1")

    v_rel = tuple(a - b for a, b in zip(v1, v2, strict=True))
    v_rel_n = math.sumprod(v_rel, n)
    ke_before = 0.5 * m1 * math.sumprod(v1, v1) + 0.5 * m2 * math.sumprod(v2, v2)

    if v_rel_n <= 0.0:
        return {
            "collided": False,
            "normal": n,
            "approach_speed": 0.0,
            "vel1_after": v1,
            "vel2_after": v2,
            "impulse_on_1": (0.0,) * dim,
            "impulse_on_2": (0.0,) * dim,
            "impulse_magnitude": 0.0,
            "kinetic_energy_before": ke_before,
            "kinetic_energy_after": ke_before,
            "dissipated_energy": 0.0,
        }

    # Each velocity change uses the other body's mass fraction.
    w2, w1, mu = normalized_pair(m1, m2)

    j = (1.0 + e) * mu * v_rel_n
    dv1 = (1.0 + e) * w1 * v_rel_n
    dv2 = (1.0 + e) * w2 * v_rel_n
    v1_after = tuple(vi - dv1 * ni for vi, ni in zip(v1, n, strict=True))
    v2_after = tuple(vi + dv2 * ni for vi, ni in zip(v2, n, strict=True))
    ke_after = 0.5 * m1 * math.sumprod(v1_after, v1_after) + 0.5 * m2 * math.sumprod(v2_after, v2_after)
    dissipated = 0.5 * mu * (1.0 - e) * (1.0 + e) * (v_rel_n * v_rel_n)

    return {
        "collided": True,
        "normal": n,
        "approach_speed": v_rel_n,
        "vel1_after": v1_after,
        "vel2_after": v2_after,
        "impulse_on_1": tuple(-j * ni for ni in n),
        "impulse_on_2": tuple(j * ni for ni in n),
        "impulse_magnitude": j,
        "kinetic_energy_before": ke_before,
        "kinetic_energy_after": ke_after,
        "dissipated_energy": dissipated,
    }


def toi_sphere_hyperplane(
    center: Sequence[float],
    velocity: Sequence[float],
    radius: float,
    plane_point: Sequence[float],
    plane_normal: Sequence[float],
    *,
    contact_tol: float = EPS_CONTACT_GAP,
) -> dict[str, Any] | None:
    """Exact time-of-impact between a moving sphere and a stationary half-space boundary."""
    c = _vector(center, "center")
    dim = len(c)
    v = _vector(velocity, "velocity", dim=dim)
    r = _finite(radius, "radius", nonnegative=True)
    p0 = _vector(plane_point, "plane_point", dim=dim)
    n = _unit_vector(plane_normal, "plane_normal", dim=dim)
    tol = _tolerance(contact_tol, "contact_tol")

    d = math.sumprod(tuple(ci - pi for ci, pi in zip(c, p0, strict=True)), n)
    scale = max(1.0, r, math.hypot(*c), math.hypot(*p0))
    if d < r - tol * scale:
        raise ValueError("sphere initially penetrates hyperplane")

    v_mag = math.hypot(*v)
    if v_mag == 0.0:
        return None

    v_n = math.sumprod(v, n)
    if d - r <= tol * scale:
        if -v_n <= EPS_NORMAL_APPROACH * v_mag:
            return None
    elif v_n >= 0.0:
        return None

    gap = max(0.0, d - r)
    t_hit = gap / (-v_n)
    c_hit = tuple(ci + t_hit * vi for ci, vi in zip(c, v, strict=True))
    err = r - math.sumprod(tuple(ci - pi for ci, pi in zip(c_hit, p0, strict=True)), n)
    if err > 0.0:
        c_hit = tuple(ci + err * ni for ci, ni in zip(c_hit, n, strict=True))
    contact = tuple(ci - r * ni for ci, ni in zip(c_hit, n, strict=True))
    return {"time": t_hit, "center": c_hit, "contact_point": contact, "normal": n}


def toi_moving_spheres(
    center1: Sequence[float],
    vel1: Sequence[float],
    radius1: float,
    center2: Sequence[float],
    vel2: Sequence[float],
    radius2: float,
    *,
    contact_tol: float = EPS_CONTACT_GAP,
) -> dict[str, Any] | None:
    """Exact continuous time-of-impact between two moving N-D spheres (Hearn-Baker + Citardauq)."""
    c1 = _vector(center1, "center1")
    dim = len(c1)
    v1 = _vector(vel1, "vel1", dim=dim)
    c2 = _vector(center2, "center2", dim=dim)
    v2 = _vector(vel2, "vel2", dim=dim)
    r1 = _finite(radius1, "radius1", nonnegative=True)
    r2 = _finite(radius2, "radius2", nonnegative=True)
    r_eff = r1 + r2
    if r_eff <= 0.0:
        raise ValueError("combined radius must be positive")
    tol = _tolerance(contact_tol, "contact_tol")

    d = tuple(a - b for a, b in zip(c1, c2, strict=True))
    v = tuple(a - b for a, b in zip(v1, v2, strict=True))
    dist = math.hypot(*d)
    v_mag = math.hypot(*v)
    scale = max(1.0, r_eff, dist, math.hypot(*c1), math.hypot(*c2))
    if dist < r_eff - tol * scale:
        raise ValueError("spheres initially overlap")

    if v_mag == 0.0:
        return None

    a = math.sumprod(v, v)
    h = math.sumprod(d, v)
    if dist - r_eff <= tol * scale:
        if -h <= EPS_NORMAL_APPROACH * max(dist, r_eff) * v_mag:
            return None
    elif h >= 0.0:
        return None

    proj = h / a
    d_perp_vec = tuple(di - proj * vi for di, vi in zip(d, v, strict=True))
    d_perp = math.hypot(*d_perp_vec)
    if d_perp > r_eff:
        return None

    s = math.sqrt(a * max(0.0, (r_eff - d_perp) * (r_eff + d_perp)))
    if s > -0.5 * h:
        c_val = max(0.0, (dist - r_eff) * (dist + r_eff))
        t_hit = c_val / (-h + s)
    else:
        t_hit = (-h - s) / a

    c1_hit = tuple(ci + t_hit * vi for ci, vi in zip(c1, v1, strict=True))
    c2_hit = tuple(ci + t_hit * vi for ci, vi in zip(c2, v2, strict=True))
    sep = tuple(a_i - b_i for a_i, b_i in zip(c1_hit, c2_hit, strict=True))
    n = _unit_vector(sep, "impact normal")
    if math.hypot(*sep) < r_eff:
        c1_hit = tuple(b_i + r_eff * ni for b_i, ni in zip(c2_hit, n, strict=True))
    contact = tuple(b_i + r2 * ni for b_i, ni in zip(c2_hit, n, strict=True))
    return {"time": t_hit, "center1": c1_hit, "center2": c2_hit, "contact_point": contact, "normal": n}


def toi_sphere_segment(
    center: Sequence[float],
    velocity: Sequence[float],
    radius: float,
    seg_a: Sequence[float],
    seg_b: Sequence[float],
    *,
    seg_radius: float = 0.0,
    contact_tol: float = EPS_CONTACT_GAP,
) -> dict[str, Any] | None:
    """Exact time-of-impact between a moving sphere (or 2D point ray) and a line segment/capsule."""
    c = _vector(center, "center")
    dim = len(c)
    if dim < 2:
        raise ValueError("segment collision requires at least 2 dimensions")
    v = _vector(velocity, "velocity", dim=dim)
    a_pt = _vector(seg_a, "seg_a", dim=dim)
    b_pt = _vector(seg_b, "seg_b", dim=dim)
    r = _finite(radius, "radius", nonnegative=True)
    sr = _finite(seg_radius, "seg_radius", nonnegative=True)
    tol = _tolerance(contact_tol, "contact_tol")

    r_eff = r + sr
    u = tuple(bi - ai for ai, bi in zip(a_pt, b_pt, strict=True))
    seg_len = math.hypot(*u)

    if r_eff == 0.0:
        if dim != 2 or seg_len == 0.0:
            raise ValueError("zero-radius ray-segment intersection requires a non-degenerate 2D segment")
        d0 = (c[0] - a_pt[0], c[1] - a_pt[1])
        n = (-u[1] / seg_len, u[0] / seg_len)
        signed_d = math.sumprod(d0, n)
        if signed_d < 0.0:
            n = (-n[0], -n[1])
            signed_d = -signed_d
        scale = max(1.0, seg_len, math.hypot(*c), math.hypot(*a_pt))
        proj0 = math.sumprod(d0, u) / (seg_len * seg_len)
        if signed_d <= tol * scale and -tol <= proj0 <= 1.0 + tol:
            return None
        v_mag = math.hypot(*v)
        if v_mag == 0.0:
            return None
        v_n = math.sumprod(v, n)
        if v_n >= 0.0:
            return None
        t_hit = signed_d / (-v_n)
        hit_pt = (c[0] + t_hit * v[0], c[1] + t_hit * v[1])
        s_param = math.sumprod((hit_pt[0] - a_pt[0], hit_pt[1] - a_pt[1]), u) / (seg_len * seg_len)
        if not -tol <= s_param <= 1.0 + tol:
            return None
        s_clamped = max(0.0, min(1.0, s_param))
        clamped_pt = (a_pt[0] + s_clamped * u[0], a_pt[1] + s_clamped * u[1])
        return {
            "time": t_hit,
            "center": clamped_pt,
            "contact_point": clamped_pt,
            "normal": n,
            "segment_parameter": s_clamped,
        }

    if seg_len == 0.0:
        cap = toi_moving_spheres(c, v, r, a_pt, (0.0,) * dim, sr, contact_tol=tol)
        if cap is None:
            return None
        return {
            "time": cap["time"],
            "center": cap["center1"],
            "contact_point": cap["contact_point"],
            "normal": cap["normal"],
            "segment_parameter": 0.0,
        }

    u_hat = tuple(ui / seg_len for ui in u)
    d0 = tuple(ci - ai for ci, ai in zip(c, a_pt, strict=True))
    d0_u = math.sumprod(d0, u_hat)
    ell0 = max(0.0, min(seg_len, d0_u))
    q0 = tuple(ai + ell0 * ui for ai, ui in zip(a_pt, u_hat, strict=True))
    dist0 = math.hypot(*(ci - qi for ci, qi in zip(c, q0, strict=True)))
    scale = max(1.0, r_eff, seg_len, math.hypot(*c), math.hypot(*a_pt))
    if dist0 < r_eff - tol * scale:
        raise ValueError("sphere initially overlaps segment")

    if math.hypot(*v) == 0.0:
        return None

    candidates: list[dict[str, Any]] = []
    v_u = math.sumprod(v, u_hat)
    d_perp = tuple(di - d0_u * ui for di, ui in zip(d0, u_hat, strict=True))
    v_perp = tuple(vi - v_u * ui for vi, ui in zip(v, u_hat, strict=True))
    d_perp_norm = math.hypot(*d_perp)

    if math.hypot(*v_perp) > 0.0 and (
        d_perp_norm >= r_eff or (0.0 <= d0_u <= seg_len and d_perp_norm >= r_eff - tol * scale)
    ):
        cyl_scale = max(1.0, r_eff, d_perp_norm)
        cyl_tol = tol * (scale / cyl_scale) if tol > 0.0 else 0.0
        cyl = toi_moving_spheres(d_perp, v_perp, r, (0.0,) * dim, (0.0,) * dim, sr, contact_tol=cyl_tol)
        if cyl is not None:
            ell = d0_u + cyl["time"] * v_u
            if 0.0 <= ell <= seg_len:
                n = cyl["normal"]
                base = tuple(ai + ell * ui for ai, ui in zip(a_pt, u_hat, strict=True))
                c_hit = tuple(bi + r_eff * ni for bi, ni in zip(base, n, strict=True))
                contact = tuple(bi + sr * ni for bi, ni in zip(base, n, strict=True))
                candidates.append(
                    {
                        "time": cyl["time"],
                        "center": c_hit,
                        "contact_point": contact,
                        "normal": n,
                        "segment_parameter": ell / seg_len,
                    }
                )

    for ep, s_param in ((a_pt, 0.0), (b_pt, 1.0)):
        ep_dist = math.hypot(*(ci - ei for ci, ei in zip(c, ep, strict=True)))
        cap_scale = max(1.0, r_eff, ep_dist, math.hypot(*c), math.hypot(*ep))
        cap_tol = tol * (scale / cap_scale) if tol > 0.0 else 0.0
        cap = toi_moving_spheres(c, v, r, ep, (0.0,) * dim, sr, contact_tol=cap_tol)
        if cap is not None:
            candidates.append(
                {
                    "time": cap["time"],
                    "center": cap["center1"],
                    "contact_point": cap["contact_point"],
                    "normal": cap["normal"],
                    "segment_parameter": s_param,
                }
            )

    if not candidates:
        return None
    return min(candidates, key=lambda item: item["time"])


def toi_sphere_cavity(
    center: Sequence[float],
    velocity: Sequence[float],
    radius: float,
    cavity_center: Sequence[float],
    cavity_radius: float,
    *,
    contact_tol: float = EPS_CONTACT_GAP,
) -> dict[str, Any] | None:
    """Exact time-of-impact for a sphere enclosed inside a rigid spherical/circular cavity."""
    c = _vector(center, "center")
    dim = len(c)
    v = _vector(velocity, "velocity", dim=dim)
    r = _finite(radius, "radius", nonnegative=True)
    cc = _vector(cavity_center, "cavity_center", dim=dim)
    rc = _finite(cavity_radius, "cavity_radius", positive=True)
    tol = _tolerance(contact_tol, "contact_tol")
    if rc <= r:
        raise ValueError("cavity_radius must exceed sphere radius")

    r_in = rc - r
    d = tuple(ci - cci for ci, cci in zip(c, cc, strict=True))
    dist = math.hypot(*d)
    scale = max(1.0, rc, math.hypot(*cc))
    if dist > r_in + tol * scale:
        raise ValueError("sphere starts outside spherical cavity")

    v_mag = math.hypot(*v)
    if v_mag == 0.0:
        return None

    a = math.sumprod(v, v)
    h = math.sumprod(d, v)
    if r_in - dist <= min(tol, EPS_CONTACT_GAP) * scale and abs(h) <= EPS_NORMAL_APPROACH * r_in * v_mag:
        return None

    proj = h / a
    d_perp = min(r_in, math.hypot(*(di - proj * vi for di, vi in zip(d, v, strict=True))))
    s = math.sqrt(a * max(0.0, (r_in - d_perp) * (r_in + d_perp)))
    if h <= 0.0:
        t_hit = (-h + s) / a
    else:
        c_in = max(0.0, (r_in - dist) * (r_in + dist))
        t_hit = c_in / (h + s)

    c_hit = tuple(ci + t_hit * vi for ci, vi in zip(c, v, strict=True))
    rad_vec = tuple(ci - cci for ci, cci in zip(c_hit, cc, strict=True))
    outward = _unit_vector(rad_vec, "cavity radial normal")
    n = tuple(-oi for oi in outward)
    c_hit = tuple(cci - r_in * ni for cci, ni in zip(cc, n, strict=True))
    contact = tuple(cci - rc * ni for cci, ni in zip(cc, n, strict=True))
    return {"time": t_hit, "center": c_hit, "contact_point": contact, "normal": n}


def box_walls(
    lower: Sequence[float],
    upper: Sequence[float],
    *,
    open_faces: Sequence[str] = (),
    restitution: float | None = None,
    id_prefix: str = "wall",
) -> list[dict[str, Any]]:
    """Build inward-facing hyperplane wall obstacles for an N-D axis-aligned box or open pit."""
    lo = _vector(lower, "lower")
    dim = len(lo)
    hi = _vector(upper, "upper", dim=dim)
    for i, (a, b) in enumerate(zip(lo, hi, strict=True)):
        if a >= b:
            raise ValueError(f"lower[{i}] must be strictly less than upper[{i}]")
    if not isinstance(id_prefix, str) or not id_prefix.strip():
        raise ValueError("id_prefix must be a non-empty string")
    if isinstance(open_faces, (str, bytes, bytearray)) or not isinstance(open_faces, Sequence):
        raise ValueError("open_faces must be a sequence of face tokens")
    e = _restitution(restitution) if restitution is not None else None

    axis_names = ("x", "y", "z")[:dim] if dim <= 3 else tuple(str(i) for i in range(dim))
    valid_faces = {f"-{ax}" for ax in axis_names} | {f"+{ax}" for ax in axis_names}
    opened: set[str] = set()
    for face in open_faces:
        if not isinstance(face, str) or face not in valid_faces:
            raise ValueError(f"unknown box face: {face!r}")
        opened.add(face)

    walls: list[dict[str, Any]] = []
    for i, ax in enumerate(axis_names):
        for sign, bound, normal_val in (("-", lo[i], 1.0), ("+", hi[i], -1.0)):
            tag = f"{sign}{ax}"
            if tag in opened:
                continue
            pt = [0.0] * dim
            nrm = [0.0] * dim
            pt[i] = bound
            nrm[i] = normal_val
            wall: dict[str, Any] = {
                "kind": "hyperplane",
                "id": f"{id_prefix}_{tag}",
                "point": tuple(pt),
                "normal": tuple(nrm),
            }
            if e is not None:
                wall["restitution"] = e
            walls.append(wall)
    return walls


def polygon_segments(
    vertices: Sequence[Sequence[float]],
    *,
    closed: bool = True,
    segment_radius: float = 0.0,
    restitution: float | None = None,
    id_prefix: str = "segment",
) -> list[dict[str, Any]]:
    """Build segment/capsule obstacles from an ordered sequence of 2D+ vertices."""
    if type(closed) is not bool:
        raise ValueError("closed must be boolean")
    sr = _finite(segment_radius, "segment_radius", nonnegative=True)
    if not isinstance(id_prefix, str) or not id_prefix.strip():
        raise ValueError("id_prefix must be a non-empty string")
    e = _restitution(restitution) if restitution is not None else None
    if isinstance(vertices, (str, bytes, bytearray)) or not isinstance(vertices, Sequence):
        raise ValueError("vertices must be a sequence of points")
    min_verts = 3 if closed else 2
    if len(vertices) < min_verts:
        raise ValueError(f"at least {min_verts} vertices required")

    first = _vector(vertices[0], "vertices[0]")
    dim = len(first)
    if dim < 2:
        raise ValueError("polygon_segments requires at least 2 dimensions")
    verts = [first, *(_vector(v, f"vertices[{i}]", dim=dim) for i, v in enumerate(vertices[1:], 1))]

    pairs = list(zip(verts, verts[1:]))
    if closed:
        pairs.append((verts[-1], verts[0]))

    segments: list[dict[str, Any]] = []
    for idx, (a, b) in enumerate(pairs):
        if math.hypot(*(bi - ai for ai, bi in zip(a, b, strict=True))) == 0.0:
            raise ValueError(f"segment {idx} has zero length")
        seg: dict[str, Any] = {
            "kind": "segment",
            "id": f"{id_prefix}_{idx}",
            "a": a,
            "b": b,
            "radius": sr,
        }
        if e is not None:
            seg["restitution"] = e
        segments.append(seg)
    return segments


def _parse_obstacles(
    obstacles: Any,
    *,
    dim: int,
    sphere_radius: float,
    default_restitution: float,
    start_pos: Sequence[float],
    contact_tol: float,
) -> list[dict[str, Any]]:
    if isinstance(obstacles, (str, bytes, bytearray)) or not isinstance(obstacles, Sequence):
        raise ValueError("obstacles must be a sequence of obstacle mappings")
    if len(obstacles) > 4096:
        raise ValueError("obstacles exceeds 4096 entries")

    parsed: list[dict[str, Any]] = []
    zero_vel = (0.0,) * dim
    for idx, raw in enumerate(obstacles):
        if not isinstance(raw, dict):
            raise ValueError(f"obstacle {idx} must be a dict")
        kind = raw.get("kind")
        if kind == "hyperplane":
            allowed = {"kind", "id", "point", "normal", "restitution", "velocity"}
            req = {"point", "normal"}
        elif kind == "segment":
            allowed = {"kind", "id", "a", "b", "radius", "restitution"}
            req = {"a", "b"}
        elif kind == "sphere":
            allowed = {"kind", "id", "center", "radius", "restitution", "velocity"}
            req = {"center", "radius"}
        elif kind == "spherical_cavity":
            allowed = {"kind", "id", "center", "radius", "restitution"}
            req = {"center", "radius"}
        else:
            raise ValueError(f"unsupported obstacle kind: {kind!r}")

        unknown = set(raw) - allowed
        if unknown:
            raise ValueError(f"unsupported keys for {kind}: {sorted(unknown)}")
        missing = req - set(raw)
        if missing:
            raise ValueError(f"missing keys for {kind}: {sorted(missing)}")

        obs_id = raw.get("id", f"{kind}_{idx}")
        if not isinstance(obs_id, str) or not obs_id.strip():
            raise ValueError("obstacle id must be a non-empty string")
        e_obs = (
            _restitution(raw["restitution"], "obstacle restitution")
            if "restitution" in raw
            else default_restitution
        )

        item: dict[str, Any] = {"kind": kind, "id": obs_id, "restitution": e_obs}
        if kind == "hyperplane":
            pt = _vector(raw["point"], "point", dim=dim)
            nrm = _unit_vector(raw["normal"], "normal", dim=dim)
            vel = _vector(raw["velocity"], "velocity", dim=dim) if "velocity" in raw else zero_vel
            toi_sphere_hyperplane(start_pos, zero_vel, sphere_radius, pt, nrm, contact_tol=contact_tol)
            item.update({"point": pt, "normal": nrm, "velocity": vel})
        elif kind == "segment":
            a_pt = _vector(raw["a"], "a", dim=dim)
            b_pt = _vector(raw["b"], "b", dim=dim)
            sr = _finite(raw.get("radius", 0.0), "segment radius", nonnegative=True)
            toi_sphere_segment(start_pos, zero_vel, sphere_radius, a_pt, b_pt, seg_radius=sr, contact_tol=contact_tol)
            item.update({"a": a_pt, "b": b_pt, "radius": sr})
        elif kind == "sphere":
            ctr = _vector(raw["center"], "center", dim=dim)
            obs_r = _finite(raw["radius"], "sphere radius", nonnegative=True)
            vel = _vector(raw["velocity"], "velocity", dim=dim) if "velocity" in raw else zero_vel
            toi_moving_spheres(start_pos, zero_vel, sphere_radius, ctr, zero_vel, obs_r, contact_tol=contact_tol)
            item.update({"center": ctr, "radius": obs_r, "velocity": vel})
        else:
            ctr = _vector(raw["center"], "center", dim=dim)
            obs_r = _finite(raw["radius"], "cavity radius", positive=True)
            toi_sphere_cavity(start_pos, zero_vel, sphere_radius, ctr, obs_r, contact_tol=contact_tol)
            item.update({"center": ctr, "radius": obs_r})
        parsed.append(item)
    return parsed


def trace_bounces(
    position: Sequence[float],
    velocity: Sequence[float],
    obstacles: Sequence[dict[str, Any]],
    *,
    radius: float = 0.0,
    mass: float = 1.0,
    restitution: float = 1.0,
    max_time: float | None = None,
    max_bounces: int = 64,
    contact_tol: float = EPS_CONTACT_GAP,
) -> dict[str, Any]:
    """Trace piecewise-linear flight between impulses from N-D rigid obstacles.

    Each independent contact counts toward max_bounces. Simultaneous orthogonal
    impacts are processed together, even at max_time. Non-orthogonal impacts
    and sustained sliding along the inside of a cavity raise ValueError.
    Each event records signed boundary work, dissipation and laboratory-frame
    kinetic energies. Same-time contacts retain their sequential observations.
    Totals cover only executed events, not unobserved future flight.
    """
    pos = _vector(position, "position")
    dim = len(pos)
    vel = _vector(velocity, "velocity", dim=dim)
    r = _finite(radius, "radius", nonnegative=True)
    m = _finite(mass, "mass", positive=True)
    default_e = _restitution(restitution)
    tol = _tolerance(contact_tol, "contact_tol")
    if max_time is not None:
        max_time = _finite(max_time, "max_time", nonnegative=True)
    if type(max_bounces) is not int or not 0 <= max_bounces <= 10000:
        raise ValueError("max_bounces must be an integer in 0..10000")

    parsed = _parse_obstacles(
        obstacles,
        dim=dim,
        sphere_radius=r,
        default_restitution=default_e,
        start_pos=pos,
        contact_tol=tol,
    )

    initial_pos = pos
    initial_vel = vel
    ke_initial = 0.5 * m * math.sumprod(vel, vel)
    t = 0.0
    path_length = 0.0
    waypoints: list[tuple[float, ...]] = [pos]
    waypoint_times: list[float] = [0.0]
    events: list[dict[str, Any]] = []
    last_contacts: set[int] = set()
    zero_vel = (0.0,) * dim

    while True:
        if max_time is not None and t >= max_time:
            terminated_by = "max_time"
            break
        if len(events) >= max_bounces:
            terminated_by = "max_bounces"
            break

        candidates: list[tuple[int, dict[str, Any]]] = []
        for obs_idx, obs in enumerate(parsed):
            kind = obs["kind"]
            if kind == "hyperplane":
                vb = obs["velocity"]
                p_t = tuple(pi + t * vbi for pi, vbi in zip(obs["point"], vb, strict=True))
                v_rel = tuple(vi - vbi for vi, vbi in zip(vel, vb, strict=True))
                raw_hit = toi_sphere_hyperplane(pos, v_rel, r, p_t, obs["normal"], contact_tol=tol)
                if raw_hit is None:
                    continue
                dt = raw_hit["time"]
                c_hit = tuple(pi + dt * vi for pi, vi in zip(pos, vel, strict=True))
                p_hit = tuple(pi + (t + dt) * vbi for pi, vbi in zip(obs["point"], vb, strict=True))
                err = r - math.sumprod(tuple(ci - pi for ci, pi in zip(c_hit, p_hit, strict=True)), obs["normal"])
                if err > 0.0:
                    c_hit = tuple(ci + err * ni for ci, ni in zip(c_hit, obs["normal"], strict=True))
                contact = tuple(ci - r * ni for ci, ni in zip(c_hit, obs["normal"], strict=True))
                hit = {"time": dt, "center": c_hit, "contact_point": contact, "normal": raw_hit["normal"]}
            elif kind == "segment":
                hit = toi_sphere_segment(
                    pos, vel, r, obs["a"], obs["b"], seg_radius=obs["radius"], contact_tol=tol
                )
            elif kind == "sphere":
                c_t = tuple(ci + t * vbi for ci, vbi in zip(obs["center"], obs["velocity"], strict=True))
                raw_hit = toi_moving_spheres(
                    pos, vel, r, c_t, obs["velocity"], obs["radius"], contact_tol=tol
                )
                if raw_hit is None:
                    continue
                hit = {
                    "time": raw_hit["time"],
                    "center": raw_hit["center1"],
                    "contact_point": raw_hit["contact_point"],
                    "normal": raw_hit["normal"],
                }
            else:
                hit = toi_sphere_cavity(pos, vel, r, obs["center"], obs["radius"], contact_tol=tol)
                # Zero restitution removes the entire normal velocity, even if
                # rounding leaves a small radial component after projection.
                if any(vel) and (hit is None or (obs_idx in last_contacts and obs["restitution"] == 0.0)):
                    raise ValueError("tangential motion along a spherical cavity requires continuous contact")

            if hit is None or (obs_idx in last_contacts and hit["time"] == 0.0):
                continue
            # Tangency to an external obstacle has a TOI but no impulse.
            vb = obs.get("velocity", zero_vel)
            relative = tuple(vi - vbi for vi, vbi in zip(vel, vb, strict=True))
            if math.sumprod(relative, hit["normal"]) < 0.0:
                candidates.append((obs_idx, hit))

        # A moving obstacle can accelerate a stationary particle.
        if not candidates and not any(vel):
            terminated_by = "stopped"
            break
        if not candidates and max_time is None:
            terminated_by = "escaped"
            break
        dt = min((hit["time"] for _, hit in candidates), default=math.inf)
        if max_time is not None and t + dt > max_time:
            rem = max_time - t
            new_pos = tuple(pi + rem * vi for pi, vi in zip(pos, vel, strict=True))
            path_length += math.hypot(*(b - a for a, b in zip(pos, new_pos, strict=True)))
            pos = new_pos
            t = max_time
            waypoints.append(pos)
            waypoint_times.append(t)
            terminated_by = "max_time"
            break

        # Save all incident normals before reflecting. A ray starting at a
        # segment endpoint has no incoming side to reconstruct on a second pass.
        contacts: list[tuple[int, dict[str, Any]]] = []
        laws: dict[tuple[float, ...], tuple[float, float]] = {}
        for obs_idx, hit in candidates:
            if not math.isclose(hit["time"], dt, rel_tol=EPS_CONTACT_GAP):
                continue
            obs = parsed[obs_idx]
            n = hit["normal"]
            law = (obs["restitution"], math.sumprod(obs.get("velocity", zero_vel), n))
            if laws.get(n) == law:
                continue  # Adjacent capsules can share the same rounded end.
            if any(abs(math.sumprod(n, other)) > EPS_CONTACT_GAP for other in laws):
                raise ValueError("simultaneous non-orthogonal impacts require a coupled contact model")
            laws[n] = law
            contacts.append((obs_idx, hit))
        if len(events) + len(contacts) > max_bounces:
            terminated_by = "max_bounces"
            break

        _, hit = min(contacts, key=lambda item: item[1]["time"])
        new_pos = hit["center"]
        if dt > 0.0:
            path_length += math.hypot(*(b - a for a, b in zip(pos, new_pos, strict=True)))
            t += dt
            pos = new_pos
            waypoints.append(pos)
            waypoint_times.append(t)
        else:
            pos = new_pos
        last_contacts = {idx for idx, _ in contacts}

        for obs_idx, hit in contacts:
            obs = parsed[obs_idx]
            vb = obs.get("velocity", zero_vel)
            outcome = collide_rigid_boundary(
                vel,
                hit["normal"],
                restitution=obs["restitution"],
                mass=m,
                boundary_velocity=vb,
            )
            vel_before = vel
            vel = outcome["velocity_after"]
            if (obs["kind"] == "spherical_cavity" and obs["restitution"] == 0.0
                    and math.hypot(*vel) <= EPS_NORMAL_APPROACH * math.hypot(*vel_before)):
                vel = zero_vel  # Radial impact, up to roundoff in the unit normal.
            # Use the actual emitted velocity after any radial-cavity roundoff snap.
            ke_before = outcome["kinetic_energy_before"]
            ke_after = (outcome["kinetic_energy_after"] if vel == outcome["velocity_after"]
                        else 0.5 * m * math.sumprod(vel, vel))
            work = outcome["external_work"]
            dissipated = outcome["dissipated_energy"]

            events.append(
                {
                    "time": t,
                    "obstacle_index": obs_idx,
                    "obstacle_id": obs["id"],
                    "kind": obs["kind"],
                    "position": pos,
                    "contact_point": hit["contact_point"],
                    "normal": outcome["normal"],
                    "velocity_before": vel_before,
                    "velocity_after": vel,
                    "impulse": outcome["impulse"],
                    "boundary_velocity": outcome["boundary_velocity"],
                    "kinetic_energy_before": ke_before,
                    "kinetic_energy_after": ke_after,
                    "external_work": work,
                    "dissipated_energy": dissipated,
                    "energy_balance_residual": balance_residual(ke_before, ke_after, work, -dissipated),
                }
            )

    ke_final = 0.5 * m * math.sumprod(vel, vel)
    total_work = math.fsum(event["external_work"] for event in events)
    total_dissipated = math.fsum(event["dissipated_energy"] for event in events)
    return {
        "initial_position": initial_pos,
        "initial_velocity": initial_vel,
        "final_position": pos,
        "final_velocity": vel,
        "elapsed_time": t,
        "total_path_length": path_length,
        "bounce_count": len(events),
        "terminated_by": terminated_by,
        "initial_kinetic_energy": ke_initial,
        "final_kinetic_energy": ke_final,
        "total_dissipated_energy": total_dissipated,
        "total_external_work": total_work,
        "energy_balance_residual": balance_residual(ke_initial, ke_final, total_work, -total_dissipated),
        "waypoints": waypoints,
        "waypoint_times": waypoint_times,
        "events": events,
    }
