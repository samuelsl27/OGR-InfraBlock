# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where the bolts of a dialog point, with the values typed (spec 009, RF-34; decision 41).

The dialog of a bolt draws its bolts before it is accepted. What it draws comes from here, with the functions the
calculation uses (:mod:`ogr_infrablock.core.support.layout`), so the drawing is what will be computed. Without Qt.

While a pattern or a bolt is being added, its points are picked after OK: the drawing then puts a pattern around the
whole boundary from its top (the crown) and a spot bolt at the top, and a drilling point or the point of an end grid at
the centre of the section, and says so (``assumed``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Sequence

import numpy as np

from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.model import EndPattern, EndSpotBolt, Pattern, SpotBolt

#: the most bolts a drawing shows: more are thinned to a subset of the same pattern or grid
MOST = 240


@dataclass(frozen=True)
class PreviewBolt:
    """A bolt drawn: its ``head`` (local x, y) on the boundary or the face, its unit ``direction`` (local x, y, z), its
    ``length`` and, at an end, which ``end``."""

    head: tuple[float, float]
    direction: tuple[float, float, float]
    length: float
    end: str | None = None


@dataclass(frozen=True)
class Preview:
    """What a dialog of a bolt draws.

    ``kind``: «perimeter» or «end»; ``section``: its vertices; ``bolts``: every bolt drawn; ``reference``: the bolts
    drawn out of the section (one on the perimeter, one per end at the ends); ``rock``: on the perimeter, the outward
    normal of the boundary at the head of the reference bolt (towards the rock); ``assumed``: what the drawing puts
    where a point is still to be picked («crown», «drilling», «centre», or several joined by «+»; empty when every
    point is given); ``thinned``: whether only part of a pattern or grid is drawn."""

    kind: str
    section: tuple[tuple[float, float], ...]
    bolts: tuple[PreviewBolt, ...]
    reference: tuple[PreviewBolt, ...]
    rock: tuple[float, float] | None = None
    assumed: str = ""
    thinned: bool = False


def _vertices(section: Sequence[Sequence[float]]) -> tuple[tuple[float, float], ...]:
    return tuple((float(x), float(y)) for x, y in section)


def crown(contour: layout.Contour) -> tuple[float, float]:
    """The top of the boundary: the point of it above the middle of its highest vertices."""

    points = contour.points
    top = float(points[:, 1].max())
    highest = points[np.abs(points[:, 1] - top) <= contour.tol]
    return contour.nearest((float(highest[:, 0].mean()), top))


def centre(section: Sequence[Sequence[float]]) -> tuple[float, float]:
    """The centroid of the area of the section (its mean vertex if it has none)."""

    p = np.asarray(section, dtype=float)
    q = np.roll(p, -1, axis=0)
    cross = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]
    area = cross.sum() / 2.0
    if abs(area) < 1e-12:
        return float(p[:, 0].mean()), float(p[:, 1].mean())
    x = ((p[:, 0] + q[:, 0]) * cross).sum() / (6.0 * area)
    y = ((p[:, 1] + q[:, 1]) * cross).sum() / (6.0 * area)
    return float(x), float(y)


def _bolt(position: layout.Position, length: float) -> PreviewBolt:
    return PreviewBolt(tuple(position.xy), tuple(position.direction), float(length))


def perimeter_preview(section: Sequence[Sequence[float]], item: Pattern | SpotBolt, placed: bool) -> Preview:
    """RF-34: the bolts of a pattern or a spot bolt of the perimeter. ``placed``: whether its points are given (a
    dialog that edits); else the pattern goes around the whole boundary from the crown, the spot bolt is at the crown
    and a drilling point at the centre of the section."""

    contour = layout.Contour(section)
    assumed = []
    if isinstance(item, Pattern):
        if not placed:
            top = crown(contour)
            item = replace(item, start=top, end=top)
            assumed.append("crown")
            if item.orientation.kind == "drilling_point":
                item = replace(item, orientation=replace(item.orientation, point=centre(section)))
                assumed.append("drilling")
        thinned = False
        s0, length = contour.span(item.start, item.end)
        count = length / item.in_plane_spacing
        if count > MOST:  # every k-th bolt of the same pattern
            item = replace(item, in_plane_spacing=item.in_plane_spacing * math.ceil(count / MOST))
            thinned = True
        positions = layout.pattern_positions(contour, item)
        bolts = tuple(_bolt(p, item.length) for p in positions)
    else:
        if not placed:
            item = replace(item, point=crown(contour))
            assumed.append("crown")
        thinned = False
        positions = [layout.spot_position(contour, item)]
        bolts = (_bolt(positions[0], item.length),)
    normal = contour.normal(positions[0].segment)
    return Preview("perimeter", _vertices(section), bolts, (bolts[0],), (float(normal[0]), float(normal[1])),
                   "+".join(assumed), thinned)


def end_preview(section: Sequence[Sequence[float]], item: EndPattern | EndSpotBolt, placed: bool) -> Preview:
    """RF-34: the bolts of a pattern or a spot bolt of the ends. ``placed``: whether its point is given; else it is at
    the centre of the section. A pattern on both ends draws its bolts at both; the reference bolt of each end is the
    one of its grid nearest the point of the pattern."""

    assumed = ""
    if not placed:
        item = replace(item, point=centre(section))
        assumed = "centre"
    thinned = False
    if isinstance(item, EndPattern):
        ends = layout.pattern_ends(item)
        polygon = np.asarray(section, dtype=float)
        extent = polygon.max(axis=0) - polygon.min(axis=0)
        count = (extent[0] / item.horizontal_spacing + 1.0) * (extent[1] / item.vertical_spacing + 1.0)
        if count > MOST:  # every k-th row and column of the same grid
            k = math.ceil(math.sqrt(count / MOST))
            item = replace(item, horizontal_spacing=item.horizontal_spacing * k,
                           vertical_spacing=item.vertical_spacing * k)
            thinned = True
        heads = [xy for _, _, xy in layout.end_grid(section, item)] or [tuple(map(float, item.point))]
    else:
        ends = (item.end,)
        heads = [tuple(map(float, item.point))]
    nearest = min(heads, key=lambda xy: math.dist(xy, item.point))
    bolts, reference = [], []
    for end in ends:
        direction = tuple(map(float, layout.end_direction(item.orientation, end)))
        for xy in heads:
            bolt = PreviewBolt(tuple(map(float, xy)), direction, float(item.length), end)
            bolts.append(bolt)
            if xy == nearest:
                reference.append(bolt)
    return Preview("end", _vertices(section), tuple(bolts), tuple(reference), None, assumed, thinned)
