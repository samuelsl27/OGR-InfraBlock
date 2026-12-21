# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The drawing of a dialog of a bolt: where it points with the values typed (spec 009, RF-34; decision 41).

Two views, one above the other (side by side when the widget is wide), of what ``core/support/preview.py`` gives
(the geometry of the calculation):

- «In the section», looking along the axis towards the far end (X to the right, Y up, Z towards whoever looks): the
  boundary and every bolt from its head with its length; a bolt along the axis is marked ⊙ when it comes towards whoever
  looks (+Z) and ⊗ when it goes away.
- On the perimeter, «In the plane of the bolt and the axis»: the boundary as a line with the rock on one side, the axis
  drawn and named, the near and the far end (the roof and the floor of a shaft) at its two sides, and the reference
  bolt with its tilt out of the section. At the ends, «Side view»: the two faces, the excavation between them and the
  reference bolt of each end drawn, entering its rock.

In a shaft the axis is drawn upright, the roof on top. A value not valid leaves the last drawing, faint.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.support.preview import Preview

#: below this length of its projection (of a unit direction) a bolt is drawn as ⊙ or ⊗ in a view
ALONG = 0.08
#: the room for the title of a view, in pixels
TITLE_PX = 18.0


def _arrow(painter: QPainter, a: QPointF, b: QPointF, size: float = 6.0) -> None:
    """A line from ``a`` to ``b`` with its head at ``b``."""

    painter.drawLine(a, b)
    dx, dy = b.x() - a.x(), b.y() - a.y()
    length = math.hypot(dx, dy)
    if length < size:
        return
    ux, uy = dx / length, dy / length
    left = QPointF(b.x() - size * ux + 0.5 * size * uy, b.y() - size * uy - 0.5 * size * ux)
    right = QPointF(b.x() - size * ux - 0.5 * size * uy, b.y() - size * uy + 0.5 * size * ux)
    painter.drawLine(b, left)
    painter.drawLine(b, right)


def _out_of_screen(painter: QPainter, centre: QPointF, towards: bool, radius: float = 5.0) -> None:
    """⊙ (towards whoever looks) or ⊗ (away) at ``centre``."""

    painter.drawEllipse(centre, radius, radius)
    if towards:
        painter.drawEllipse(centre, 1.2, 1.2)
    else:
        r = radius * 0.7
        painter.drawLine(centre + QPointF(-r, -r), centre + QPointF(r, r))
        painter.drawLine(centre + QPointF(-r, r), centre + QPointF(r, -r))


class BoltPreview(QWidget):
    """RF-34: the two views of the bolts of a dialog. :meth:`show_preview` gives what to draw; ``preview`` is the
    last valid one and ``stale`` whether a value now typed is not valid."""

    def __init__(self, shaft: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("bolt_preview")
        self.shaft = shaft
        self.preview: Preview | None = None
        self.colour = "#1f4fd8"
        self.stale = False
        self.setMinimumSize(300, 340)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        return QSize(330, 360)

    def show_preview(self, preview: Preview | None, colour: str, stale: bool = False) -> None:
        """Draw ``preview`` in ``colour`` (that of the bolt property); with ``stale`` (or no preview), the last one,
        faint."""

        if preview is not None and not stale:
            self.preview = preview
        self.colour = colour
        self.stale = stale or preview is None
        self.update()

    # ---- painting
    def panes(self) -> tuple[QRectF, QRectF]:
        """The rectangles of the two views: one above the other, or side by side in a wide widget."""

        w, h, gap = float(self.width()), float(self.height()), 8.0
        if w > 1.6 * h:
            split = w * 0.55
            return (QRectF(0.0, 0.0, split - gap / 2, h - 1.0),
                    QRectF(split + gap / 2, 0.0, w - split - gap / 2 - 1.0, h - 1.0))
        split = h * 0.56
        return (QRectF(0.0, 0.0, w - 1.0, split - gap / 2),
                QRectF(0.0, split + gap / 2, w - 1.0, h - split - gap / 2 - 1.0))

    def titles(self) -> tuple[str, str]:
        side = (tr("In the plane of the bolt and the axis") if self.preview is None or self.preview.kind == "perimeter"
                else tr("Side view"))
        return tr("In the section"), side

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt API)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = painter.font()
        font.setPointSizeF(max(7.0, font.pointSizeF() - 1.0))
        painter.setFont(font)
        muted = QColor(theme_color("muted"))
        first, second = self.panes()
        for rect, title in zip((first, second), self.titles()):
            painter.setPen(QPen(QColor(theme_color("separator")), 1.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect, 4.0, 4.0)
            painter.setPen(muted)
            painter.drawText(QRectF(rect.left() + 6.0, rect.top() + 2.0, rect.width() - 12.0, TITLE_PX),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        if self.preview is None:
            return
        if self.stale:
            painter.setOpacity(0.35)
        inner = (8.0, TITLE_PX + 2.0, -8.0, -8.0)
        self._paint_section(painter, first.adjusted(*inner))
        if self.preview.kind == "perimeter":
            self._paint_plane(painter, second.adjusted(*inner))
        else:
            self._paint_side(painter, second.adjusted(*inner))

    def _pens(self) -> tuple[QPen, QPen, QPen]:
        """The pens of the reference bolt, of the others and of the boundary."""

        colour = QColor(self.colour)
        faint = QColor(colour)
        faint.setAlpha(110)
        return QPen(colour, 2.4), QPen(faint, 1.0), QPen(QColor(theme_color("ink")), 1.2)

    def _paint_section(self, painter: QPainter, area: QRectF) -> None:
        """The section looking along the axis towards the far end."""

        preview = self.preview
        xs = [p[0] for p in preview.section]
        ys = [p[1] for p in preview.section]
        for bolt in preview.bolts:
            xs.append(bolt.head[0] + bolt.length * bolt.direction[0])
            ys.append(bolt.head[1] + bolt.length * bolt.direction[1])
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        scale = min(area.width() / max(x1 - x0, 1e-9), area.height() / max(y1 - y0, 1e-9))
        cx, cy = area.center().x(), area.center().y()
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0

        def screen(x: float, y: float) -> QPointF:
            return QPointF(cx + (x - mx) * scale, cy - (y - my) * scale)

        strong, faint, ink = self._pens()
        painter.setPen(ink)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([screen(*p) for p in preview.section]))
        references = set(preview.reference)
        for bolt in sorted(preview.bolts, key=lambda b: b in references):
            reference = bolt in references
            painter.setPen(strong if reference else faint)
            head = screen(*bolt.head)
            dx, dy, dz = bolt.direction
            if math.hypot(dx, dy) < ALONG:
                _out_of_screen(painter, head, dz > 0.0, 5.0 if reference else 3.0)
                continue
            tip = screen(bolt.head[0] + bolt.length * dx, bolt.head[1] + bolt.length * dy)
            if reference:
                _arrow(painter, head, tip)
            else:
                painter.drawLine(head, tip)
            painter.drawEllipse(head, 1.6, 1.6)
        self._paint_axes(painter, QPointF(area.left() + 6.0, area.bottom() - 6.0))

    def _paint_axes(self, painter: QPainter, origin: QPointF) -> None:
        """X to the right, Y up and Z towards whoever looks, at a corner of the section."""

        painter.setPen(QPen(QColor(theme_color("muted")), 1.0))
        _arrow(painter, origin, origin + QPointF(22.0, 0.0), 4.0)
        _arrow(painter, origin, origin + QPointF(0.0, -22.0), 4.0)
        _out_of_screen(painter, origin, True, 3.0)
        painter.drawText(origin + QPointF(24.0, 4.0), "X")
        painter.drawText(origin + QPointF(-3.0, -25.0), "Y")
        painter.drawText(origin + QPointF(5.0, 12.0), "Z")

    def _basis(self) -> tuple[QPointF, QPointF]:
        """The screen directions of the axis towards the far end (−Z) and of «up» in the side views: in a tunnel, the
        far end to the right; in a shaft, the axis upright, the floor down."""

        if self.shaft:
            return QPointF(0.0, 1.0), QPointF(1.0, 0.0)
        return QPointF(1.0, 0.0), QPointF(0.0, -1.0)

    def _end_names(self) -> tuple[str, str]:
        return (tr("Roof"), tr("Floor")) if self.shaft else (tr("Near end"), tr("Far end"))

    def _paint_axis(self, painter: QPainter, centre: QPointF, along: QPointF, half: float, offset: QPointF) -> None:
        """The axis drawn towards the far end, named, with the names of the two ends at its sides."""

        muted = QColor(theme_color("muted"))
        painter.setPen(QPen(muted, 1.0, Qt.PenStyle.DashLine))
        a, b = centre + offset - along * half, centre + offset + along * half
        _arrow(painter, a, b, 5.0)
        painter.setPen(muted)
        near, far = self._end_names()
        metrics = painter.fontMetrics()
        if self.shaft:
            painter.drawText(a + QPointF(4.0, 0.0), near)
            painter.drawText(b + QPointF(4.0, 0.0), far)
            painter.drawText(centre + offset + QPointF(4.0, 0.0), tr("Axis"))
        else:
            painter.drawText(a + QPointF(0.0, 13.0), near)
            painter.drawText(b + QPointF(-metrics.horizontalAdvance(far), 13.0), far)
            painter.drawText(centre + offset + QPointF(-metrics.horizontalAdvance(tr("Axis")) / 2.0, -4.0), tr("Axis"))

    def _paint_plane(self, painter: QPainter, area: QRectF) -> None:
        """The reference bolt in the plane of the bolt and the axis: the boundary a line, the rock on one side."""

        preview = self.preview
        along, up = self._basis()
        centre = area.center()
        half_along = (area.height() if self.shaft else area.width()) / 2.0
        half_up = (area.width() if self.shaft else area.height()) / 2.0
        wall = centre + up * (-0.15 * half_up)
        radius = 0.75 * min(half_up * 1.05, half_along)
        strong, _faint, ink = self._pens()
        painter.setPen(ink)
        painter.drawLine(wall - along * half_along, wall + along * half_along)
        painter.setPen(QColor(theme_color("muted")))
        corner = wall + up * (0.9 * half_up) - along * (0.95 * half_along)
        painter.drawText(corner + (QPointF(0.0, 0.0) if self.shaft else QPointF(0.0, 10.0)), tr("Rock"))
        self._paint_axis(painter, wall, along, 0.92 * half_along, up * (-0.75 * half_up))
        bolt = preview.reference[0]
        dx, dy, dz = bolt.direction
        rock = preview.rock or (0.0, 1.0)
        inward = math.hypot(dx, dy) * (1.0 if dx * rock[0] + dy * rock[1] >= 0.0 else -1.0)
        tip = wall + (along * (-dz) + up * inward) * radius
        painter.setPen(strong)
        _arrow(painter, wall, tip)
        painter.drawEllipse(wall, 1.8, 1.8)

    def _paint_side(self, painter: QPainter, area: QRectF) -> None:
        """The two faces seen from the side, the reference bolt of each end entering its rock."""

        preview = self.preview
        along, up = self._basis()
        centre = area.center()
        half_along = (area.height() if self.shaft else area.width()) / 2.0
        half_up = (area.width() if self.shaft else area.height()) / 2.0
        faces = {"near": centre - along * (0.42 * half_along), "far": centre + along * (0.42 * half_along)}
        strong, _faint, ink = self._pens()
        painter.setPen(ink)
        for face in faces.values():
            painter.drawLine(face - up * (0.62 * half_up), face + up * (0.62 * half_up))
        painter.setPen(QColor(theme_color("muted")))
        metrics = painter.fontMetrics()
        text = tr("Excavation")
        painter.drawText(centre + up * (0.45 * half_up) + QPointF(-metrics.horizontalAdvance(text) / 2.0, 4.0), text)
        self._paint_axis(painter, centre, along, 0.42 * half_along, up * (-0.8 * half_up))
        ys = [p[1] for p in preview.section]
        low, high = min(ys), max(ys)
        radius = 0.5 * half_along
        painter.setPen(strong)
        for bolt in preview.reference:
            where = 0.0 if high - low < 1e-12 else ((bolt.head[1] - low) / (high - low) - 0.5) * 1.1
            head = faces[bolt.end] + up * (where * 0.62 * half_up)
            dx, dy, dz = bolt.direction
            if math.hypot(dz, dy) < ALONG:
                _out_of_screen(painter, head, dx > 0.0)
                continue
            _arrow(painter, head, head + (along * (-dz) + up * dy) * radius)
            painter.drawEllipse(head, 1.8, 1.8)
