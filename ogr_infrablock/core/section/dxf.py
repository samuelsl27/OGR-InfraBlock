# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The 2D DXF of the section: our own reader and writer (spec 002, RF-26 to RF-30; the owner's
decision of 2026-12-08: no new dependency).

The reader takes the text (ASCII) form of DXF, a list of pairs «group code / value» (the DXF
reference of its format, public since release 12), and reads from its ENTITIES section:

- ``LINE``: two points, in the coordinates of the drawing;
- ``LWPOLYLINE`` and ``POLYLINE``/``VERTEX``/``SEQEND``: their vertices, their closed flag (70, bit 1)
  and the arcs of their bulges (42: the tangent of a quarter of the sweep, positive anticlockwise); a
  3D polyline (70, bit 8) only when all its vertices have the same height; meshes are not read;
- ``ARC`` and ``CIRCLE``: the polygon inscribed with the density of a circle of
  :data:`CIRCLE_SEGMENTS` segments.

ARC, CIRCLE, LWPOLYLINE and 2D POLYLINE are in their own coordinates (OCS), set by their extrusion
(210/220/230): seen from below, (0, 0, −1), their x is the drawing's −x; one that leans away from ±Z is
not in the plane of the section and is not read. Whatever is not read is counted by its kind
(:attr:`Drawing.skipped`), and said: blocks inserted, texts, hatches, splines.

Coordinates are taken to metres with the unit the user chooses (RF-27); the header's ``$INSUNITS``
is only a proposal (:attr:`Drawing.units`), as it is often missing or wrong.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Collection, Iterator, Mapping

from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.section.templates import arc_points, arc_segments

Point = tuple[float, float]

#: the units a drawing may be in, and their metres (RF-27)
UNITS: dict[str, float] = {"m": 1.0, "cm": 0.01, "mm": 0.001, "ft": 0.3048, "in": 0.0254}
#: ``$INSUNITS`` → the unit it proposes (the codes of the DXF header)
_INSUNITS = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m"}
#: the segments of a full circle for arcs, circles and bulges (as a new circle, spec 002 RF-8)
CIRCLE_SEGMENTS = 40
#: why an entity was not read, after its kind
NOT_IN_PLANE = " (not in the XY plane)"


class DxfError(ProjectError):
    """A file that cannot be read as a DXF in text form."""


@dataclass(frozen=True)
class Piece:
    """A polyline of the drawing in metres: its points and whether it is closed (the last point joins
    the first, which is not repeated), its ``kind`` (the entity it came from) and its ``layer``."""

    points: tuple[Point, ...]
    closed: bool
    kind: str = ""
    layer: str = ""


@dataclass(frozen=True)
class Drawing:
    """What a DXF gave: its ``pieces``, what was not read by kind (``skipped``) and the unit its
    header proposes (``units``, None when it says nothing useful)."""

    pieces: tuple[Piece, ...]
    skipped: Mapping[str, int] = field(default_factory=dict)
    units: str | None = None


# ------------------------------------------------------------ the pairs of the file


def _pairs(lines: list[str]) -> Iterator[tuple[int, str, int]]:
    """(group code, value, line number of the value) of each pair."""

    for i in range(0, len(lines) - 1, 2):
        code = lines[i].strip()
        try:
            number = int(code)
        except ValueError:
            raise DxfError(say("dxf.malformed", line=i + 1)) from None
        yield number, lines[i + 1].strip(), i + 2


def _float(value: str, line: int) -> float:
    try:
        number = float(value)
    except ValueError:
        raise DxfError(say("dxf.malformed", line=line)) from None
    if not math.isfinite(number):
        raise DxfError(say("dxf.malformed", line=line))
    return number


class _Entity:
    """The pairs of one entity, read as it is needed."""

    def __init__(self, kind: str) -> None:
        self.kind = kind
        self.pairs: list[tuple[int, str, int]] = []
        self.vertices: list["_Entity"] = []  # a POLYLINE's

    def first(self, code: int, default: float | None = None) -> float | None:
        for c, value, line in self.pairs:
            if c == code:
                return _float(value, line)
        return default

    def text(self, code: int) -> str:
        return next((value for c, value, _ in self.pairs if c == code), "")

    def extrusion(self) -> tuple[float, float, float]:
        return (self.first(210, 0.0), self.first(220, 0.0), self.first(230, 1.0))


def _entities(text: str) -> tuple[list[_Entity], str | None]:
    """The entities of the ENTITIES section, a POLYLINE with its VERTEX, and the unit of the header."""

    lines = text.splitlines()
    if len(lines) < 2:
        raise DxfError(say("dxf.not_dxf"))
    pairs = list(_pairs(lines))
    if not any(code == 0 and value == "SECTION" for code, value, _ in pairs):
        raise DxfError(say("dxf.not_dxf"))
    units = None
    entities: list[_Entity] = []
    section, current, polyline = None, None, None
    for index, (code, value, line) in enumerate(pairs):
        if code == 2 and index > 0 and pairs[index - 1][:2] == (0, "SECTION"):
            section = value
            continue
        if section == "HEADER" and code == 9 and value == "$INSUNITS" and index + 1 < len(pairs):
            units = _INSUNITS.get(int(_float(pairs[index + 1][1], pairs[index + 1][2])))
        if code == 0 and value in ("ENDSEC", "SECTION", "EOF"):
            section = None if value != "SECTION" else section
            current = polyline = None
            continue
        if section != "ENTITIES":
            continue
        if code == 0:
            if value == "VERTEX" and polyline is not None:
                current = _Entity(value)
                polyline.vertices.append(current)
                continue
            if value == "SEQEND":
                current = polyline = None
                continue
            current = _Entity(value)
            entities.append(current)
            polyline = current if value == "POLYLINE" else None
        elif current is not None:
            current.pairs.append((code, value, line))
    return entities, units


# ------------------------------------------------------------ geometry of the entities


def _bulge_points(p1: Point, p2: Point, bulge: float) -> list[Point]:
    """The points after ``p1`` of the arc of a bulge from ``p1`` to ``p2`` (``p2`` included)."""

    sweep = 4.0 * math.atan(bulge)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    chord = math.hypot(dx, dy)
    if chord == 0.0 or abs(sweep) < 1e-12:
        return [p2]
    radius = chord / (2.0 * math.sin(abs(sweep) / 2.0))
    # the centre: from the middle of the chord, along its left normal for an anticlockwise arc
    rise = radius * math.cos(sweep / 2.0) * (1.0 if sweep > 0 else -1.0)
    mx, my = p1[0] + dx / 2.0, p1[1] + dy / 2.0
    cx, cy = mx - dy / chord * rise, my + dx / chord * rise
    start = math.atan2(p1[1] - cy, p1[0] - cx)
    points = arc_points((cx, cy), radius, start, sweep, arc_segments(sweep, CIRCLE_SEGMENTS))[1:]
    points[-1] = p2
    return points


def _with_bulges(vertices: list[Point], bulges: list[float], closed: bool) -> list[Point]:
    out = [vertices[0]]
    n = len(vertices)
    for i in range(n if closed else n - 1):
        p1, p2 = vertices[i], vertices[(i + 1) % n]
        out += _bulge_points(p1, p2, bulges[i]) if bulges[i] else [p2]
    if closed:
        out.pop()  # back to the first: not repeated
    return out


def _ocs(extrusion: tuple[float, float, float]):
    """How a point of an entity's own coordinates goes to the drawing's, or None when the entity is
    not in the XY plane."""

    ex, ey, ez = extrusion
    norm = math.sqrt(ex * ex + ey * ey + ez * ez) or 1.0
    if math.hypot(ex, ey) / norm > 1e-9:
        return None
    return (lambda x, y: (-x, y)) if ez < 0 else (lambda x, y: (x, y))


def _piece(entity: _Entity) -> tuple[list[Point], bool] | None | str:
    """The points and the closed flag of an entity; None for one not read; ``NOT_IN_PLANE`` for one
    out of the plane."""

    kind = entity.kind
    if kind == "LINE":
        a = (entity.first(10, 0.0), entity.first(20, 0.0))
        b = (entity.first(11, 0.0), entity.first(21, 0.0))
        return [a, b], False
    if kind in ("ARC", "CIRCLE", "LWPOLYLINE"):
        to_drawing = _ocs(entity.extrusion())
        if to_drawing is None:
            return NOT_IN_PLANE
    if kind == "CIRCLE":
        cx, cy = entity.first(10, 0.0), entity.first(20, 0.0)
        r = entity.first(40, 0.0)
        pts = arc_points((cx, cy), r, 0.0, 2.0 * math.pi, CIRCLE_SEGMENTS)[:-1]
        return [to_drawing(x, y) for x, y in pts], True
    if kind == "ARC":
        cx, cy, r = entity.first(10, 0.0), entity.first(20, 0.0), entity.first(40, 0.0)
        start, end = math.radians(entity.first(50, 0.0)), math.radians(entity.first(51, 360.0))
        sweep = (end - start) % (2.0 * math.pi) or 2.0 * math.pi
        pts = arc_points((cx, cy), r, start, sweep, arc_segments(sweep, CIRCLE_SEGMENTS))
        return [to_drawing(x, y) for x, y in pts], False
    if kind == "LWPOLYLINE":
        closed = bool(int(entity.first(70, 0.0)) & 1)
        vertices, bulges = [], []
        for code, value, line in entity.pairs:
            if code == 10:
                vertices.append([_float(value, line), 0.0])
                bulges.append(0.0)
            elif code == 20 and vertices:
                vertices[-1][1] = _float(value, line)
            elif code == 42 and vertices:
                bulges[-1] = _float(value, line)
        if not vertices:
            return None
        pts = _with_bulges([tuple(v) for v in vertices], bulges, closed)
        return [to_drawing(x, y) for x, y in pts], closed
    if kind == "POLYLINE":
        flags = int(entity.first(70, 0.0))
        if flags & (16 | 64):  # a polygon mesh or a polyface: not a polyline of the section
            return None
        three_d = bool(flags & 8)
        to_drawing = (lambda x, y: (x, y)) if three_d else _ocs(entity.extrusion())
        if to_drawing is None:
            return NOT_IN_PLANE
        vertices = [(v.first(10, 0.0), v.first(20, 0.0)) for v in entity.vertices]
        if three_d:
            heights = [v.first(30, 0.0) for v in entity.vertices]
            if heights and max(heights) - min(heights) > 1e-9 * max(1.0, max(abs(h) for h in heights)):
                return NOT_IN_PLANE
        bulges = [0.0 if three_d else v.first(42, 0.0) for v in entity.vertices]
        if not vertices:
            return None
        closed = bool(flags & 1)
        pts = _with_bulges(vertices, bulges, closed)
        return [to_drawing(x, y) for x, y in pts], closed
    return None


# ------------------------------------------------------------ reading (T11: RF-27)


def read_text(text: str, unit: str = "m") -> Drawing:
    """The pieces of the DXF ``text``, in metres from ``unit`` (:data:`UNITS`)."""

    factor = UNITS[unit]
    entities, units = _entities(text)
    pieces: list[Piece] = []
    skipped: dict[str, int] = {}
    for entity in entities:
        got = _piece(entity)
        if got is None or got == NOT_IN_PLANE:
            key = entity.kind + (NOT_IN_PLANE if got == NOT_IN_PLANE else "")
            skipped[key] = skipped.get(key, 0) + 1
            continue
        points, closed = got
        pieces.append(Piece(tuple((x * factor, y * factor) for x, y in points), closed, entity.kind, entity.text(8)))
    return Drawing(tuple(pieces), skipped, units)


def read_bytes(data: bytes, unit: str = "m") -> Drawing:
    """A DXF from its bytes: a binary DXF (a NUL byte at its start) is refused, saying so."""

    if b"\x00" in data[:64]:
        raise DxfError(say("dxf.binary"))
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")  # older DXF: the code page of the drawing
    return read_text(text, unit)


def read_dxf(path: str | Path, unit: str = "m") -> Drawing:
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise DxfError(say("file.cannot_read", name=Path(path).name, reason=exc.strerror or str(exc))) from exc
    return read_bytes(data, unit)


# ------------------------------------------------------------ contours (T12: RF-28, RF-29)

#: the default tolerance for joining ends, as a fraction of the diagonal of the drawing (the same
#: criterion as Simplify and Clean Up, decision 8 of the re-evaluation)
JOIN_TOL = 1e-4


@dataclass(frozen=True)
class Gap:
    """The two ends of the longest chain that did not close, and how far apart they are (RF-29)."""

    distance: float
    a: Point
    b: Point


@dataclass(frozen=True)
class Contours:
    """The closed contours of a drawing (none repeats its first point), the chains left open, the
    gap of the longest of those when nothing closed, and the tolerance used; and the layers of the
    pieces each contour and each chain is made of, in order of name (spec 006, decision 19)."""

    closed: tuple[tuple[Point, ...], ...]
    open: tuple[tuple[Point, ...], ...]
    gap: Gap | None
    tolerance: float
    closed_layers: tuple[tuple[str, ...], ...] = ()
    open_layers: tuple[tuple[str, ...], ...] = ()


def default_join_tolerance(drawing: Drawing) -> float:
    points = [p for piece in drawing.pieces for p in piece.points]
    if not points:
        return 0.0
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return JOIN_TOL * math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def _near(a: Point, b: Point, tol: float) -> bool:
    return math.hypot(a[0] - b[0], a[1] - b[1]) <= tol


def _length(points) -> float:
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def _join(a: list[Point], b: list[Point], tol: float) -> list[Point] | None:
    """The chain ``a`` joined with ``b`` at the ends that meet, or None."""

    if _near(a[-1], b[0], tol):
        return a + b[1:]
    if _near(a[-1], b[-1], tol):
        return a + b[-2::-1]
    if _near(a[0], b[-1], tol):
        return b + a[1:]
    if _near(a[0], b[0], tol):
        return b[::-1] + a[1:]
    return None


def contours(drawing: Drawing, tolerance: float | None = None) -> Contours:
    """RF-27–RF-29: the closed pieces, and the open ones joined at the ends that meet within
    ``tolerance`` (by default 1e-4 of the diagonal of the drawing) into closed contours, in the order
    of the drawing. When nothing closes, the gap of the longest chain left."""

    tol = default_join_tolerance(drawing) if tolerance is None else float(tolerance)
    closed: list[list[Point]] = []
    chains: list[list[Point]] = []
    # spec 006, decision 19 (R01-09, RF-6): the layers of each, joined with the pieces
    closed_layers: list[set[str]] = []
    chain_layers: list[set[str]] = []
    for piece in drawing.pieces:
        points = list(piece.points)
        if piece.closed:
            closed.append(points)
            closed_layers.append({piece.layer})
        else:
            chains.append(points)
            chain_layers.append({piece.layer})
    # spec 002, decision 37 (R01-35, RF-38): each chain takes the first one after it that meets its ends, until none
    # does; one before it never can again (the ends of a joined chain are ends that did not meet it). The ends near a
    # point come from a table of cells of the size of the tolerance, so that a drawing of thousands of lines does not
    # take minutes: comparing every pair again after each join grew with the cube of their number
    cell = tol if tol > 0.0 else 1.0
    ends: dict[tuple[int, int], set[int]] = {}

    def cell_of(point: Point) -> tuple[int, int]:
        return math.floor(point[0] / cell), math.floor(point[1] / cell)

    for i, chain in enumerate(chains):
        for end in (chain[0], chain[-1]):
            ends.setdefault(cell_of(end), set()).add(i)
    alive = [True] * len(chains)

    def take(j: int) -> None:
        alive[j] = False
        for end in (chains[j][0], chains[j][-1]):
            ends.get(cell_of(end), set()).discard(j)

    for i in range(len(chains)):
        if not alive[i]:
            continue
        take(i)
        while True:
            chain = chains[i]
            if len(chain) >= 4 and _near(chain[0], chain[-1], tol):
                closed.append(chain[:-1])
                closed_layers.append(chain_layers[i])
                break
            near: set[int] = set()
            for end in (chain[0], chain[-1]):
                column, row = cell_of(end)
                for c in (column - 1, column, column + 1):
                    for r in (row - 1, row, row + 1):
                        near |= ends.get((c, r), set())
            for j in sorted(near):
                joined = _join(chain, chains[j], tol) if j > i else None
                if joined is not None:
                    take(j)
                    chains[i] = joined
                    chain_layers[i] = chain_layers[i] | chain_layers[j]
                    break
            else:
                alive[i] = True  # left open
                break
    chain_layers = [layers for layers, left in zip(chain_layers, alive) if left]
    chains = [chain for chain, left in zip(chains, alive) if left]
    kept = [k for k, c in enumerate(closed) if len(c) >= 3]
    closed, closed_layers = [closed[k] for k in kept], [closed_layers[k] for k in kept]
    gap = None
    if not closed and chains:
        longest = max(chains, key=_length)
        a, b = longest[0], longest[-1]
        gap = Gap(math.hypot(b[0] - a[0], b[1] - a[1]), a, b)
    return Contours(tuple(tuple(c) for c in closed), tuple(tuple(c) for c in chains), gap, tol,
                    tuple(tuple(sorted(layers)) for layers in closed_layers),
                    tuple(tuple(sorted(layers)) for layers in chain_layers))


# ------------------------------------------------------------ what a layer says (spec 006, decision 19)

#: the words of a layer's name (without accents, capitals or separators) that say what it holds
LAYER_WORDS: dict[str, tuple[str, ...]] = {
    "ground": ("GROUND", "TERRENO", "TOPO"),
    "truncation": ("TRUNCA",),
    "section": ("SECTION", "SECCION", "EXCAVA", "OPENING", "TUNNEL", "TUNEL"),
}
#: what each target takes: closed contours, open polylines (spec 006, RF-30)
TARGET_TAKES: dict[str, tuple[bool, ...]] = {"section": (True,), "ground": (False,), "truncation": (True, False)}


def layer_target(name: str) -> str | None:
    """Spec 006, decision 19 (Revision 01, R01-09, RF-6): what a layer called ``name`` holds by its words — «section»,
    «ground» or «truncation» —, or None when it says none or more than one («GROUNDSURFACE» and «GROUND_SURFACE» are the
    ground, «EXCAVATIONS» and «SECTION» the section, «TRUNCATION_SURFACE» the truncation surface, «0» nothing)."""

    import unicodedata

    plain = unicodedata.normalize("NFKD", name or "")
    plain = "".join(c for c in plain if c.isascii() and c.isalnum()).upper()
    said = [target for target, words in LAYER_WORDS.items() if any(word in plain for word in words)]
    return said[0] if len(said) == 1 else None


def piece_targets(layers, closed: bool) -> set[str]:
    """The targets the ``layers`` of a closed contour or an open polyline say that can take it."""

    return {t for t in (layer_target(layer) for layer in layers) if t is not None and closed in TARGET_TAKES[t]}


def proposed_target(found: Contours) -> str | None:
    """The target the layers of the drawing propose: the one they say when they say only one, of the pieces that
    target takes; None when they say none or several (a drawing with the section and the ground)."""

    said: set[str] = set()
    for layers in found.closed_layers:
        said |= piece_targets(layers, True)
    for layers in found.open_layers:
        said |= piece_targets(layers, False)
    return next(iter(said)) if len(said) == 1 else None


# ------------------------------------------------------------ writing (T12: RF-30)


def _group(code: int, value) -> str:
    return f"{code:>3}\n{value}\n"


def write_dxf(layers: Mapping[str, tuple[Point, ...]], open_layers: Collection[str] = ()) -> str:
    """A DXF R12 (AC1009) in text form with each polygon of ``layers`` as a closed 2D ``POLYLINE``
    in its layer, in metres (``$INSUNITS`` 6), but those of ``open_layers``, open (the surfaces of spec
    006). Coordinates with all the figures of a float, so a file read back gives the same vertices."""

    out = [_group(0, "SECTION"), _group(2, "HEADER"), _group(9, "$ACADVER"), _group(1, "AC1009"),
           _group(9, "$INSUNITS"), _group(70, 6), _group(0, "ENDSEC"),
           _group(0, "SECTION"), _group(2, "TABLES"),
           _group(0, "TABLE"), _group(2, "LTYPE"), _group(70, 1),
           _group(0, "LTYPE"), _group(2, "CONTINUOUS"), _group(70, 0), _group(3, "Solid line"), _group(72, 65),
           _group(73, 0), _group(40, 0.0), _group(0, "ENDTAB"),
           _group(0, "TABLE"), _group(2, "LAYER"), _group(70, len(layers))]
    for name in layers:
        out += [_group(0, "LAYER"), _group(2, name), _group(70, 0), _group(62, 7), _group(6, "CONTINUOUS")]
    out += [_group(0, "ENDTAB"), _group(0, "ENDSEC"), _group(0, "SECTION"), _group(2, "ENTITIES")]
    for name, points in layers.items():
        out += [_group(0, "POLYLINE"), _group(8, name), _group(66, 1), _group(10, 0.0), _group(20, 0.0),
                _group(30, 0.0), _group(70, 0 if name in open_layers else 1)]
        for x, y in points:
            out += [_group(0, "VERTEX"), _group(8, name), _group(10, repr(float(x))), _group(20, repr(float(y))),
                    _group(30, 0.0)]
        out += [_group(0, "SEQEND"), _group(8, name)]
    out += [_group(0, "ENDSEC"), _group(0, "EOF")]
    return "".join(out)


def save_dxf(path: str | Path, layers: Mapping[str, tuple[Point, ...]], open_layers: Collection[str] = ()) -> None:
    """Write :func:`write_dxf` to ``path`` atomically (as the project file, spec 001 RF-10)."""

    from ogr_infrablock.core.project.fileformat import write_file

    write_file(Path(path), write_dxf(layers, open_layers).encode("ascii"))
