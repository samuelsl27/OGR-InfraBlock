# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the 3D view of OGR-CoreBlock lacks for the wedges, until it brings it (spec 011, decisions 65 and 66; Revision
01, R01-10; asked in ``Promps/2026_12_22_infrablock_pide_coreblock_rotulos_y_contornos_3d.md``). To be removed then:
``tests/test_view3d_labels.py`` says when.

- **The number of a wedge by its apex** (decision 65). OGR-CoreBlock puts a label by the vertex farthest on the screen
  from the middle of its block, which in a wedge is a corner of its trace on the excavation, shared or almost with the
  next wedge, and leaves out a label that would cover another. Here it goes by the apex, on the side away from the
  wedge; when that place is taken it goes round the apex, and it is never left out. It has a halo of the background,
  so that it reads on a dark face, and is paler when its apex is behind another wedge, on whose face it falls then.
- **Contours in the colours of the legend** (decision 66). OGR-CoreBlock lights the faces with values and lays the
  translucent surroundings over them. Here, while there are contours, no face has light and the surroundings are lines.

It takes the place of ``View3DCanvas._labels`` in each canvas and extends ``Scene._build``: private parts of the pinned
OGR-CoreBlock, one place in this program.
"""

from __future__ import annotations

import math
import weakref

import numpy as np
from ogr_coreblock.ui.view3d.camera import project
from ogr_coreblock.ui.view3d.overlay import CUBE_INSET, CUBE_SIZE, NORTH_INSET, NORTH_RADIUS, RULER_BAND
from ogr_coreblock.ui.view3d.scene import Scene
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetricsF, QPainter, QPainterPath, QPen

#: how near the apex the middle of a number stays, px (RF-1 of R01-10)
REACH = 20.0
#: the gaps between the apex and the box of the number tried, px, and the turns from the side away from the wedge, °
GAPS = (3.0, 7.0)
TURNS = (0.0, 45.0, -45.0, 90.0, -90.0, 135.0, -135.0, 180.0)
PLACES = tuple((gap, (math.cos(math.radians(t)), math.sin(math.radians(t)))) for gap in GAPS for t in TURNS)
#: the width of the halo of a number, px
HALO = 3.0


# ------------------------------------------------------------ the numbers (decision 65)


def _box(anchor, away, size, gap: float) -> QRectF:
    """The box of ``size`` (w, h) outside ``anchor`` along the unit vector ``away``, ``gap`` px from it."""

    w, h = size
    return QRectF(anchor[0] + away[0] * (gap + w / 2.0) - w / 2.0, anchor[1] + away[1] * (gap + h / 2.0) - h / 2.0, w, h)


def _covered(box: QRectF, others) -> float:
    """How much of ``box`` the ``others`` cover, px²."""

    parts = [box.intersected(other) for other in others]
    return sum(p.width() * p.height() for p in parts if not p.isEmpty())


def place(anchors, sizes, area: QRectF, furniture=()) -> list[QRectF]:
    """The box of each label of ``sizes`` ((w, h)) by its anchor (``anchors``: (pixel, unit vector away from its
    block)): the first of the places round it inside ``area`` that covers neither a label placed nor the ``furniture``
    (the cube, the arrow of the North); with none free, that which covers least of the labels, then of the rest."""

    placed: list[QRectF] = []
    for (anchor, away), size in zip(anchors, sizes):
        best = None
        for gap, (c, s) in PLACES:
            box = _box(anchor, (c * away[0] - s * away[1], s * away[0] + c * away[1]), size, gap)
            middle = box.center()
            far = math.hypot(middle.x() - anchor[0], middle.y() - anchor[1]) >= REACH
            inside = box.intersected(area)
            out = box.width() * box.height() - max(inside.width(), 0.0) * max(inside.height(), 0.0)
            cost = (round(_covered(box, placed), 6), round(out + _covered(box, furniture), 6), far)
            if best is None or cost < best[0]:
                best = (cost, box)
            if cost == (0.0, 0.0, False):
                break  # free: the rest are farther from the side away from the wedge
        placed.append(best[1])
    return placed


def _furniture(canvas, camera, rect: QRectF) -> tuple[QRectF, list[QRectF]]:
    """The part of a panel of size ``rect`` beside its rulers, and where the cube and the North are drawn."""

    inner = rect.adjusted(RULER_BAND, 0.0, 0.0, -RULER_BAND) if canvas.has_rulers(camera) else rect
    half = 1.75 * CUBE_SIZE  # a cube of half side 1 seen along its diagonal
    cube = QRectF(rect.right() - CUBE_INSET - half, rect.top() + CUBE_INSET - half, 2.0 * half, 2.0 * half)
    half = NORTH_RADIUS + 2.0
    north = QRectF(inner.left() + NORTH_INSET - half, inner.top() + NORTH_INSET - half, 2.0 * half, 2.0 * half)
    return inner, [cube, north]


def _behind(mesh, xy, depth, pixels, depths, own, visible, parallel: bool) -> np.ndarray:
    """Whether each apex, drawn at ``pixels`` (n × 2) with its ``depths``, is behind a face of another wedge; ``xy`` and
    ``depth``, of every point of the mesh, and ``own`` (n × blocks), the blocks of its own wedge. On the screen the
    barycentric coordinates in a triangle interpolate the depth in a parallel view and its inverse in a perspective."""

    a, b, c = (xy[mesh.triangles[:, k]] for k in range(3))
    ab, ac, ap = b - a, c - a, pixels[:, None, :] - a[None, :, :]
    double = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    corners = depth[mesh.triangles]
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (ap[..., 0] * ac[:, 1] - ap[..., 1] * ac[:, 0]) / double
        w = (ab[:, 0] * ap[..., 1] - ab[:, 1] * ap[..., 0]) / double
        u = 1.0 - v - w
        values = corners if parallel else 1.0 / corners
        there = u * values[:, 0] + v * values[:, 1] + w * values[:, 2]
        there = there if parallel else 1.0 / there
        inside = (np.abs(double) > 1e-9) & (u >= 0.0) & (v >= 0.0) & (w >= 0.0)
        if not parallel:
            inside &= (corners > 0.0).all(axis=1)
        reach = depths[:, None]
        nearer = inside & (there < reach - 1e-6 * np.maximum(1.0, np.abs(reach)))
    return (nearer & visible[mesh.triangle_block] & ~own[:, mesh.triangle_block]).any(axis=1)


def labels(canvas, camera, rect: QRectF, metrics: QFontMetricsF, names, offsets, visible) -> list:
    """(key of the block, text, box, behind) of the numbers drawn in a panel of size ``rect`` with ``camera``: one for
    each block with a name that is shown and whose apex (``canvas.label_points``) is in the panel; ``behind``, whether
    another wedge hides the apex."""

    mesh = canvas.mesh
    points = getattr(canvas, "label_points", {})
    named = [b for b, key in enumerate(mesh.keys) if names[b] and visible[b] and key in points]
    if not named:
        return []
    spots = np.array([np.asarray(points[mesh.keys[b]]) + offsets[b] for b in named])
    every, depths = project(camera, np.vstack([spots, mesh.moved(offsets)]), rect.width(), rect.height())
    pixels, xy = every[:len(named)], every[len(named):]
    # the contours «c8» are of the wedge of «w8»
    own = np.array([[k[1:] == mesh.keys[b][1:] for k in mesh.keys] for b in named], dtype=bool)
    hidden = _behind(mesh, xy, depths[len(named):], pixels, depths[:len(named)], own, np.asarray(visible, dtype=bool),
                     camera.parallel)
    wanted, anchors, sizes = [], [], []
    for n, b in enumerate(named):
        x, y = float(pixels[n, 0]), float(pixels[n, 1])
        if not rect.contains(QPointF(x, y)) or (not camera.parallel and depths[n] <= 0.0):
            continue
        first, last = mesh.vertex_ranges[b]
        away = pixels[n] - xy[first:last].mean(axis=0)
        length = math.hypot(*away)
        # looking along the wedge its apex is in the middle: the number goes over it
        away = (float(away[0]) / length, float(away[1]) / length) if length > 1.0 else (0.0, -1.0)
        wanted.append((mesh.keys[b], names[b], bool(hidden[n])))
        anchors.append(((x, y), away))
        sizes.append((metrics.horizontalAdvance(names[b]) + 4.0, metrics.height()))
    area, furniture = _furniture(canvas, camera, rect)
    return [(key, text, box, behind) for (key, text, behind), box in zip(wanted, place(anchors, sizes, area, furniture))]


def panel_labels(widget, panel: str = "single") -> list:
    """The numbers drawn in ``panel`` of a 3D view as it is on the screen: (key, text, box in the panel,
    behind another wedge)."""

    canvas = widget.canvas
    rect = next(r for key, _view, r in canvas.panels() if key == panel)
    return labels(canvas, canvas.camera(panel), QRectF(0.0, 0.0, rect.width(), rect.height()),
                  QFontMetricsF(canvas.font()), canvas._names, canvas.offsets(), canvas.visible())


def _draw(painter: QPainter, metrics: QFontMetricsF, box: QRectF, text: str, background: str, ink: str) -> None:
    path = QPainterPath()
    path.addText(QPointF(box.left() + 2.0, box.top() + metrics.ascent()), painter.font(), text)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(background), HALO, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                        Qt.PenJoinStyle.RoundJoin))
    painter.drawPath(path)
    painter.fillPath(path, QColor(ink))


# ------------------------------------------------------------ the contours (decision 66)


class FlatContours(Scene):
    """The scene of OGR-CoreBlock whose faces have no light and whose surroundings are lines while there are values
    on the faces: a pixel of a face is then a colour of the legend."""

    def _build(self) -> None:
        super()._build()
        options, data = self.options, self.data
        if not (options.show_fields and data.fields):
            return
        from ogr_infrablock.gui.wedge_colours import shown_colour

        drawn = [s for s in data.surfaces if (options.opacity if s.opacity is None else s.opacity) > 0.0] \
            if options.show_context else []
        first = len(self._actors) - len(drawn)  # the surroundings are the last actors: this program gives no arrows
        for actor, _translucent in self._actors:
            actor.GetProperty().LightingOff()
        for k, surface in enumerate(drawn, first):
            actor = self._actors[k][0]
            look = actor.GetProperty()
            look.SetRepresentationToWireframe()
            look.SetOpacity(1.0)
            look.SetLineWidth(1.0)
            colour = QColor(shown_colour(surface.colour))  # a line needs 3:1 against the canvas; a surface did not
            look.SetColor(colour.redF(), colour.greenF(), colour.blueF())
            self._actors[k] = (actor, False)


def install(widget) -> None:
    """Give the 3D view ``widget`` its numbers by the apices and its flat contours."""

    canvas = widget.canvas
    canvas.label_points = {}
    canvas._scene.__class__ = FlatContours
    own = weakref.ref(canvas)

    def draw_labels(painter, rect, camera, names, offsets, visible, colours) -> None:
        canvas = own()
        if canvas is None:
            return
        metrics = QFontMetricsF(painter.font())
        painter.save()
        painter.translate(rect.topLeft())
        for _key, text, box, behind in labels(canvas, camera, QRectF(0.0, 0.0, rect.width(), rect.height()), metrics, names,
                                              offsets, visible):
            _draw(painter, metrics, box, text, colours["background"], colours["muted" if behind else "ink"])
        painter.restore()

    canvas._labels = draw_labels


__all__ = ["FlatContours", "install", "labels", "panel_labels", "place"]
