# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the two support designers draw over the section (spec 009, RF-1, RF-2, RF-11, RF-19, RF-27, RF-28; plan,
«Diseñadores como modos de la vista de la sección»).

A :class:`Scene` is made from the project and the result «wedges» (:func:`build_scene`) and painted by the view of
the section (:func:`paint_scene`); it never edits anything. In the perimeter designer: the outline of each valid
perimeter wedge in its colour with its number by its apex (B4: the colours of the panel), the bolts of the patterns
and the spot bolts (those that cross a wedge, all or none: RF-27) in the colour of their property, the shotcrete
layers as strips inside the contour in the colour of theirs, and the pressures as arrows out of it with their value.
In the end designer: the face of the end wedge shown (near, far or both), the bolts of the ends as points and a
legend of the shotcrete and the pressure of the ends (the reference program draws them so, its help, «End Support
Designer View»). What a command picks is drawn in the accent colour of the theme and what is chosen dashed.

Spec 010: a scaled wedge is numbered «8s» (RF-8) and a wedge a filter excludes is drawn grey and dashed with its
number (RF-14); :func:`wedge_at` says which wedge is under a point, for the menu of a wedge (RF-10).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPainterPath, QPen, QPolygonF

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.support import layout
from ogr_infrablock.gui.wedge_colours import shown_colour, wedge_colour
from ogr_infrablock.gui.wedge_fields import wedge_number

#: RF-27: which bolts a designer draws
VISIBILITY = ("crossing", "all", "none")
#: the room between the contour and a shotcrete strip, and the width of a strip, in pixels
STRIP_PX = 5.0
#: the distance between two arrows of a pressure, and their length, in pixels
ARROW_EVERY_PX = 28.0
ARROW_PX = 16.0


@dataclass
class Scene:
    """What a designer draws (world coordinates, metres)."""

    mode: str
    wedges: list = field(default_factory=list)  # (number, colour, outline points, label point)
    bolts: list = field(default_factory=list)  # (kind, item, head, end, colour, crossing, position)
    points: list = field(default_factory=list)  # (kind, item, xy, colour, crossing, position)
    layers: list = field(default_factory=list)  # (item, path, colour, rank)
    pressures: list = field(default_factory=list)  # (item, path, text, active)
    legend: list = field(default_factory=list)  # (colour or None, text)
    selected: set = field(default_factory=set)  # {(kind, item)}
    preview: dict | None = None  # {"bolts": [(head, end)], "path": [...], "points": [...]}
    marks: list = field(default_factory=list)  # paths marked as an error (RF-19)
    numbers: dict = field(default_factory=dict)  # spec 010: number → what is written («8s»)
    filtered: list = field(default_factory=list)  # spec 010: (number, outline points, label point), grey
    point_size: float = 1.0  # spec 011, RF-19: the size of the bolts of the end support designer (1 = 100 %)
    #: spec 009, decision 38 (R01-08, RF-9): number → the pieces of a wedge cut by the surfaces (drawn instead of its
    #: outline, as the 3D views draw its solid)
    cut: dict = field(default_factory=dict)

    def extent(self) -> list:
        out = []
        for _, _, points, label in self.wedges:
            out += list(points) + [label]
        for bolt in self.bolts:
            out += [bolt[2], bolt[3]]
        return out

    def outlines(self, number: int, points) -> list:
        """Decision 38: the polygons drawn of wedge ``number``: its pieces once cut, else its ``points``."""

        return self.cut.get(number) or [points]


def _crossing(data: dict | None) -> set:
    """(kind, item, position) of the bolts that act on some wedge (RF-27, decision 28)."""

    kinds = {"pattern": "patterns", "spot": "spot_bolts", "end_pattern": "end_patterns", "end_spot": "end_spot_bolts"}
    return {(kinds[b["source"]], b["item"], b["position"]) for b in (data or {}).get("bolts", [])}


def build_scene(project, data: dict | None, mode: str, ends: tuple[str, ...] = ("near",), visibility: str = "crossing",
                only_pattern: int | None = None, selected=(), write: Callable[[float], str] = str,
                drawn: Callable[[dict], bool] | None = None) -> Scene | None:
    """The scene of ``mode`` (``perimeter`` or ``end``) for ``project`` and its result «wedges» ``data``; ``ends``
    the end wedges shown; ``only_pattern``, the pattern being edited with «Hide other patterns»; ``write`` writes a
    pressure with its unit; ``drawn``, whether a perimeter wedge is drawn (decision 57 of spec 011, R01-07: the
    «Wedge Visibility» of the 3D views; None, every one). ``visibility`` is that of the designers (decision 36 of
    spec 009, R01-08: every bolt by default, those that do not act drawn faint)."""

    section = project.section("section")
    if mode == "section" or section is None:
        return None
    support = project.section("support")
    scene = Scene(mode, selected=set(selected))
    crossing = _crossing(data)
    colours = {p.key: p.colour for p in support.bolt_properties}
    shotcretes = {p.key: p for p in support.shotcrete_properties}
    shown = visibility != "none"
    wedges = (data or {}).get("wedges", [])
    if mode == "perimeter":
        contour = layout.Contour(section.vertices)
        for wedge in wedges:
            if wedge["kind"] == "perimeter" and (wedge["valid"] or _filtered(wedge)) and (drawn is None or drawn(wedge)):
                outline, label = [tuple(p) for p in wedge["outline"]], tuple(wedge["apex"][:2])
                scene.numbers[wedge["number"]] = wedge_number(wedge)
                pieces = [[tuple(p) for p in piece["points"]] for piece in wedge.get("pieces") or []
                          if len(piece["points"]) >= 3]
                if pieces:  # decision 38 (R01-08, RF-9): the wedge as the surfaces cut it, as in 3D
                    scene.cut[wedge["number"]] = pieces
                    # its number by the point of the cut wedge nearest its apex (the apex may have been cut away)
                    label = min((p for piece in pieces for p in piece), key=lambda p: math.dist(p, label))
                if wedge["valid"]:
                    scene.wedges.append((wedge["number"], wedge_colour(wedge["number"]), outline, label))
                else:
                    scene.filtered.append((wedge["number"], outline, label))
        for item, pattern in enumerate(support.patterns):
            if only_pattern is not None and item != only_pattern:
                continue
            for p in layout.pattern_positions(contour, pattern):
                _add_bolt(scene, "patterns", item, p.index, p.xy, p.direction, pattern.length,
                          colours.get(pattern.property, "#000000"), crossing, visibility, shown)
        for item, bolt in enumerate(support.spot_bolts):
            if only_pattern is not None:
                continue
            p = layout.spot_position(contour, bolt)
            _add_bolt(scene, "spot_bolts", item, 0, p.xy, p.direction, bolt.length,
                      colours.get(bolt.property, "#000000"), crossing, visibility, shown)
        for rank, layer in enumerate(support.shotcrete_layers):
            path = contour.path(*layout.stretch_of(contour, layer))
            prop = shotcretes.get(layer.property)
            scene.layers.append((rank, path, prop.colour if prop else "#888888", rank))
        for item, pressure in enumerate(support.pressures):
            path = contour.path(*layout.stretch_of(contour, pressure))
            text = write(pressure.magnitude) + " " + (tr("active") if pressure.active else tr("passive"))
            scene.pressures.append((item, path, text, pressure.active))
    else:
        for wedge in wedges:
            if wedge["kind"] == "end" and (wedge["valid"] or _filtered(wedge)) and wedge.get("end") in ends:
                outline = [tuple(p) for p in wedge["outline"]]
                centre = tuple(np.mean(np.array(outline), axis=0))
                scene.numbers[wedge["number"]] = wedge_number(wedge)
                if wedge["valid"]:
                    scene.wedges.append((wedge["number"], wedge_colour(wedge["number"]), outline, centre))
                else:
                    scene.filtered.append((wedge["number"], outline, centre))
        for item, pattern in enumerate(support.end_patterns):
            if not set(layout.pattern_ends(pattern)) & set(ends):
                continue
            for number, (_, _, xy) in enumerate(layout.end_grid(section.vertices, pattern)):
                hit = ("end_patterns", item, number) in crossing
                if shown and (visibility == "all" or hit):
                    scene.points.append(("end_patterns", item, xy, colours.get(pattern.property, "#000000"), hit,
                                         number))
        for item, bolt in enumerate(support.end_spot_bolts):
            if bolt.end in ends and shown:
                hit = ("end_spot_bolts", item, 0) in crossing
                if visibility == "all" or hit:
                    scene.points.append(("end_spot_bolts", item, tuple(bolt.point),
                                         colours.get(bolt.property, "#000000"), hit, 0))
        for key in support.end_shotcrete:
            prop = shotcretes.get(key)
            if prop is not None:
                scene.legend.append((prop.colour, tr("Shotcrete: {name}").format(name=prop.name)))
        pressure = support.end_pressure
        if pressure.applied:
            scene.legend.append((None, tr("Pressure: {value}").format(
                value=write(pressure.magnitude) + " " + (tr("active") if pressure.active else tr("passive")))))
    return scene


def _add_bolt(scene: Scene, kind, item, position, xy, direction, length, colour, crossing, visibility, shown):
    hit = (kind, item, position) in crossing
    if not shown or (visibility == "crossing" and not hit):
        return
    end = (xy[0] + length * direction[0], xy[1] + length * direction[1])
    scene.bolts.append((kind, item, tuple(xy), end, colour, hit, position))


# ------------------------------------------------------------ choosing what is under a click (RF-28)


def _filtered(wedge: dict) -> bool:
    """Spec 010, RF-14: a wedge a filter excludes (drawn grey: the others not valid are not drawn)."""

    reason = wedge.get("reason") or {}
    return str(reason.get("code", "")).startswith("wedge.filtered")


def _inside(point, polygon) -> bool:
    """Whether ``point`` is inside ``polygon`` (even-odd rule)."""

    x, y = point
    inside = False
    n = len(polygon)
    for i in range(n):
        (x0, y0), (x1, y1) = polygon[i], polygon[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def wedge_at(scene: Scene | None, x: float, y: float) -> int | None:
    """Spec 010, RF-10: the number of the wedge drawn under (x, y), the smallest if several overlap; None if none."""

    if scene is None:
        return None
    found = []
    for number, points in [(n, p) for n, _, p, _ in scene.wedges] + [(n, p) for n, p, _ in scene.filtered]:
        polygons = scene.outlines(number, points)  # decision 38: a cut wedge by its pieces
        inside = [abs(_area(polygon)) for polygon in polygons if _inside((x, y), polygon)]
        if inside:
            found.append((sum(abs(_area(polygon)) for polygon in polygons), number))
    return min(found)[1] if found else None


def _area(points) -> float:
    n = len(points)
    return 0.5 * sum(points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1] for i in range(n))


def _to_segment(p, a, b) -> float:
    p, a, b = (np.asarray(v, dtype=float) for v in (p, a, b))
    step = b - a
    squared = float(step @ step)
    t = 0.0 if squared == 0.0 else min(1.0, max(0.0, float((p - a) @ step) / squared))
    return float(np.linalg.norm(a + t * step - p))


def hit(scene: Scene | None, x: float, y: float, tolerance: float):
    """The item (kind, index) under (x, y), within ``tolerance`` metres, the nearest; None if there is none."""

    found = hit_bolt(scene, x, y, tolerance)
    return None if found is None else found[:2]


def hit_bolt(scene: Scene | None, x: float, y: float, tolerance: float):
    """As :func:`hit`, with the position in its pattern of a bolt (None for a layer or a pressure): (kind, index,
    position) — decision 39 of spec 009 (R01-08, RF-6): the data tip of that bolt."""

    if scene is None:
        return None
    best = None
    point = (x, y)

    def take(distance, key):
        nonlocal best
        if distance <= tolerance and (best is None or distance < best[0]):
            best = (distance, key)

    for kind, item, head, end, _, _, position in scene.bolts:
        take(_to_segment(point, head, end), (kind, item, position))
    for kind, item, xy, _, _, position in scene.points:
        take(math.dist(point, xy), (kind, item, position))
    for item, path, _, _ in scene.layers:
        for a, b in zip(path[:-1], path[1:]):
            take(_to_segment(point, a, b), ("shotcrete_layers", item, None))
    for item, path, _, _ in scene.pressures:
        for a, b in zip(path[:-1], path[1:]):
            take(_to_segment(point, a, b) + 1e-9, ("pressures", item, None))
    return None if best is None else best[1]


# ------------------------------------------------------------ painting


def _offset_path(view, path, pixels: float) -> list[QPointF]:
    """The screen points of ``path`` moved ``pixels`` to its left (inside an anticlockwise contour)."""

    out = []
    screen = [view.to_screen(*p) for p in path]
    for k, (a, b) in enumerate(zip(screen[:-1], screen[1:])):
        dx, dy = b.x() - a.x(), b.y() - a.y()
        size = math.hypot(dx, dy) or 1.0
        # on the screen y points down: the left of the direction is (dy, −dx)
        nx, ny = dy / size * pixels, -dx / size * pixels
        if k == 0:
            out.append(QPointF(a.x() + nx, a.y() + ny))
        out.append(QPointF(b.x() + nx, b.y() + ny))
    return out


def paint_scene(painter: QPainter, view, scene: Scene) -> None:
    """Paint ``scene`` over the section in ``view`` (a ``SectionView``)."""

    accent = QColor(theme_color("accent"))
    ink = QColor(theme_color("ink"))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    grey = QColor(theme_color("separator"))
    for number, points, label in scene.filtered:  # spec 010, RF-14: excluded by a filter
        if len(points) < 2:
            continue
        painter.setPen(QPen(grey, 1.2, Qt.PenStyle.DashLine))
        for polygon in scene.outlines(number, points):  # decision 38: a cut wedge by its pieces
            painter.drawPolygon(QPolygonF([view.to_screen(*p) for p in polygon]))
        painter.drawText(view.to_screen(*label) + QPointF(4.0, -4.0), scene.numbers.get(number, str(number)))
    for number, colour, points, label in scene.wedges:
        if len(points) < 2:
            continue
        # spec 005, decision 21 (R01-10): 3:1 on the canvas of the theme, as the bolts (spec 001, decision 59)
        painter.setPen(QPen(QColor(shown_colour(colour)), 1.6))
        for polygon in scene.outlines(number, points):
            painter.drawPolygon(QPolygonF([view.to_screen(*p) for p in polygon]))
        painter.drawText(view.to_screen(*label) + QPointF(4.0, -4.0), scene.numbers.get(number, str(number)))
    for item, path, colour, rank in scene.layers:
        chosen = ("shotcrete_layers", item) in scene.selected
        strip = QColor(shown_colour(colour))  # spec 001, decision 59 (R01-28, RF-3): 3:1 on the canvas
        strip.setAlpha(200)
        pen = QPen(accent if chosen else strip, STRIP_PX, Qt.PenStyle.DashLine if chosen else Qt.PenStyle.SolidLine)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        points = _offset_path(view, path, STRIP_PX * (rank + 1))
        if len(points) >= 2:
            line = QPainterPath(points[0])
            for p in points[1:]:
                line.lineTo(p)
            painter.drawPath(line)
    for item, path, text, active in scene.pressures:
        chosen = ("pressures", item) in scene.selected
        colour = accent if chosen else QColor(theme_color("caution"))
        _paint_arrows(painter, view, path, colour)
        if len(path) >= 2:
            middle = path[len(path) // 2]
            painter.setPen(colour)
            painter.drawText(view.to_screen(*middle) + QPointF(6.0, 14.0), text)
    for kind, item, head, end, colour, crossing, _position in scene.bolts:
        chosen = (kind, item) in scene.selected
        pen_colour = QColor(shown_colour(colour))  # decision 59: the blue of the bolts had 2.49 on the dark canvas
        if not crossing:
            pen_colour.setAlpha(110)
        pen = QPen(accent if chosen else pen_colour, 2.2 if chosen else 1.5,
                   Qt.PenStyle.DashLine if chosen else Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        painter.drawLine(view.to_screen(*head), view.to_screen(*end))
    for kind, item, xy, colour, crossing, _position in scene.points:
        chosen = (kind, item) in scene.selected
        at = view.to_screen(*xy)
        colour = shown_colour(colour)  # decision 59
        painter.setPen(QPen(accent if chosen else QColor(colour), 1.6))
        painter.setBrush(QColor(colour) if crossing else Qt.BrushStyle.NoBrush)
        painter.drawEllipse(at, 4.0 * scene.point_size, 4.0 * scene.point_size)
        painter.setBrush(Qt.BrushStyle.NoBrush)
    for path in scene.marks:
        painter.setPen(QPen(QColor(theme_color("error")), 4.0))
        screen = [view.to_screen(*p) for p in path]
        for a, b in zip(screen[:-1], screen[1:]):
            painter.drawLine(a, b)
    preview = scene.preview or {}
    painter.setPen(QPen(accent, 1.6))
    for head, end in preview.get("bolts", ()):
        painter.drawLine(view.to_screen(*head), view.to_screen(*end))
    for xy in preview.get("points", ()):
        painter.drawEllipse(view.to_screen(*xy), 4.0, 4.0)
    path = preview.get("path")
    if path and len(path) >= 2:
        pen = QPen(accent, STRIP_PX)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        points = _offset_path(view, path, STRIP_PX)
        line = QPainterPath(points[0])
        for p in points[1:]:
            line.lineTo(p)
        painter.drawPath(line)
    if scene.legend:
        _paint_legend(painter, view, scene.legend, ink)


def _paint_arrows(painter: QPainter, view, path, colour: QColor) -> None:
    """Arrows normal to the contour, out of the excavation, along ``path`` (RF-18; the help: «arrows oriented normal
    to the perimeter, pointing outward»)."""

    painter.setPen(QPen(colour, 1.2))
    screen = [view.to_screen(*p) for p in path]
    carry = 0.0
    for a, b in zip(screen[:-1], screen[1:]):
        dx, dy = b.x() - a.x(), b.y() - a.y()
        size = math.hypot(dx, dy)
        if size == 0.0:
            continue
        ux, uy = dx / size, dy / size
        nx, ny = -uy, ux  # on the screen, the right of the direction: out of an anticlockwise contour
        t = carry
        while t <= size:
            base = QPointF(a.x() + ux * t, a.y() + uy * t)
            tip = QPointF(base.x() + nx * ARROW_PX, base.y() + ny * ARROW_PX)
            painter.drawLine(base, tip)
            painter.drawLine(tip, QPointF(tip.x() - nx * 5 + ux * 3, tip.y() - ny * 5 + uy * 3))
            painter.drawLine(tip, QPointF(tip.x() - nx * 5 - ux * 3, tip.y() - ny * 5 - uy * 3))
            t += ARROW_EVERY_PX
        carry = t - size


def _paint_legend(painter: QPainter, view, legend, ink: QColor) -> None:
    """RF-2: the shotcrete and the pressure of the ends, in a box in the lower right corner."""

    metrics = QFontMetrics(painter.font())
    width = max(metrics.horizontalAdvance(text) for _, text in legend) + 34
    height = metrics.height() * len(legend) + 12
    box = QRectF(view.width() - width - 12, view.height() - height - 12, width, height)
    fill = QColor(theme_color("canvas_bg"))
    painter.setPen(QPen(ink, 1.0))
    painter.setBrush(fill)
    painter.drawRect(box)
    y = box.top() + 6
    for colour, text in legend:
        if colour is not None:
            painter.setBrush(QColor(colour))
            painter.drawRect(QRectF(box.left() + 8, y + 3, 14, metrics.height() - 6))
            painter.setBrush(fill)
        painter.setPen(ink)
        painter.drawText(QPointF(box.left() + 28, y + metrics.ascent()), text)
        y += metrics.height()


def grey_scene(scene: Scene, paint: Callable[[str], str]) -> None:
    """Spec 011, RF-19 (decision 26): every colour of ``scene`` through ``paint`` (the grayscale of every view)."""

    scene.wedges = [(n, paint(c), points, label) for n, c, points, label in scene.wedges]
    scene.bolts = [(k, i, h, e, paint(c), crossing, p) for k, i, h, e, c, crossing, p in scene.bolts]
    scene.points = [(k, i, xy, paint(c), crossing, p) for k, i, xy, c, crossing, p in scene.points]
    scene.layers = [(i, path, paint(c), rank) for i, path, c, rank in scene.layers]
    scene.legend = [(None if c is None else paint(c), text) for c, text in scene.legend]
