# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The water force on the joints of a wedge (spec 007, RF-5, RF-6; plan, «Los polígonos de las juntas los da la
medida de la cuña» and «El agua en el cálculo de las cuñas»).

The faces of the three joints of a wedge are its polygons in each convex part (``solid.Measures``): never the
faces of a cut (spec 006, RF-12) nor the free ones. For each joint, the pressure field of its property
(``core.water.pressure``): a linear one is given at the vertices and OGR-CoreBlock integrates it exactly; any
other, and any with zero pressure on the boundary, is a function of the points that OGR-CoreBlock integrates by
subdivision (007, RF-8, RF-9). Only a positive pressure acts, against the outward normal of the face: into the
wedge (the theory manual of the reference program, §2.1.4; Hoek and Bray 1981).

Zero pressure on the boundary (RF-5, decision 6 of the spec): the hydrostatic pressure of each point times
min(1, d/D), d its distance to the excavation — in the section, to the contour of the section, for a perimeter
wedge; along the axis, to the plane of the face, for an end wedge — and D the largest d of the vertices of the
faces of that joint in the wedge.

A grid whose excavation drains (RF-23, RF-25): the field of an end wedge is ``PressureField.end`` (``of_wedge``), and
its subdivision stops at the change of ``PressureField.tolerance`` (decision 27): the faces are integrated in groups
of one tolerance.

Forces in kN, lengths in m, pressures in kPa.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ogr_coreblock.water import water_force

#: points compared at once with the segments of the section near them
_CHUNK = 1024


@dataclass(frozen=True)
class WedgeWater:
    """The water of a wedge: ``total`` (3,), the sum of the forces of its joints (kN, global), which enters the
    active forces of its equilibrium (OGR-CoreBlock 006); ``per_joint``, the magnitude of the force on each of
    its three joints (kN, RF-9)."""

    total: np.ndarray
    per_joint: tuple[float, float, float]


DRY = WedgeWater(np.zeros(3), (0.0, 0.0, 0.0))


def distance_to_outline(xy: np.ndarray, outline) -> np.ndarray:
    """The distance (m) from each point ``xy`` (Q, 2) to the closed polyline ``outline`` (the section).

    Spec 007, decision 32: with the distance d of the centre of a block of points to its nearest segment and r the
    radius of the block, every point has a segment within d + r, and one farther than d + 2r from the centre is
    farther than that from all of them: it is left out. The distance to those that stay takes the same operations
    with or without the others, so the result is the same to the last bit."""

    a = np.asarray(outline, dtype=float)
    step = np.roll(a, -1, axis=0) - a
    ax, ay, sx, sy = a[:, 0], a[:, 1], step[:, 0], step[:, 1]
    length2 = np.maximum(sx ** 2 + sy ** 2, 1e-300)

    def squared(x, y, k):
        x, y = x[:, None], y[:, None]
        t = np.clip(((x - ax[k]) * sx[k] + (y - ay[k]) * sy[k]) / length2[k], 0.0, 1.0)
        return (x - (ax[k] + t * sx[k])) ** 2 + (y - (ay[k] + t * sy[k])) ** 2

    xy = np.asarray(xy, dtype=float)
    every = np.arange(len(a))
    slack = 1e-9 * (1.0 + np.abs(a).max())  # over the rounding: a segment is left out only when surely farther
    out = np.empty(len(xy))
    for start in range(0, len(xy), _CHUNK):
        x, y = xy[start:start + _CHUNK, 0], xy[start:start + _CHUNK, 1]
        cx, cy = 0.5 * (x.min() + x.max()), 0.5 * (y.min() + y.max())
        radius = np.sqrt((x - cx) ** 2 + (y - cy) ** 2).max()
        centre = np.sqrt(squared(np.array([cx]), np.array([cy]), every)[0])
        near = every[~(centre > centre.min() + 2.0 * radius * (1.0 + 1e-9) + slack)]
        out[start:start + _CHUNK] = np.sqrt(squared(x, y, near).min(axis=1))
    return out


def _finite(points: np.ndarray) -> np.ndarray:
    """Whether the three coordinates of each point (..., 3) are finite: one by one, much faster than ``all`` over an
    axis of three (decision 32)."""

    return np.isfinite(points[..., 0]) & np.isfinite(points[..., 1]) & np.isfinite(points[..., 2])


def _distance(local: np.ndarray, kind: str, section) -> np.ndarray:
    """d of RF-5 at local points (..., 3): to the contour of the section (perimeter), or |Z| (end)."""

    if kind == "end":
        return np.abs(local[..., 2])
    flat = local.reshape(-1, 3)
    d = np.full(len(flat), np.nan)
    ok = _finite(flat)
    if ok.any():
        d[ok] = distance_to_outline(flat[ok, :2], section)
    return d.reshape(local.shape[:-1])


def wedge_water(polygons, polygon_joint, fields, frame, depth: float, kind: str = "perimeter",
                section=None) -> WedgeWater:
    """RF-5, RF-6: the water of a wedge whose joint faces are ``polygons`` (F, K, 3, global, m) of the joints
    ``polygon_joint`` (F,), with the pressure field of each of its three joints in ``fields`` (None: no water);
    ``frame``, the local axes of the excavation (rows X, Y, Z); ``depth``, the depth below the roof end of a
    shaft of its plane Z = 0 (``WaterContext.depth_of_section``); ``kind``, «perimeter» or «end», and
    ``section``, the vertices of the section (for zero pressure on the boundary)."""

    if polygons is None or len(polygons) == 0 or not any(f is not None for f in fields):
        return DRY
    polygons = np.asarray(polygons, dtype=float)
    joint = np.asarray(polygon_joint, dtype=int)
    frame = np.asarray(frame, dtype=float)
    total = np.zeros(3)
    per_joint = [0.0, 0.0, 0.0]

    def local_of(points):
        return np.einsum("...d,ad->...a", points, frame)

    # D of RF-5: the largest distance of a vertex of each joint to the excavation
    reach = {}
    for j, field in enumerate(fields):
        if field is not None and field.zero:
            d = _distance(local_of(polygons[joint == j]), kind, section)
            reach[j] = float(np.nanmax(d)) if np.isfinite(d).any() else 0.0

    linear = [f for f in range(len(polygons)) if fields[joint[f]] is not None and fields[joint[f]].linear]
    other = [f for f in range(len(polygons)) if fields[joint[f]] is not None and not fields[joint[f]].linear]
    if linear:
        chosen = polygons[linear]
        values = np.full(chosen.shape[:-1], np.nan)
        for row, f in enumerate(linear):
            values[row] = fields[joint[f]].pressure(local_of(chosen[row]), depth)
        values = np.where(np.isnan(chosen).all(axis=-1), np.nan, values)
        result = water_force(chosen[None], values[None])
        total += result.total[0]
        for row, f in enumerate(linear):
            per_joint[joint[f]] += float(result.magnitude[0, row])
    # spec 007, decision 27: the faces of a field with its own tolerance of the subdivision apart
    groups: dict[float, list[int]] = {}
    for f in other:
        groups.setdefault(fields[joint[f]].tolerance, []).append(f)
    for tolerance, faces in groups.items():
        total += _integrated(polygons, faces, joint, fields, local_of, depth, kind, section, reach, tolerance,
                             per_joint)
    return WedgeWater(total, (per_joint[0], per_joint[1], per_joint[2]))


def _integrated(polygons, other, joint, fields, local_of, depth, kind, section, reach, tolerance,
                per_joint) -> np.ndarray:
    """RF-6: the force (3,) of the faces ``other`` whose pressure is a function of the points, integrated by
    subdivision up to the change ``tolerance`` (OGR-CoreBlock 007, RF-9); their magnitudes added to ``per_joint``."""

    chosen = polygons[other]

    def pressure(points):
        out = np.full(points.shape[:-1], np.nan)
        for row, f in enumerate(other):
            at = points[0, row]
            asked = _finite(at)
            if not asked.any():
                continue
            field = fields[joint[f]]
            local = local_of(at[asked])
            value = field.pressure(local, depth)
            if field.zero:
                span = reach[joint[f]]
                d = _distance(local, kind, section)
                value = value * (np.minimum(1.0, d / span) if span > 0.0 else 0.0)
            out[0, row, asked] = value
        return out

    result = water_force(chosen[None], pressure, rel_tol=tolerance)
    for row, f in enumerate(other):
        per_joint[joint[f]] += float(result.magnitude[0, row])
    return result.total[0]


def wedge_face_pressures(project, number: int, count: int | None = None) -> list[dict] | None:
    """Spec 011, RF-17 (from spec 007, RF-15): the triangles of the face of each joint of wedge ``number`` of
    ``project`` (the sampling of spec 008, about ``count`` per joint: that of the field stress by default) with the
    water pressure (kPa) at their centroids, as :func:`wedge_water` integrates it (zero on the excavation where the
    property says so); None when the wedge is not formed. Vertices and centroids global, in metres, where the
    calculation puts the wedge (an end wedge with its face at z = 0)."""

    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.excavation.model import axis_of
    from ogr_infrablock.core.stress.sampling import joint_samples
    from ogr_infrablock.core.wedges.compute import _water_fields, all_shapes

    shape = next((s for s in all_shapes(project) if s.number == int(number)), None)
    if shape is None or shape.size.joint_polygons is None or len(shape.size.joint_polygons) == 0:
        return None
    fields, _notes, context = _water_fields(project)
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint,
                            int(count or project.section("stress").sample_points))
    frame = axes(*axis_of(project))
    section = project.section("section").vertices
    depth = context.depth_of_section(shape.kind, shape.end)
    numbers = project.section("joints").combination
    out = []
    for joint in range(3):
        mine = samples.joint == joint
        centroids = samples.centroids[mine]
        field = fields[joint]
        if field is not None:  # spec 007, RF-25: the field of an end wedge of a draining grid
            field = field.of_wedge(shape.kind)
        values = np.zeros(len(centroids))
        if field is not None and len(centroids):
            local = np.einsum("...d,ad->...a", centroids, frame)
            values = np.asarray(field.pressure(local, depth), dtype=float)
            if field.zero:
                polygons = np.asarray(shape.size.joint_polygons)[np.asarray(shape.size.polygon_joint) == joint]
                reach = _distance(np.einsum("...d,ad->...a", polygons, frame), shape.kind, section)
                span = float(np.nanmax(reach)) if np.isfinite(reach).any() else 0.0
                d = _distance(local, shape.kind, section)
                values = values * (np.minimum(1.0, d / span) if span > 0.0 else 0.0)
            values = np.where(np.isfinite(values), np.maximum(values, 0.0), 0.0)
        out.append({"joint": int(numbers[joint]), "vertices": samples.vertices[mine].tolist(),
                    "centroids": centroids.tolist(), "areas": samples.areas[mine].tolist(),
                    "pressure": values.tolist(), "wet": field is not None})
    return out
