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

Spec 005, decision 17 (R01-03 of the review): every convex part of a perimeter wedge has volume (the pyramid over a
triangle of positive area of its region, a pyramid that does not hold the axis), so a part the core gives as empty, flat
or unbounded is its tolerance. Since OGR-CoreBlock v0.1.23 (its spec 004, RF-15 to RF-17) a part is flat by its
thickness, so the tails along an edge of the pyramid almost parallel to the axis, hundreds of metres long, are measured
with the default tolerance; a spike of the region still makes an angle below its angular tolerance. Such a wedge is
measured again with :data:`FINE_TOL` (the public ``rel_tol`` of ``geometry.block``), kept as a safety net (spec 005,
decision 17, change of 2026-12-21); a part that still fails is left out when it is thin (:data:`THIN_SHARE` of the area
in the section) and the wedge cannot be measured when it is not. The trace of a joint is the larger of the core's (its edges on the free faces) and the sum of the edges of its
face on the contour of the excavation: a joint parallel to the axis ends at the vertical of a vertex of the section, an
edge the parts of the wedge may leave on a partition.

Lengths in metres, areas in m², volumes in m³; normals without unit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
from ogr_coreblock.geometry import REL_TOL, BlockLayout, FaceKind, block, extent, trace_lengths
from ogr_coreblock.orientation import Code
from ogr_coreblock.water import face_polygons

from ogr_infrablock.core.wedges.perimeter import CONTACT_TOL, Pyramid, Region, triangulate
from ogr_infrablock.core.wedges.truncation import EXCAVATION, JOINT, SOURCES, Piece

#: decision 17 (R01-03): the relative tolerance a perimeter wedge is measured again with when a part of it is empty, flat
#: or unbounded with the default one (``REL_TOL``, 1e-9): two orders above the rounding of its vertices (1e-15·L by
#: their condition, measured)
FINE_TOL = 1e-13
#: decision 17: a part that the fine tolerance cannot measure either is left out when its area in the section is no more
#: than this fraction of that of the wedge; when a larger one fails, the wedge cannot be measured
THIN_SHARE = 1e-3


@dataclass(frozen=True)
class Solid:
    """The half-spaces of a wedge: ``normals`` (M, 3) and ``ds`` (M,), the first three its joints, with
    their ``layout``; ``free_segments[j]`` are the segments of the section (from 1) the half-space j lies on,
    empty for a joint, a partition or the plane of a face of the tunnel; ``clips[j]`` the origin of a cut
    half-space (spec 006), None for any other.

    Decision 17 (R01-03): ``tol``, the relative tolerance it is measured with (every call to the core on it uses it);
    ``part_areas``, the area in the section of each convex part (of a perimeter wedge; empty for an end wedge, which is
    measured as before), and ``contour``, its sides on the excavation in the section (local x, y: pairs of points)."""

    normals: np.ndarray
    ds: np.ndarray
    layout: BlockLayout
    free_segments: tuple[tuple[int, ...], ...]
    clips: tuple[str | None, ...] = ()
    tol: float = REL_TOL
    part_areas: tuple[float, ...] = ()
    contour: tuple = ()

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
    areas = []
    for triangle in region.triangles:
        areas.append(_polygon_area([outline[k] for k in triangle]))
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
    contour = tuple((tuple(map(float, outline[u])), tuple(map(float, outline[(u + 1) % n])))
                    for u in range(n) if region.edge_segments[u])
    return Solid(np.array(normals), np.array(ds), layout, tuple(segments), tol=REL_TOL, part_areas=tuple(areas),
                 contour=contour)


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
    areas = []
    contour = []
    for number, piece in enumerate(pieces):
        outline = [np.asarray(point, dtype=float) for point in piece.points]
        n = len(outline)
        contour += [(tuple(map(float, outline[u])), tuple(map(float, outline[(u + 1) % n])))
                    for u in range(n) if piece.sides[u] is not None and piece.sides[u].kind == EXCAVATION]
        for triangle in triangulate(piece.points):
            areas.append(_polygon_area([outline[k] for k in triangle]))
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
    return Solid(np.array(normals), np.array(ds), layout, tuple(segments), tuple(clips), REL_TOL, tuple(areas),
                 tuple(contour))


def _polygon_area(points) -> float:
    """The area of a polygon of the section (shoelace)."""

    n = len(points)
    return 0.5 * abs(math.fsum(float(points[i][0]) * float(points[(i + 1) % n][1])
                               - float(points[(i + 1) % n][0]) * float(points[i][1]) for i in range(n)))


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
    NaN after the last vertex, and the half-space of each): what the views of spec 011 draw (``face_data``).

    Decision 17 (R01-03): ``solid``, the wedge as it was measured (with the fine tolerance, without the thin parts left
    out): every later call to the core on it takes this one; ``dropped``, the share of its area in the section left
    out; ``failed``, a part that is not thin could not be measured (the wedge cannot be given)."""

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
    solid: Solid | None = None  # decision 17: the wedge as it was measured (its tolerance and its parts)
    dropped: float = 0.0  # decision 17: the share of its area in the section left out (thin parts)
    failed: bool = False  # decision 17: some part that is not thin could not be measured
    #: spec 012, decision 48 (R01-13): the result of ``geometry.block`` it was read from (one case), for what needs the
    #: block of the wedge again (the support, ``wedge_loads``); not part of the measures
    core: object = field(default=None, compare=False, repr=False)


def measures(solid: Solid, frame: np.ndarray) -> Measures:
    """The measures of the wedge ``solid`` (one call to ``geometry.block`` of OGR-CoreBlock; decision 17, a few more
    when a part of a perimeter wedge fails with the default tolerance: :func:`settle`)."""

    frame = np.asarray(frame, dtype=float)
    solid, result, dropped, failed = settle(solid)
    return _read(solid, result, dropped, failed, frame)


def measures_many(solids, frame: np.ndarray) -> list[Measures]:
    """Spec 012, decision 48 (R01-13): the measures of each of ``solids``, as :func:`measures` gives them, with the
    wedges of the same layout (kinds and parts) and tolerance in one call to ``geometry.block``: each call costs some
    2.6 ms and each case 0.08 ms more. Each wedge comes out with the shapes it has measured alone (:func:`_case`) and
    with its numbers but for the rounding (the sums of the core change their last figure with the size of the batch);
    those that the default tolerance does not measure whole are measured again with the fine one, together too, and
    what :func:`settle` does after that goes one by one, as before."""

    frame = np.asarray(frame, dtype=float)
    out: list[Measures | None] = [None] * len(solids)
    firsts = _blocks(solids)
    # decision 17: those with a part that fails are measured again with the fine tolerance, together too; what is left
    # (a part that fails even then) is settled one by one
    failing = [i for i, solid in enumerate(solids) if solid.part_areas and not _whole(firsts[i])]
    fines = dict(zip(failing, _blocks([replace(solids[i], tol=FINE_TOL) for i in failing])))
    for i, solid in enumerate(solids):
        out[i] = _read(*_settle(solid, firsts[i], fines.get(i)), frame)
    return out


def _blocks(solids) -> list:
    """The result of ``geometry.block`` on each of ``solids`` (one case each, with its shapes alone), those of the same
    layout and tolerance in one call (decision 48)."""

    out: list = [None] * len(solids)
    groups: dict[tuple, list[int]] = {}
    for i, solid in enumerate(solids):
        # the core computes with the kinds and the parts of the layout only (its sources are the program's)
        groups.setdefault((solid.layout.kinds, solid.layout.parts, float(solid.tol)), []).append(i)
    for members in groups.values():
        if len(members) == 1:
            out[members[0]] = _block(solids[members[0]])
            continue
        first = solids[members[0]]
        result = block(np.stack([solids[i].normals for i in members]), np.stack([solids[i].ds for i in members]),
                       first.layout, rel_tol=first.tol)
        for row, i in enumerate(members):
            out[i] = _case(result, row, solids[i].layout)
    return out


def _case(result, row: int, layout: BlockLayout):
    """The case ``row`` of a result of ``geometry.block`` with the shapes it has alone: the slots of the vertices of a
    part, of the vertices of a face and of the edges that the batch adds for another case (padding: NaN or −1) are taken
    away, never below the slots the core gives a block of that layout (2k − 4 vertices, m − 1 per face, 3k − 6 edges)."""

    one = type(result)(*(np.asarray(value)[row:row + 1] for value in result))
    m = len(layout.kinds)
    counts = [int(np.count_nonzero(np.asarray(part))) for part in layout.parts]
    vertices = np.asarray(one.vertices)
    used = np.flatnonzero(~np.isnan(vertices).all(axis=(0, 1, 3)))
    slots = max([max(2 * k - 4, 4) for k in counts] + [int(used[-1]) + 1 if len(used) else 0])
    faces = np.asarray(one.faces)
    filled = np.flatnonzero((faces >= 0).any(axis=(0, 1, 2)))
    width = max(m - 1, 3, int(filled[-1]) + 1 if len(filled) else 0)
    edges = np.asarray(one.edges)
    taken = np.flatnonzero((edges >= 0).any(axis=(0, 1, 3)))
    edge_slots = max([max(3 * k - 6, 6) for k in counts] + [int(taken[-1]) + 1 if len(taken) else 0])
    return one._replace(vertices=vertices[:, :, :slots], faces=faces[..., :width], edges=edges[:, :, :edge_slots],
                        edge_faces=np.asarray(one.edge_faces)[:, :, :edge_slots])


def _read(solid: Solid, result, dropped: float, failed: bool, frame: np.ndarray) -> Measures:
    """The measures of the wedge ``solid`` from the result of ``geometry.block`` on it (one case)."""

    code = int(result.code[0])
    free = solid.free
    if not result.valid[0] or failed:
        nothing = np.full(3, np.nan)
        return Measures(float(np.nan_to_num(result.volume[0])), nothing, nothing, nothing, nothing, 0.0,
                        np.zeros(3), 0.0, {}, code, solid=solid, dropped=dropped, failed=failed, core=result)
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
    # decision 17: the edges of each joint face on the contour of the excavation, where the parts leave none on a free face
    traces = np.maximum(np.asarray(traces[:3]),
                        _contour_traces(polygons.polygons[0][keep], polygons.half_space[0][keep], solid.contour, frame))
    return Measures(float(result.volume[0]), np.asarray(result.centroid[0]), area[:3].copy(),
                    np.asarray(result.persistence[0][:3]), traces, float(area[free].sum()),
                    (area[free, None] * normal[free]).sum(axis=0), z_length, segment_area, code, clip_area,
                    polygons.polygons[0][keep], polygons.half_space[0][keep], drawn, solid, dropped, False, result)


def _block(solid: Solid):
    return block(solid.normals[None], solid.ds[None], solid.layout, rel_tol=solid.tol)


def _whole(result) -> bool:
    """The block is valid and every part of it has vertices (a part the core gives as empty, flat or unbounded has
    none)."""

    if not bool(result.valid[0]):
        return False
    vertices = np.asarray(result.vertices[0], dtype=float)
    return bool((~np.isnan(vertices).all(axis=(1, 2))).all())


def settle(solid: Solid) -> tuple[Solid, object, float, bool]:
    """Decision 17 (R01-03): the wedge ``solid`` as it can be measured, the result of ``geometry.block`` on it, the share
    of its area in the section left out and whether it failed. With the default tolerance when every part of it is
    measured (or it is not a perimeter wedge: no ``part_areas``); else with :data:`FINE_TOL`; else without the parts that
    still fail when they are thin (:data:`THIN_SHARE`). When every part fails flat or empty even then, the wedge is given
    as the core gives it (too small); when a part that is not thin fails, it failed."""

    return _settle(solid, _block(solid))


def _settle(solid: Solid, result, fine_result=None) -> tuple[Solid, object, float, bool]:
    """:func:`settle` from the result of ``geometry.block`` on ``solid`` with its tolerance and, when it was computed
    already (spec 012, decision 48: with others), on the same wedge with :data:`FINE_TOL`."""

    if not solid.part_areas or _whole(result):
        return solid, result, 0.0, False
    fine = replace(solid, tol=FINE_TOL)
    result = _block(fine) if fine_result is None else fine_result
    if _whole(result):
        return fine, result, 0.0, False
    codes = _part_codes(fine)
    failing = codes != 0
    areas = np.asarray(fine.part_areas, dtype=float)
    total = float(areas.sum())
    if failing.all() and not (codes == int(Code.UNBOUNDED_BLOCK)).any():
        return fine, result, 0.0, False  # every part flat or empty: too small, as the core says
    if not failing.any() or failing.all() or (areas[failing] > THIN_SHARE * total).any():
        return fine, result, 0.0, True
    keep = ~failing
    layout = BlockLayout(fine.layout.kinds, fine.layout.sources,
                         tuple(row for row, kept in zip(fine.layout.parts, keep) if kept))
    reduced = replace(fine, layout=layout, part_areas=tuple(areas[keep]))
    result = _block(reduced)
    share = float(areas[failing].sum()) / total if total > 0.0 else 0.0
    if not _whole(result):
        return reduced, result, share, True
    return reduced, result, share, False


def _part_codes(solid: Solid) -> np.ndarray:
    """The code of each convex part of ``solid`` measured alone with its tolerance (the parts with the same number of
    half-spaces in one call)."""

    rows = [np.asarray(row) for row in solid.layout.parts]
    codes = np.zeros(len(rows), dtype=int)
    groups: dict[int, list[int]] = {}
    for k, row in enumerate(rows):
        groups.setdefault(int(np.count_nonzero(row)), []).append(k)
    for members in groups.values():
        normals, ds = [], []
        for k in members:
            used = np.flatnonzero(rows[k])
            sign = rows[k][used].astype(float)
            normals.append(solid.normals[used] * sign[:, None])
            ds.append(solid.ds[used] * sign)
        result = block(np.array(normals), np.array(ds), rel_tol=solid.tol)
        codes[members] = np.asarray(result.code, dtype=int)
    return codes


def _contour_traces(polygons: np.ndarray, joint: np.ndarray, contour, frame: np.ndarray) -> np.ndarray:
    """Decision 17: per joint (3,), the length of the edges of its face polygons (``polygons`` (F, K, 3), global, NaN after
    the last vertex; ``joint`` (F,), 0 to 2) that lie on a side of ``contour`` (the sides of the wedge on the excavation,
    local x, y): both ends and the middle on the same side, to :data:`~perimeter.CONTACT_TOL` of its size."""

    out = np.zeros(3)
    polygons = np.asarray(polygons, dtype=float)
    if not len(contour) or not len(polygons):
        return out
    a = np.array([side[0] for side in contour], dtype=float)  # (S, 2)
    b = np.array([side[1] for side in contour], dtype=float)
    step = b - a
    span = np.einsum("sd,sd->s", step, step)
    size = float(np.ptp(np.vstack([a, b]), axis=0).max())
    tol = CONTACT_TOL * max(size, 1e-300)
    there = ~np.isnan(polygons).any(axis=2)  # (F, K)
    count = there.sum(axis=1)
    rows, k = np.nonzero(there & (count >= 2)[:, None])
    if not len(rows):
        return out
    start = polygons[rows, k]
    end = polygons[rows, (k + 1) % count[rows]]
    plane = np.asarray(frame, dtype=float)[:2]
    local, local_end = start @ plane.T, end @ plane.T

    def on(points: np.ndarray) -> np.ndarray:  # (E, 2) → (E, S): the point is on the side
        offset = points[:, None, :] - a[None]
        t = np.clip(np.einsum("esd,sd->es", offset, step) / np.where(span > 0.0, span, 1.0), 0.0, 1.0)
        return np.linalg.norm(offset - t[..., None] * step[None], axis=2) <= tol

    lies = (on(local) & on(local_end) & on(0.5 * (local + local_end))).any(axis=1)
    np.add.at(out, np.asarray(joint, dtype=int)[rows[lies]], np.linalg.norm(end - start, axis=1)[lies])
    return out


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
