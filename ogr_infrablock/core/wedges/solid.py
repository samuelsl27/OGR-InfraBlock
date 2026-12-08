# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A wedge as a block of OGR-CoreBlock and its measures (spec 005, RF-1, RF-10 to RF-12; plan, «La cuña 3D
la calcula ``geometry.block``» and «Medidas»).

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

from ogr_infrablock.core.wedges.perimeter import Pyramid, Region


@dataclass(frozen=True)
class Solid:
    """The half-spaces of a wedge: ``normals`` (M, 3) and ``ds`` (M,), the first three its joints, with
    their ``layout``; ``free_segments[j]`` are the segments of the section (from 1) the half-space j lies on,
    empty for a joint, a partition or the plane of a face of the tunnel."""

    normals: np.ndarray
    ds: np.ndarray
    layout: BlockLayout
    free_segments: tuple[tuple[int, ...], ...]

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


# ------------------------------------------------------------ the measures (RF-10, RF-11)


@dataclass(frozen=True)
class Measures:
    """What OGR-CoreBlock gives of the block of a wedge: ``volume``; ``centroid`` (3,) global; per joint
    ``joint_area``, ``persistence`` and ``trace`` (3,) (the trace is the sum of its edges on the free faces,
    as the tunnel program measures it: OGR-CoreBlock 004, RF-6, «total»); ``exposed_area`` (the free
    faces); ``exposed`` (3,), Σ aₖ n̂ₖ of the free faces, normals towards the opening (RF-13); ``z_length``,
    the extent of the free faces along the axis (RF-10, «the exposed length of the wedge in the direction
    of the tunnel axis»); ``segment_area``, the exposed area on each segment of the section; ``code``, the
    code of OGR-CoreBlock (0 when the block is a block)."""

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
    return Measures(float(result.volume[0]), np.asarray(result.centroid[0]), area[:3].copy(),
                    np.asarray(result.persistence[0][:3]), np.asarray(traces[:3]), float(area[free].sum()),
                    (area[free, None] * normal[free]).sum(axis=0), z_length, segment_area, code)
