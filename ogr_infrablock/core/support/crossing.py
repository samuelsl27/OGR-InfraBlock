# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Why a bolt put in does not act, read in the section (spec 009, decision 37: R01-08 of the Revision 01, RF-8).

A bolt acts on a wedge when it enters it by its face on the excavation and leaves it with some anchorage (spec 009,
RF-21, RF-22): the result «bolts» lists those that do. When none of a bolt (or of the bolts of a pattern) acts, the
window says why, as the designer shows it: the projection of the bolt on the section

- crosses the region of a perimeter wedge (its pieces once cut, spec 006) and leaves it: in 3D it does not, because the
  wedge does not reach the place of the bolt along the axis (the help of the reference program: the wedge does not fill
  the tunnel; Tutorial 06 of the Revision 01);
- enters it and ends inside: it has no anchorage (RF-22);
- does not touch any.

A bolt of an end inside the face of a wedge of its end that does not act is said as such (it is too short for the
wedge there, or points out of it). No Qt here. Lengths in metres, local axes of spec 003.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ogr_infrablock.core.support import layout

#: the sources of the bolts of the result «bolts» for each kind of item of the support (spec 009, RF-25)
SOURCES = {"patterns": "pattern", "spot_bolts": "spot", "end_patterns": "end_pattern", "end_spot_bolts": "end_spot"}
#: the kinds of item that are bolts
BOLT_KINDS = tuple(SOURCES)
#: a part of the projection of a bolt shorter than this fraction of the size of the section is not «inside»
INSIDE_TOL = 1e-7


@dataclass
class Crossing:
    """What the bolts of one item do: the wedges they ``act`` on (the result), those whose region their projection
    crosses and leaves (``through``), those it enters and ends inside (``ends_inside``), and those of an end whose face
    holds one of them (``face``); each a sorted list of numbers of wedges."""

    acts: list = field(default_factory=list)
    through: list = field(default_factory=list)
    ends_inside: list = field(default_factory=list)
    face: list = field(default_factory=list)

    @property
    def case(self) -> str:
        """``acts``, ``through``, ``ends_inside``, ``face`` or ``none``: the first that holds, in this order."""

        for name in ("acts", "through", "ends_inside", "face"):
            if getattr(self, name):
                return name
        return "none"


def _inside(point, polygon: np.ndarray) -> bool:
    return bool(layout.inside_section(polygon, np.asarray(point, dtype=float).reshape(1, 2))[0])


def _segment_in_polygon(head, end, polygon: np.ndarray, tol: float) -> tuple[bool, bool]:
    """(enters, ends inside): whether the segment from ``head`` to ``end`` has a part of more than ``tol`` inside
    ``polygon``, and whether its end is inside."""

    head, end = np.asarray(head, dtype=float), np.asarray(end, dtype=float)
    step = end - head
    size = float(np.linalg.norm(step))
    if size <= tol:
        return False, False
    a = polygon
    b = np.roll(polygon, -1, axis=0)
    params = [0.0, 1.0]
    for p, q in zip(a, b):
        e = q - p
        denominator = step[0] * e[1] - step[1] * e[0]
        if abs(denominator) < 1e-300:
            continue
        rhs = p - head
        t = (rhs[0] * e[1] - rhs[1] * e[0]) / denominator
        u = (rhs[0] * step[1] - rhs[1] * step[0]) / denominator
        if -1e-12 <= u <= 1.0 + 1e-12 and 0.0 < t < 1.0:
            params.append(float(t))
    params.sort()
    enters = False
    for t0, t1 in zip(params[:-1], params[1:]):
        if (t1 - t0) * size > tol and _inside(head + 0.5 * (t0 + t1) * step, polygon):
            enters = True
            break
    ends = enters and _inside(end - step * (tol / size), polygon)
    return enters, ends


def _regions(data: dict | None, kind: str, ends: tuple[str, ...] = ()) -> list[tuple[int, list[np.ndarray]]]:
    """The valid wedges of ``kind`` (of ``ends`` for an end) with their regions in the section: the pieces of a cut
    perimeter wedge, else its outline (spec 006, RF-3); the face of an end wedge."""

    out = []
    for wedge in (data or {}).get("wedges", []):
        if wedge["kind"] != kind or not wedge.get("valid"):
            continue
        if kind == "end" and wedge.get("end") not in ends:
            continue
        pieces = [np.asarray(p["points"], dtype=float) for p in wedge.get("pieces") or [] if len(p["points"]) >= 3]
        polygons = pieces or [np.asarray(wedge["outline"], dtype=float)]
        out.append((int(wedge["number"]), [p for p in polygons if len(p) >= 3]))
    return out


def crossing(project, data: dict | None, kind: str, index: int) -> Crossing:
    """RF-8: what the bolts of item ``index`` (from 0) of ``kind`` of the support of ``project`` do with the wedges of
    the result «wedges» ``data`` (of the model in use)."""

    support = project.section("support")
    section = project.section("section")
    item = support.items(kind)[index]
    source = SOURCES[kind]
    out = Crossing()
    out.acts = sorted({int(b["wedge"]) for b in (data or {}).get("bolts", [])
                       if b["source"] == source and int(b["item"]) == index})
    if section is None or out.acts:
        return out  # one that acts needs no reason (and a pattern of hundreds of bolts is not read for nothing)
    size = float(np.ptp(np.asarray(section.vertices, dtype=float), axis=0).max()) or 1.0
    tol = INSIDE_TOL * size
    through, inside, face = set(), set(), set()
    if kind in ("patterns", "spot_bolts"):
        contour = layout.Contour(section.vertices)
        positions = (layout.pattern_positions(contour, item) if kind == "patterns"
                     else [layout.spot_position(contour, item)])
        regions = _regions(data, "perimeter")
        for position in positions:
            head = np.asarray(position.xy, dtype=float)
            end = head + item.length * np.asarray(position.direction[:2], dtype=float)
            for number, polygons in regions:
                for polygon in polygons:
                    enters, ends = _segment_in_polygon(head, end, polygon, tol)
                    if enters:
                        (inside if ends else through).add(number)
                        break
        out.through = sorted(through - set(out.acts))
        out.ends_inside = sorted(inside - through - set(out.acts))
        return out
    if kind == "end_patterns":
        ends = layout.pattern_ends(item)
        points = [xy for _, _, xy in layout.end_grid(section.vertices, item)]
    else:
        ends = (item.end,)
        points = [layout.end_spot_point(item)]
    for number, polygons in _regions(data, "end", ends):
        if any(_inside(p, polygon) for p in points for polygon in polygons):
            face.add(number)
    out.face = sorted(face - set(out.acts))
    return out


__all__ = ["BOLT_KINDS", "Crossing", "SOURCES", "crossing"]
