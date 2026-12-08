# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Circles and the section templates (spec 002, RF-8, RF-31, RF-32; plan, «Plantillas en el núcleo»).

A circle, and the arc of a template, is the polygon inscribed in it, with its vertices on the
circle; a full circle is cut into n equal segments and an arc of sweep θ into ⌈n·θ/2π⌉ of them
(the same density). The three templates have one arc each:

- **circular**: centre (x₀, y₀), radius R;
- **horseshoe**: an arc of centre (x₀, y₀) and radius R closed by a horizontal floor at a depth h
  below the centre (0 < h < R), so the floor is 2·√(R² − h²) wide;
- **D-shaped** («baúl»): a half circle of centre (x₀, y₀) and radius B/2 on vertical walls of height H
  and a floor of width B.

A new project opens the circular template with its defaults (the owner's decision of 2026-12-08).
"""

from __future__ import annotations

import math
from typing import Any

from ogr_infrablock.core.messages import FieldError, Said, say
from ogr_infrablock.core.section.model import Point, Section, section_of

#: the segments of a full circle and the approximate segment length of a new circle (the reference
#: program's: 40 and 0.1 m; spec 002, RF-8)
CIRCLE_SEGMENTS = 40
SEGMENT_LENGTH = 0.1
#: no circle has fewer segments (the owner's decision of 2026-12-08)
MIN_SEGMENTS = 8
#: the templates, in the order of the dialog
KINDS = ("circular", "horseshoe", "d_shaped")
#: what the dialog starts with (RF-32)
DEFAULTS: dict[str, Any] = {"centre": (0.0, 0.0), "radius": 5.0, "depth": 3.0, "width": 10.0, "wall": 4.0,
                            "segments": CIRCLE_SEGMENTS}


def circle_segments(radius: float, segments: int | None = None, length: float | None = None) -> tuple[int, Said | None]:
    """The segments of a circle of ``radius``: those asked, or as many as give segments of about
    ``length`` (⌈2πR / length⌉); never fewer than :data:`MIN_SEGMENTS`, and then a note says so."""

    if segments is None:
        n = math.ceil(2.0 * math.pi * radius / length - 1e-9)
    else:
        n = int(segments)
    if n < MIN_SEGMENTS:
        return MIN_SEGMENTS, say("section.circle_min", minimum=MIN_SEGMENTS)
    return n, None


def arc_segments(sweep: float, segments: int) -> int:
    """The segments of an arc of ``sweep`` radians at the density of a circle of ``segments``."""

    return max(1, math.ceil(segments * abs(sweep) / (2.0 * math.pi) - 1e-9))


def arc_points(centre: Point, radius: float, start: float, sweep: float, count: int) -> list[Point]:
    """The ``count`` + 1 vertices of an arc from the angle ``start`` turning ``sweep`` (radians,
    positive anticlockwise), both ends included."""

    cx, cy = centre
    return [(cx + radius * math.cos(start + sweep * k / count), cy + radius * math.sin(start + sweep * k / count))
            for k in range(count + 1)]


def circle(centre: Point, radius: float, segments: int) -> list[Point]:
    """The vertices of a circle cut into ``segments``, anticlockwise from the angle 0."""

    return arc_points(centre, radius, 0.0, 2.0 * math.pi, segments)[:-1]


def _positive(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise FieldError("field.positive", name)
    return float(value)


def template(kind: str, centre: Point | None = None, radius: float | None = None, depth: float | None = None,
             width: float | None = None, wall: float | None = None, segments: int | None = None) -> Section:
    """The section of the template ``kind`` (:data:`KINDS`) with its dimensions; what is not given
    takes :data:`DEFAULTS`. A dimension that is not possible raises :class:`FieldError` named after
    it (``radius``, ``depth``…)."""

    if kind not in KINDS:
        raise FieldError("field.choice", "kind", found=kind, allowed=", ".join(KINDS))
    d = DEFAULTS
    x0, y0 = centre if centre is not None else d["centre"]
    n = int(_positive(segments if segments is not None else d["segments"], "segments"))
    if n < MIN_SEGMENTS:
        raise FieldError("field.at_least", "segments", minimum=MIN_SEGMENTS)
    if kind == "circular":
        r = _positive(radius if radius is not None else d["radius"], "radius")
        return section_of(circle((x0, y0), r, n))
    if kind == "horseshoe":
        r = _positive(radius if radius is not None else d["radius"], "radius")
        h = depth if depth is not None else d["depth"]
        if isinstance(h, bool) or not isinstance(h, (int, float)) or not 0.0 < h < r:
            raise FieldError("section.depth", "depth")
        start = -math.asin(h / r)                    # the right end of the floor
        sweep = math.pi + 2.0 * math.asin(h / r)     # anticlockwise, over the top, to the left end
        return section_of(arc_points((x0, y0), r, start, sweep, arc_segments(sweep, n)))
    b = _positive(width if width is not None else d["width"], "width")
    w = _positive(wall if wall is not None else d["wall"], "wall")
    vault = arc_points((x0, y0), b / 2.0, 0.0, math.pi, arc_segments(math.pi, n))
    return section_of(vault + [(x0 - b / 2.0, y0 - w), (x0 + b / 2.0, y0 - w)])


def default_section() -> Section:
    """The section of a new project: the circular template with its defaults (RF-32)."""

    return template("circular")


# ------------------------------------------------------------ arcs while drawing (T5: RF-9)

#: the segments of a new arc (spec 002, decision 6 of the re-evaluation)
ARC_SEGMENTS = 10


def _count(arc_length: float, segments: int | None, length: float | None) -> int:
    if segments is not None:
        return max(1, int(segments))
    return max(1, math.ceil(arc_length / length - 1e-9))


def _sweep_from(start: Point, centre: Point, radius: float, sweep: float, end: Point | None,
                segments: int | None, length: float | None) -> list[Point]:
    """The vertices after ``start`` of the arc about ``centre``; the last is ``end`` exactly when
    given (the point the user gave, not one computed again)."""

    begin = math.atan2(start[1] - centre[1], start[0] - centre[0])
    count = _count(radius * abs(sweep), segments, length)
    points = arc_points(centre, radius, begin, sweep, count)[1:]
    if end is not None:
        points[-1] = (float(end[0]), float(end[1]))
    return points


def arc_three_points(start: Point, through: Point, end: Point, segments: int | None = None,
                     length: float | None = None) -> list[Point]:
    """The arc from ``start`` (the last vertex) through ``through`` to ``end``: the circle through
    the three points (its circumcentre) and the sense that passes the second. Three points on a line
    raise :class:`FieldError` (``through``)."""

    (ax, ay), (bx, by), (cx, cy) = start, through, end
    # the circumcentre, relative to the start (Cramer's rule)
    bx_, by_, cx_, cy_ = bx - ax, by - ay, cx - ax, cy - ay
    det = 2.0 * (bx_ * cy_ - by_ * cx_)
    scale = max(math.hypot(bx_, by_), math.hypot(cx_, cy_)) ** 2
    if abs(det) <= 1e-12 * scale:
        raise FieldError("section.arc_line", "through")
    ux = (cy_ * (bx_ * bx_ + by_ * by_) - by_ * (cx_ * cx_ + cy_ * cy_)) / det
    uy = (bx_ * (cx_ * cx_ + cy_ * cy_) - cx_ * (bx_ * bx_ + by_ * by_)) / det
    centre = (ax + ux, ay + uy)
    radius = math.hypot(ux, uy)
    a0 = math.atan2(ay - centre[1], ax - centre[0])
    a2 = math.atan2(cy - centre[1], cx - centre[0])
    if det > 0:  # the second point to the left of start → end: anticlockwise
        sweep = (a2 - a0) % (2.0 * math.pi)
    else:
        sweep = -((a0 - a2) % (2.0 * math.pi))
    return _sweep_from(start, centre, radius, sweep, end, segments, length)


def arc_centre_angle(start: Point, centre: Point, angle: float, segments: int | None = None,
                     length: float | None = None) -> list[Point]:
    """The arc from ``start`` about ``centre`` turning ``angle`` degrees, anticlockwise when
    positive. A centre on the start raises :class:`FieldError` (``centre``)."""

    radius = math.hypot(start[0] - centre[0], start[1] - centre[1])
    if radius == 0.0:
        raise FieldError("section.arc_centre", "centre")
    return _sweep_from(start, centre, radius, math.radians(angle), None, segments, length)


def arc_end_radius(start: Point, end: Point, radius: float, segments: int | None = None,
                   length: float | None = None) -> list[Point]:
    """The minor arc from ``start`` to ``end`` of radius |``radius``|, anticlockwise when it is
    positive and clockwise when negative (the convention of CAD). A radius shorter than half the
    chord raises :class:`FieldError` (``radius``)."""

    dx, dy = end[0] - start[0], end[1] - start[1]
    chord = math.hypot(dx, dy)
    r = abs(radius)
    if chord == 0.0 or r < chord / 2.0:
        raise FieldError("section.arc_radius", "radius")
    rise = math.sqrt(max(r * r - chord * chord / 4.0, 0.0))
    # the centre to the left of start → end for an anticlockwise arc, to the right for a clockwise one
    nx, ny = (-dy / chord, dx / chord) if radius > 0 else (dy / chord, -dx / chord)
    centre = (start[0] + dx / 2.0 + nx * rise, start[1] + dy / 2.0 + ny * rise)
    sweep = 2.0 * math.asin(min(1.0, chord / (2.0 * r)))
    return _sweep_from(start, centre, r, sweep if radius > 0 else -sweep, end, segments, length)
