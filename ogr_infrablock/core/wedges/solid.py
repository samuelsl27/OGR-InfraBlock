# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A wedge as a block of OGR-CoreBlock and its measures (spec 005, RF-1, RF-10 to RF-12; plan, «La cuña 3D
la calcula ``geometry.block``» and «Medidas»).

A wedge cut by a surface or a plane (spec 006) has, besides, half-spaces of kind «clip» (``FaceKind.CLIP``)
whose source is the origin of the cut (``truncation.SOURCES``): its faces are neither joints nor exposed.

A wedge is the intersection of half-spaces nᵢ · x ≤ dᵢ (global axes x East, y North, z up; OGR-CoreBlock 004,
RF-1): the three joints of its code through its apex and, for a perimeter wedge, the triangles of its region
in the section extruded along the axis: their sides on the section are free faces (the surface of the
excavation, normal towards the opening) and their diagonals are partitions, each shared whole by two
triangles (OGR-CoreBlock 004, RF-19). The block, its volume, its faces and their areas, edges and
persistences are OGR-CoreBlock's (``geometry.block``); here they are read as the data of a wedge.

Lengths in metres, areas in m², volumes in m³; normals without unit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from ogr_coreblock.geometry import BlockLayout, FaceKind, block, extent, trace_lengths
from ogr_coreblock.water import face_polygons

from ogr_infrablock.core.wedges.perimeter import Pyramid, Region, triangulate
from ogr_infrablock.core.wedges.truncation import EXCAVATION, JOINT, SOURCES, Piece


@dataclass(frozen=True)
class Solid:
    """The half-spaces of a wedge: ``normals`` (M, 3) and ``ds`` (M,), the first three its joints, with
    their ``layout``; ``free_segments[j]`` are the segments of the section (from 1) the half-space j lies on,
    empty for a joint, a partition or the plane of a face of the tunnel; ``clips[j]`` the origin of a cut
    half-space (spec 006), None for any other."""

    normals: np.ndarray
    ds: np.ndarray
    layout: BlockLayout
    free_segments: tuple[tuple[int, ...], ...]
    clips: tuple[str | None, ...] = ()

    @property
    def free(self) -> np.ndarray:
        """Which half-spaces are faces on the excavation (M booleans)."""

        return np.array([kind == FaceKind.FREE for kind in self.layout.kinds], dtype=bool)


def to_global(frame: np.ndarray, x: float, y: float, z: float = 0.0) -> np.ndarray:
    """The local point (x, y, z) in the global axes (spec 003, RF-3)."""

    frame = np.asarray(frame, dtype=float)
    return x * frame[0] + y * frame[1] + z * frame[2]


def joint_half_spaces(pyramid: Pyramid, apex: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The three half-spaces aᵢ · x ≤ aᵢ · p of the joints through the apex p (global)."""

    return pyramid.normals, pyramid.normals @ np.asarray(apex, dtype=float)


def perimeter_solid(region: Region, pyramid: Pyramid, frame: np.ndarray, joint_numbers=(1, 2, 3)) -> Solid:
    """RF-1: the half-spaces and the convex parts of the perimeter wedge of ``region``. A line of the plane
    of the section, m · (x, y) ≤ c (m its normal out of the triangle), is the plane (m_x X + m_y Y) · x ≤ c
    (the axes are orthonormal and the section is at z = 0)."""

    frame = np.asarray(frame, dtype=float)
    normals, ds = joint_half_spaces(pyramid, to_global(frame, *region.apex))
    normals, ds = list(normals), list(ds)
    kinds = [int(FaceKind.JOINT)] * 3
    sources = list(joint_numbers)
    segments: list[tuple[int, ...]] = [(), (), ()]
    outline = [np.asarray(point, dtype=float) for point in region.outline]
    n = len(outline)
    planes: dict[tuple, int] = {}
    rows = []
    for triangle in region.triangles:
        row = {0: 1, 1: 1, 2: 1}
        for k in range(3):
            u, v = triangle[k], triangle[(k + 1) % 3]
            a, b = outline[u], outline[v]
            step = b - a
            m = np.array([step[1], -step[0]]) / math.hypot(*step)  # out of the triangle (anticlockwise)
            outer = (v - u) % n == 1  # an edge of the outline, from vertex u to u + 1
            if outer and not region.edge_segments[u]:
                continue  # a side of the cone: the joints already bound the wedge there
            key = ("edge", u) if outer else ("diagonal", min(u, v), max(u, v))
            if key not in planes:
                planes[key] = len(normals)
                normals.append(m[0] * frame[0] + m[1] * frame[1])
                ds.append(float(m @ a))
                kinds.append(int(FaceKind.FREE if outer else FaceKind.PARTITION))
                sources.append(region.edge_segments[u][0] if outer else -1)
                segments.append(region.edge_segments[u] if outer else ())
                row[planes[key]] = 1
            else:
                row[planes[key]] = -1  # a diagonal, the other side of the triangle that made it
        rows.append(row)
    m_count = len(normals)
    parts = tuple(tuple(row.get(j, 0) for j in range(m_count)) for row in rows)
    layout = BlockLayout(tuple(kinds), tuple(sources), parts)
    return Solid(np.array(normals), np.array(ds), layout, tuple(segments))


def cut_solid(pieces: list[Piece], pyramid: Pyramid, apex: tuple[float, float], frame: np.ndarray,
              joint_numbers=(1, 2, 3)) -> Solid:
    """Spec 006, RF-3, RF-10, RF-20: the half-spaces and the convex parts of a perimeter wedge whose region
    the surfaces have cut into ``pieces`` (``truncation.cut_region``); ``apex`` is that of the wedge before
    the cut (local x, y). Each piece is cut into triangles as the region is; a side on the excavation is a
    free face, a side of the cone is left to the joints, a side made by a surface is a «clip» with its
    origin, and a diagonal is a partition (plan, «La cuña recortada como bloque de OGR-CoreBlock»)."""

    frame = np.asarray(frame, dtype=float)
    normals, ds = joint_half_spaces(pyramid, to_global(frame, *apex))
    normals, ds = list(normals), list(ds)
    kinds = [int(FaceKind.JOINT)] * 3
    sources = list(joint_numbers)
    segments: list[tuple[int, ...]] = [(), (), ()]
    clips: list[str | None] = [None, None, None]
    planes: dict[tuple, int] = {}
    rows = []
    for number, piece in enumerate(pieces):
        outline = [np.asarray(point, dtype=float) for point in piece.points]
        n = len(outline)
        for triangle in triangulate(piece.points):
            row = {0: 1, 1: 1, 2: 1}
            for k in range(3):
                u, v = triangle[k], triangle[(k + 1) % 3]
                a, b = outline[u], outline[v]
                step = b - a
                m = np.array([step[1], -step[0]]) / math.hypot(*step)  # out of the triangle (anticlockwise)
                outer = (v - u) % n == 1
                side = piece.sides[u] if outer else None
                if side is not None and side.kind == JOINT:
                    continue  # a side of the cone: the joints already bound the wedge there
                key = (number, "side", u) if outer else (number, "diagonal", min(u, v), max(u, v))
                if key not in planes:
                    planes[key] = len(normals)
                    normals.append(m[0] * frame[0] + m[1] * frame[1])
                    ds.append(float(m @ a))
                    if side is None:
                        kinds.append(int(FaceKind.PARTITION))
                        sources.append(-1)
                        segments.append(())
                        clips.append(None)
                    elif side.kind == EXCAVATION:
                        kinds.append(int(FaceKind.FREE))
                        sources.append(side.segments[0])
                        segments.append(side.segments)
                        clips.append(None)
                    else:
                        kinds.append(int(FaceKind.CLIP))
                        sources.append(SOURCES.index(side.source))
                        segments.append(())
                        clips.append(side.source)
                    row[planes[key]] = 1
                else:
                    row[planes[key]] = -1  # a diagonal, the other side of the triangle that made it
            rows.append(row)
    m_count = len(normals)
    parts = tuple(tuple(row.get(j, 0) for j in range(m_count)) for row in rows)
    layout = BlockLayout(tuple(kinds), tuple(sources), parts)
    return Solid(np.array(normals), np.array(ds), layout, tuple(segments), tuple(clips))


# ------------------------------------------------------------ the measures (RF-10, RF-11)


@dataclass(frozen=True)
class Measures:
    """What OGR-CoreBlock gives of the block of a wedge: ``volume``; ``centroid`` (3,) global; per joint
    ``joint_area``, ``persistence`` and ``trace`` (3,) (the trace is the sum of its edges on the free faces,
    as the tunnel program measures it: OGR-CoreBlock 004, RF-6, «total»); ``exposed_area`` (the free
    faces); ``exposed`` (3,), Σ aₖ n̂ₖ of the free faces, normals towards the opening (RF-13); ``z_length``,
    the extent of the free faces along the axis (RF-10, «the exposed length of the wedge in the direction
    of the tunnel axis»); ``segment_area``, the exposed area on each segment of the section; ``code``, the
    code of OGR-CoreBlock (0 when the block is a block); ``clip_area``, the area of the faces of each cut
    (spec 006), by its origin; ``joint_polygons`` (F, K, 3), the faces of the three joints in each convex part,
    global, their vertices anticlockwise seen from outside and NaN after the last, and ``polygon_joint`` (F,),
    the joint of each (0 to 2): what spec 007 integrates the water pressure on (OGR-CoreBlock 007,
    ``face_polygons``); ``face_polygons``, the faces of every convex part as OGR-CoreBlock gives them (the polygons,
    NaN after the last vertex, and the half-space of each): what the views of spec 011 draw (``face_data``)."""

    volume: float
    centroid: np.ndarray
    joint_area: np.ndarray
    persistence: np.ndarray
    trace: np.ndarray
    exposed_area: float
    exposed: np.ndarray
    z_length: float
    segment_area: dict
    code: int
    clip_area: dict | None = None
    joint_polygons: np.ndarray | None = None
    polygon_joint: np.ndarray | None = None
    face_polygons: tuple = ()  # spec 011: (polygons (F, K, 3), their half-spaces (F,)) of every face of every part


def measures(solid: Solid, frame: np.ndarray) -> Measures:
    """The measures of the wedge ``solid`` (one call to ``geometry.block`` of OGR-CoreBlock)."""

    result = block(solid.normals[None], solid.ds[None], solid.layout)
    code = int(result.code[0])
    free = solid.free
    if not result.valid[0]:
        nothing = np.full(3, np.nan)
        return Measures(float(np.nan_to_num(result.volume[0])), nothing, nothing, nothing, nothing, 0.0,
                        np.zeros(3), 0.0, {}, code)
    area = np.nan_to_num(result.face_area[0])
    normal = np.nan_to_num(result.face_normal[0])
    traces = trace_lengths(np.nan_to_num(result.edge_length), over=free).total[0]
    # the vertices of the free faces, in every part
    points = []
    for part in range(result.faces.shape[1]):
        for j in np.flatnonzero(free):
            index = result.faces[0, part, j]
            points.extend(result.vertices[0, part, index[index >= 0]])
    z_length = float(extent(np.array(points)[None], np.asarray(frame, dtype=float)[2]).length[0]) if points else 0.0
    segment_area: dict[int, float] = {}
    for j in np.flatnonzero(free):
        for segment in solid.free_segments[j][:1]:  # collinear segments share one plane: the first
            segment_area[segment] = segment_area.get(segment, 0.0) + float(area[j])
    clip_area: dict[str, float] = {}
    for j, source in enumerate(solid.clips):
        if source is not None:
            clip_area[source] = clip_area.get(source, 0.0) + float(area[j])
    polygons = face_polygons(result.vertices, result.faces)
    keep = (polygons.half_space[0] < 3) & ~np.isnan(polygons.polygons[0]).all(axis=(-2, -1))
    drawn = (polygons.polygons[0], polygons.half_space[0])  # spec 011: read only when the result is written
    return Measures(float(result.volume[0]), np.asarray(result.centroid[0]), area[:3].copy(),
                    np.asarray(result.persistence[0][:3]), np.asarray(traces[:3]), float(area[free].sum()),
                    (area[free, None] * normal[free]).sum(axis=0), z_length, segment_area, code, clip_area,
                    polygons.polygons[0][keep], polygons.half_space[0][keep], drawn)


def face_data(solid: Solid, size: Measures, joint_numbers) -> tuple[dict, ...]:
    """Spec 011, RF-24: the faces of a wedge as the result keeps them: ``{"kind": "joint" | "free" | "clip",
    "joint": its number (a joint), "clip": the origin of the cut (a clip), "points": [[x, y, z], …]}``, global, in
    metres, anticlockwise seen from outside (their right-hand normal points out of the wedge)."""

    out = []
    if not size.face_polygons:
        return ()
    kinds = solid.layout.kinds
    clips = solid.clips or (None,) * len(kinds)
    polygons, half_spaces = size.face_polygons
    for polygon, j in zip(polygons, half_spaces):
        j = int(j)
        points = polygon[~np.isnan(polygon).any(axis=1)]
        if len(points) < 3:
            continue
        kind = FaceKind(kinds[j])
        name = {FaceKind.JOINT: "joint", FaceKind.FREE: "free", FaceKind.CLIP: "clip"}.get(kind)
        if name is None or len(points) < 3:
            continue
        out.append({"kind": name, "joint": int(joint_numbers[j]) if kind == FaceKind.JOINT else None,
                    "clip": clips[j] if kind == FaceKind.CLIP else None,
                    "points": [[float(v) for v in p] for p in points]})
    return tuple(out)
