# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The 3D scene of an excavation and its wedges (spec 011, RF-6, RF-10 to RF-14, RF-16; plan, «La escena 3D en el
núcleo»). No Qt here: the window turns a :class:`Scene3D` into the data of the 3D view of OGR-CoreBlock 015.

Where things are (decision 10; the help of the reference program, «3D Coordinates»): the section in the plane z = 0
of the local axes of spec 003 and the apex of every perimeter wedge in it. The tunnel drawn goes from the least to
the largest local z of the perimeter wedges, with a margin of a tenth of the size of the section on each side (half
the size of the section on each side when there is none). The end wedges are computed with their face at z = 0
(spec 005): the near one is drawn with its face at the largest z of the tunnel drawn, the far one at the least, and
their bolts with them.

A wedge moves, when the wedges are separated, along the direction of its movement (the result; the help: «the
direction of movement is always the sliding direction for each wedge»); one that does not move (infinitely stable)
along the mean normal of its face on the excavation, towards the opening (decision 11).

The faces of a wedge are those of the result (``Wedge.faces``, convex, one per half-space and convex part); those of
one half-space that share a side are joined while the face can still be fanned from one of its vertices, so that the
seams of the convex parts are not drawn across a face (the 3D view of OGR-CoreBlock fans each face into triangles
from its first vertex).

Lengths in metres; directions in the global axes x East, y North, z up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of

#: the margin of the tunnel drawn beyond the perimeter wedges, as a fraction of the size of the section
MARGIN = 0.1
#: two points nearer than this fraction of the size of a wedge are the same
SAME_POINT = 1e-9


@dataclass(frozen=True)
class WedgeSolid:
    """A wedge as the views draw it: its ``vertices`` (V, 3) where it is drawn, its ``faces`` (convex polygons of their
    indices, anticlockwise seen from outside) with the ``face_kinds`` («joint», «free», «clip»), the joint of each
    joint face and the origin of each cut; its unit ``direction`` of separation; the ``shift`` that took an end wedge
    to its end; and its datum of the result (``data``)."""

    number: int
    kind: str
    end: str | None
    vertices: np.ndarray
    faces: tuple
    face_kinds: tuple
    face_joints: tuple
    face_clips: tuple
    direction: np.ndarray | None
    shift: np.ndarray
    data: dict
    #: spec 011, decision 65 (R01-10, RF-1): the vertex its number goes by, where it is drawn (:func:`drawn_apex`)
    apex: np.ndarray | None = None

    @property
    def valid(self) -> bool:
        return bool(self.data.get("valid"))

    @property
    def filtered(self) -> bool:
        """Excluded by a filter of spec 010 (its data kept, RF-14): drawn grey."""

        reason = self.data.get("reason") or {}
        return not self.valid and str(reason.get("code", "")).startswith("wedge.filtered")

    @property
    def drawable(self) -> bool:
        return len(self.vertices) > 0 and len(self.faces) > 0 and (self.valid or self.filtered)

    def joint_faces(self) -> list[np.ndarray]:
        """The polygons (K, 3) of its joint faces, where it is drawn."""

        return [self.vertices[list(face)] for face, kind in zip(self.faces, self.face_kinds) if kind == "joint"]


@dataclass(frozen=True)
class BoltSegment:
    """A bolt drawn: ``key`` (source, item, position, row, end) as the result names it; its ``property``; ``start`` and
    ``stop`` (3,) where it is drawn; ``wedge``, the number of the wedge it acts on (None: one of all the bolts, not
    tied to a wedge); ``failure``, its mode of failure (a bolt that acts).

    Spec 011, decision 62 (R01-08, RF-6): a bolt that acts brings its data of the result: its length ``inside`` the
    wedge and ``anchored`` beyond it (m), the ``force`` it applies (kN) and its ``efficiency`` (None when it has none)."""

    key: tuple
    property: str
    start: np.ndarray
    stop: np.ndarray
    wedge: int | None = None
    failure: str | None = None
    length: float = 0.0
    inside: float | None = None
    anchored: float | None = None
    force: float | None = None
    efficiency: float | None = None


@dataclass(frozen=True)
class Scene3D:
    """Everything the 3D views draw of a project (RF-6): the local axes ``frame`` (rows X, Y, Z), the local z
    ``z_range`` of the tunnel drawn, the ``excavation`` tube and the extruded ``surfaces`` ((key, vertices, faces)),
    the ``wedges`` and the ``bolts`` (those that act, tied to their wedge, and the others), and whether the
    excavation is a vertical ``shaft``."""

    frame: np.ndarray
    z_range: tuple[float, float]
    excavation: tuple | None = None
    surfaces: tuple = ()
    wedges: tuple = ()
    bolts: tuple = ()
    shaft: bool = False
    computed: bool = False
    notes: tuple = field(default_factory=tuple)
    #: spec 011, decision 61 (R01-08, RF-4): the shotcrete of the perimeter, (key of its property, vertices, faces)
    shotcrete: tuple = ()

    def wedge(self, number: int) -> WedgeSolid | None:
        return next((w for w in self.wedges if w.number == number), None)

    def end_shift(self, end: str) -> np.ndarray:
        """Where the face of an end wedge goes: the near one to the largest z of the tunnel drawn, the far one to the
        least (decision 10)."""

        z = self.z_range[1] if end == "near" else self.z_range[0]
        return z * np.asarray(self.frame, dtype=float)[2]

    def framing(self) -> tuple:
        """What the views frame (decision 41, change of 2026-12-11): the axes, the tunnel drawn, the tube, the
        surfaces and the wedges drawn, exactly; the bolts and the colours are not in it, so moving a bolt keeps the
        cameras."""

        def exact(points) -> bytes:
            return np.ascontiguousarray(points, dtype=float).tobytes()

        parts = [exact(self.frame), tuple(float(z) for z in self.z_range)]
        parts.append(exact(self.excavation[0]) if self.excavation is not None else None)
        parts += [(key, exact(points)) for key, points, _ in self.surfaces]
        parts += [(w.number, exact(w.vertices)) for w in self.wedges if w.drawable]
        return tuple(parts)

    def snap_points(self, classes=("wedges", "excavation", "bolts")) -> np.ndarray:
        """(P, 3): the vertices a measure snaps to (RF-16): of the wedges drawn, of the excavation and of the bolts,
        each only if its class is in ``classes`` (change of 2026-12-11, decision 44: the snap of each class is turned
        on and off)."""

        out = [w.vertices for w in self.wedges if w.drawable] if "wedges" in classes else []
        if self.excavation is not None and "excavation" in classes:
            out.append(self.excavation[0])
        if "bolts" in classes:
            out += [np.vstack([b.start, b.stop]) for b in self.bolts]
        return np.vstack(out) if out else np.zeros((0, 3))


# ------------------------------------------------------------ geometry


def _size(section) -> float:
    points = np.asarray(section, dtype=float)
    return float(np.linalg.norm(points.max(axis=0) - points.min(axis=0))) if len(points) else 1.0


def extrude(points, frame: np.ndarray, z0: float, z1: float, closed: bool) -> tuple[np.ndarray, tuple]:
    """A polyline of the section (local x, y) extruded along Z from ``z0`` to ``z1``: (vertices (2N, 3), quads)."""

    points = np.asarray(points, dtype=float).reshape(-1, 2)
    frame = np.asarray(frame, dtype=float)
    n = len(points)
    flat = points[:, :1] * frame[0] + points[:, 1:2] * frame[1]
    vertices = np.vstack([flat + z0 * frame[2], flat + z1 * frame[2]])
    count = n if closed else n - 1
    faces = tuple((i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(count))
    return vertices, faces


def _normal(points: np.ndarray) -> np.ndarray:
    return 0.5 * np.cross(points, np.roll(points, -1, axis=0)).sum(axis=0)


def _without_collinear(points: np.ndarray, tol: float) -> np.ndarray:
    keep = []
    n = len(points)
    for i in range(n):
        a, b, c = points[i - 1], points[i], points[(i + 1) % n]
        if np.linalg.norm(np.cross(b - a, c - b)) > tol * max(np.linalg.norm(b - a), np.linalg.norm(c - b), 1e-300):
            keep.append(b)
    return np.array(keep) if len(keep) >= 3 else points


def merge_coplanar(polygons: list[np.ndarray], tol: float) -> list[np.ndarray]:
    """The polygons of one plane, those that share a side joined while the union can be fanned from one of its
    vertices (decision 9)."""

    out = [np.asarray(p, dtype=float) for p in polygons]
    merged = True
    while merged and len(out) > 1:
        merged = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                joined = _join(out[i], out[j], tol)
                if joined is not None:
                    out[i] = joined
                    del out[j]
                    merged = True
                    break
            if merged:
                break
    return out


def _join(a: np.ndarray, b: np.ndarray, tol: float) -> np.ndarray | None:
    """``a`` and ``b`` joined along a side they share (a side of one is the other's turned round), if the union can
    be fanned; None otherwise."""

    for i in range(len(a)):
        p, q = a[i], a[(i + 1) % len(a)]
        for k in range(len(b)):
            r, s = b[k], b[(k + 1) % len(b)]
            if np.linalg.norm(p - s) <= tol and np.linalg.norm(q - r) <= tol:
                # a: … p q …, b: … r(=q) s(=p) …: the union goes a up to p, then b from s+1 round to r, then a on
                ring = [a[(i + 1 + m) % len(a)] for m in range(len(a))]  # q … p
                ring += [b[(k + 2 + m) % len(b)] for m in range(len(b) - 2)]  # after s … before r
                union = _without_collinear(np.array(ring), 1e-9)
                normal = _normal(a)
                return _fanned(union, normal / max(np.linalg.norm(normal), 1e-300), tol)
    return None


def _fanned(points: np.ndarray, normal: np.ndarray, tol: float) -> np.ndarray | None:
    """``points`` turned so that the fan from its first vertex covers it (every triangle (p₀, pᵢ, pᵢ₊₁) turns the
    way of ``normal``): a polygon star-shaped from one of its vertices, as the 3D view of OGR-CoreBlock fans a face;
    None if no vertex will do."""

    n = len(points)
    for start in range(n):
        ring = np.roll(points, -start, axis=0)
        turns = np.cross(ring[1:-1] - ring[0], ring[2:] - ring[0]) @ normal
        if (turns >= -tol * tol - 1e-12).all():
            return ring
    return None


def wedge_geometry(faces: list[dict]) -> tuple[np.ndarray, tuple, tuple, tuple, tuple]:
    """The vertices and the faces of a wedge from the faces of the result, those of one half-space joined where they
    can be fanned from their first vertex: (vertices (V, 3), faces, kinds, joints, clips)."""

    if not faces:
        return np.zeros((0, 3)), (), (), (), ()
    every = np.vstack([np.asarray(f["points"], dtype=float) for f in faces])
    size = float(np.linalg.norm(every.max(axis=0) - every.min(axis=0))) or 1.0
    tol = SAME_POINT * size * 1e3
    groups: dict[tuple, list] = {}
    for face in faces:
        key = (face["kind"], face.get("joint"), face.get("clip"),
               tuple(np.round(_normal(np.asarray(face["points"], dtype=float)) /
                              max(np.linalg.norm(_normal(np.asarray(face["points"], dtype=float))), 1e-300), 6)))
        groups.setdefault(key, []).append(np.asarray(face["points"], dtype=float))
    points: list[np.ndarray] = []
    out_faces, kinds, joints, clips = [], [], [], []

    def index(point) -> int:
        for k, q in enumerate(points):
            if np.linalg.norm(q - point) <= tol:
                return k
        points.append(point)
        return len(points) - 1

    for (kind, joint, clip, _), polygons in groups.items():
        for polygon in merge_coplanar(polygons, tol):
            indices = []
            for p in polygon:
                k = index(p)
                if not indices or indices[-1] != k:
                    indices.append(k)
            if len(indices) > 1 and indices[0] == indices[-1]:
                indices.pop()
            if len(indices) >= 3:
                out_faces.append(tuple(indices))
                kinds.append(kind)
                joints.append(joint)
                clips.append(clip)
    return np.array(points), tuple(out_faces), tuple(kinds), tuple(joints), tuple(clips)


def separation_direction(wedge: dict, faces: list[dict]) -> np.ndarray | None:
    """Decision 11: the direction of movement of the result, or the mean outward normal of its free faces."""

    if wedge.get("direction") is not None:
        d = np.asarray(wedge["direction"], dtype=float)
        n = np.linalg.norm(d)
        return d / n if n > 0.0 else None
    total = np.zeros(3)
    for face in faces:
        if face["kind"] == "free":
            total += _normal(np.asarray(face["points"], dtype=float))
    n = np.linalg.norm(total)
    return total / n if n > 0.0 else None


# ------------------------------------------------------------ the scene of a project


def drawn_apex(wedge: dict, vertices: np.ndarray, frame: np.ndarray, shift: np.ndarray) -> np.ndarray | None:
    """Decision 65 (R01-10, RF-1): the vertex of the wedge drawn that is its apex, where its three joints meet; a wedge
    cut before its apex has not got it, and the nearest of its vertices takes its place."""

    if not len(vertices):
        return None
    local = np.asarray(wedge.get("apex") or (math.nan,) * 3, dtype=float)
    if local.shape != (3,) or not np.isfinite(local).all():
        return None
    point = local @ np.asarray(frame, dtype=float) + shift
    return vertices[int(np.argmin(np.linalg.norm(vertices - point, axis=1)))]


def build_scene(project, data: dict | None) -> Scene3D:
    """The scene of ``project`` with its result «wedges» ``data`` (None, or one of another model: the excavation
    without wedges)."""

    frame = axes(*axis_of(project))
    shaft = bool(project.section("analysis").shaft)
    section_value = project.section("section")
    if section_value is None:
        return Scene3D(frame, (-1.0, 1.0), shaft=shaft)
    section = np.asarray(section_value.vertices, dtype=float)
    size = _size(section)
    wedges_data = list((data or {}).get("wedges", []))
    # the extent of the perimeter wedges along Z (decision 10)
    zs = [np.asarray(f["points"], dtype=float) @ frame[2] for w in wedges_data if w["kind"] == "perimeter"
          for f in w.get("faces", [])]
    if zs:
        z = np.concatenate(zs)
        z0, z1 = float(z.min()) - MARGIN * size, float(z.max()) + MARGIN * size
    else:
        z0, z1 = -0.5 * size, 0.5 * size
    scene = Scene3D(frame, (z0, z1), shaft=shaft, computed=data is not None)
    tube = extrude(section, frame, z0, z1, closed=True)
    surfaces = []
    boundaries = project.section("boundaries")
    ground = getattr(boundaries, "ground", None)
    if ground is not None and len(ground.vertices) >= 2:
        surfaces.append(("ground", *extrude(ground.vertices, frame, z0, z1, closed=False)))
    truncation = getattr(boundaries, "truncation", None)
    if truncation is not None and len(truncation.vertices) >= 2:
        surfaces.append(("truncation", *extrude(truncation.vertices, frame, z0, z1,
                                                 closed=bool(getattr(truncation, "closed", False)))))
    wedges = []
    for wedge in wedges_data:
        faces = list(wedge.get("faces", []))
        shift = scene.end_shift(wedge["end"]) if wedge["kind"] == "end" and wedge.get("end") else np.zeros(3)
        moved = [{**f, "points": (np.asarray(f["points"], dtype=float) + shift).tolist()} for f in faces]
        vertices, polygons, kinds, joints, clips = wedge_geometry(moved)
        wedges.append(WedgeSolid(int(wedge["number"]), wedge["kind"], wedge.get("end"), vertices, polygons, kinds,
                                 joints, clips, separation_direction(wedge, faces), shift, wedge,
                                 drawn_apex(wedge, vertices, frame, shift)))
    shifts = {9: scene.end_shift("near"), 10: scene.end_shift("far")}
    bolts = _acting_bolts(data, frame, shifts) + _other_bolts(project, frame, (z0, z1), scene, data)
    shotcrete = shotcrete_strips(section, project.section("support").shotcrete_layers, frame, z0, z1,
                                 SHOTCRETE_GAP * size)
    return Scene3D(frame, (z0, z1), (tube[0], tube[1]), tuple(surfaces), tuple(wedges), tuple(bolts), shaft,
                   data is not None, shotcrete=tuple(shotcrete))


#: decision 61: how far the shotcrete is drawn from the excavation, towards the opening, as a fraction of the size of the
#: section, so that the two surfaces do not fight in the depth of the picture [SIN FUENTE]
SHOTCRETE_GAP = 0.004
#: the longest a corner of a strip moved off the contour may be, in gaps (a sharp corner is not drawn as a spike)
MITRE_LIMIT = 4.0


def shotcrete_spans(contour, layers) -> list[tuple[int, float, float]]:
    """Decision 61 (the help of the reference program: «only the colour of the innermost layer of shotcrete will be
    displayed»): the stretches of the perimeter some layer covers, each with the index of the innermost layer over it (the
    last of the list, the one the designer draws furthest inside): (index, s₀, length), the touching ones of one layer
    joined, also across the first vertex."""

    from ogr_infrablock.core.support import layout

    if not layers or contour.total <= 0.0:
        return []
    stretches = [layout.stretch_of(contour, layer) for layer in layers]
    cuts = {0.0, contour.total}
    for stretch in stretches:
        for a, b in contour.intervals(*stretch):
            cuts.update((a, b))
    cuts = sorted(cuts)
    pieces: list[list] = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a <= contour.tol:
            continue
        middle = 0.5 * (a + b)
        over = [k for k, stretch in enumerate(stretches) if contour.contains(middle, *stretch)]
        if not over:
            continue
        top = max(over)
        if pieces and pieces[-1][0] == top and abs(pieces[-1][2] - a) <= contour.tol:
            pieces[-1][2] = b
        else:
            pieces.append([top, a, b])
    if len(pieces) > 1 and pieces[0][0] == pieces[-1][0] and pieces[0][1] <= contour.tol \
            and abs(pieces[-1][2] - contour.total) <= contour.tol:
        last = pieces.pop()
        pieces[0] = [last[0], last[1], pieces[0][2] + contour.total]
    return [(k, a % contour.total, min(b - a, contour.total)) for k, a, b in pieces]


def offset_path(points, gap: float) -> np.ndarray:
    """The polyline ``points`` (local x, y) of an anticlockwise contour moved ``gap`` to its left, into the opening:
    each corner along the bisector of its two segments (mitre, no longer than :data:`MITRE_LIMIT` gaps)."""

    p = np.asarray(points, dtype=float).reshape(-1, 2)
    keep = [0] + [k for k in range(1, len(p)) if np.linalg.norm(p[k] - p[k - 1]) > 1e-12]
    p = p[keep]
    if len(p) < 2:
        return p
    steps = p[1:] - p[:-1]
    tangents = steps / np.linalg.norm(steps, axis=1)[:, None]
    normals = np.column_stack([-tangents[:, 1], tangents[:, 0]])  # the left of the direction: into the opening
    out = np.empty_like(p)
    out[0] = p[0] + gap * normals[0]
    out[-1] = p[-1] + gap * normals[-1]
    for k in range(1, len(p) - 1):
        bisector = normals[k - 1] + normals[k]
        size = np.linalg.norm(bisector)
        if size < 1e-12:
            out[k] = p[k] + gap * normals[k]
            continue
        bisector /= size
        cos = float(bisector @ normals[k])
        out[k] = p[k] + bisector * gap * min(1.0 / max(cos, 1e-12), MITRE_LIMIT)
    return out


def shotcrete_strips(section, layers, frame: np.ndarray, z0: float, z1: float, gap: float) -> list[tuple]:
    """Decision 61 (R01-08, RF-4): the shotcrete of the perimeter as the 3D views draw it: each stretch of
    :func:`shotcrete_spans` along the contour, moved ``gap`` into the opening and extruded from ``z0`` to ``z1``:
    (key of the property of its layer, vertices, faces)."""

    from ogr_infrablock.core.support import layout

    if not layers:
        return []
    contour = layout.Contour(section)
    out = []
    for index, s0, length in shotcrete_spans(contour, layers):
        path = offset_path(contour.path(s0, length), gap)
        if len(path) < 2:
            continue
        vertices, faces = extrude(path, frame, z0, z1, closed=False)
        out.append((layers[index].property, vertices, faces))
    return out


_END_SOURCES = ("end_pattern", "end_spot")


def _key(bolt: dict) -> tuple:
    end = None
    if bolt["source"] in _END_SOURCES:
        end = "near" if bolt["wedge"] == 9 else "far"
    return bolt["source"], int(bolt["item"]), int(bolt["position"]), int(bolt["row"]), end


def _acting_bolts(data: dict | None, frame: np.ndarray, shifts: dict) -> list[BoltSegment]:
    """The bolts that act on a wedge (the result «bolts» of spec 009, local head and end), each tied to its wedge."""

    out = []
    for bolt in (data or {}).get("bolts", []):
        shift = shifts.get(int(bolt["wedge"]), np.zeros(3)) if bolt["source"] in _END_SOURCES else np.zeros(3)
        start = np.asarray(bolt["head"], dtype=float) @ frame + shift
        stop = np.asarray(bolt["end"], dtype=float) @ frame + shift
        out.append(BoltSegment(_key(bolt), bolt["property"], start, stop, int(bolt["wedge"]), bolt.get("failure"),
                               float(bolt.get("length", np.linalg.norm(stop - start))), _number(bolt.get("inside")),
                               _number(bolt.get("anchored")), _number(bolt.get("force")),
                               _number(bolt.get("efficiency"))))
    return out


def _number(value) -> float | None:
    return None if value is None else float(value)


def _other_bolts(project, frame: np.ndarray, z_range, scene: Scene3D, data: dict | None) -> list[BoltSegment]:
    """Every bolt of the model along the tunnel drawn that does not act on a wedge (RF-13, «All»): the rows of the
    patterns, the spot bolts and the bolts of the ends, with their nominal length."""

    from ogr_infrablock.core.support import layout

    acting = {_key(b) for b in (data or {}).get("bolts", [])}
    support = project.section("support")
    section = project.section("section")
    contour = layout.Contour(section.vertices)
    out = []

    def add(key, prop, head_local, direction_local, length, shift=np.zeros(3)):
        if key in acting:
            return
        head = np.asarray(head_local, dtype=float)
        stop = head + length * np.asarray(direction_local, dtype=float)
        out.append(BoltSegment(key, prop, head @ frame + shift, stop @ frame + shift, None, None, float(length)))

    z0, z1 = z_range
    for item, pattern in enumerate(support.patterns):
        positions = layout.pattern_positions(contour, pattern)
        for k in layout.rows(pattern.offset, pattern.out_of_plane_spacing, z0, z1):
            z = pattern.offset + k * pattern.out_of_plane_spacing
            for p in positions:
                add(("pattern", item, p.index, int(k), None), pattern.property, (p.xy[0], p.xy[1], z), p.direction,
                    pattern.length)
    for item, bolt in enumerate(support.spot_bolts):
        p = layout.spot_position(contour, bolt)
        add(("spot", item, 0, 0, None), bolt.property, (p.xy[0], p.xy[1], bolt.offset), p.direction, bolt.length)
    for item, pattern in enumerate(support.end_patterns):
        for end in layout.pattern_ends(pattern):
            direction = layout.end_direction(pattern.orientation, end)
            for number, (_, _, xy) in enumerate(layout.end_grid(section.vertices, pattern)):
                add(("end_pattern", item, number, 0, end), pattern.property, (xy[0], xy[1], 0.0), direction,
                    pattern.length, scene.end_shift(end))
    for item, bolt in enumerate(support.end_spot_bolts):
        add(("end_spot", item, 0, 0, bolt.end), bolt.property, (bolt.point[0], bolt.point[1], 0.0),
            layout.end_direction(bolt.orientation, bolt.end), bolt.length, scene.end_shift(bolt.end))
    return out


# ------------------------------------------------------------ measuring (RF-16) and coordinates (RF-8)


def local_of(frame: np.ndarray, point) -> np.ndarray:
    """The local coordinates (x, y, z) of a global point (spec 003: the origin of the section is the global one)."""

    return np.asarray(frame, dtype=float) @ np.asarray(point, dtype=float)


def trend_plunge(vector) -> tuple[float, float]:
    """The trend (0–360°, clockwise from North) and the plunge (positive down) of a global vector (spec 002)."""

    east, north, up = (float(v) for v in vector)
    length = math.sqrt(east * east + north * north + up * up)
    if length == 0.0:
        return 0.0, 0.0
    trend = math.degrees(math.atan2(east, north)) % 360.0
    plunge = math.degrees(math.asin(max(-1.0, min(1.0, -up / length))))
    if plunge < 0.0:  # a line is given pointing down (spec 002): turn it round
        trend, plunge = (trend + 180.0) % 360.0, -plunge
    return trend, plunge


def measure(points, frame: np.ndarray) -> dict[str, Any]:
    """RF-16: of two or three global points A, B (C): the length AB, its trend and plunge, its ``components`` along the
    local X, Y and Z (change of 2026-12-11, decision 44: the help of the reference program lists those of the plane of
    each orthogonal view), the local coordinates of each point and, with C, the angle ABC in degrees."""

    points = [np.asarray(p, dtype=float) for p in points]
    out: dict[str, Any] = {"points": [local_of(frame, p).tolist() for p in points]}
    if len(points) >= 2:
        a, b = points[0], points[1]
        out["length"] = float(np.linalg.norm(b - a))
        out["trend"], out["plunge"] = trend_plunge(b - a)
        out["components"] = (np.asarray(frame, dtype=float) @ (b - a)).tolist()
    if len(points) >= 3:
        u, v = points[0] - points[1], points[2] - points[1]
        nu, nv = np.linalg.norm(u), np.linalg.norm(v)
        out["angle"] = (math.degrees(math.acos(max(-1.0, min(1.0, float(u @ v) / (nu * nv)))))
                        if nu > 0.0 and nv > 0.0 else 0.0)
    return out


def nearest_on_screen(screen_points: np.ndarray, depth: np.ndarray, x: float, y: float,
                      within: float) -> int | None:
    """The index of the point of ``screen_points`` (P, 2) nearest the pixel (x, y), within ``within`` pixels and in
    front of the eye (``depth`` > 0); None if there is none (RF-16)."""

    if len(screen_points) == 0:
        return None
    d = np.hypot(screen_points[:, 0] - x, screen_points[:, 1] - y)
    d = np.where(np.asarray(depth) > 0.0, d, np.inf)
    k = int(np.argmin(d))
    return k if d[k] <= within else None


def ray_plane(origin, direction, point, normal) -> np.ndarray | None:
    """Where the line of sight (``origin``, ``direction``) meets the plane through ``point`` of ``normal``."""

    origin, direction = np.asarray(origin, dtype=float), np.asarray(direction, dtype=float)
    normal = np.asarray(normal, dtype=float)
    denominator = float(direction @ normal)
    if abs(denominator) < 1e-12:
        return None
    t = float((np.asarray(point, dtype=float) - origin) @ normal) / denominator
    return origin + t * direction


def view_axes(frame: np.ndarray, direction) -> tuple[int, int]:
    """RF-8: the two local axes of the plane of a view (those that look least along ``direction``), in the order of
    the help of the reference program (plan X, Z; front X, Y; side Z, Y): the first is the one that crosses the
    screen."""

    along = np.abs(np.asarray(frame, dtype=float) @ np.asarray(direction, dtype=float))
    deepest = int(np.argmax(along))
    return {0: (2, 1), 1: (0, 2), 2: (0, 1)}[deepest]
