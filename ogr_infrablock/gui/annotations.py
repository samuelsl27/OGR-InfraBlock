# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The annotations of the 2D views (spec 011, RF-20, RF-21; decisions 27 and 28; plan, «Anotaciones en la vista 2D»).

Painting (:func:`paint_annotations`): each annotation of the view in front with its style — a text box, a line, an
arrow (its head at its first point, as the help of the reference program), a pencil line, a polyline, a polygon, a
rectangle (two corners), a circle (its centre and a point), an image (two corners; the frame and «Image not found» when
its file is not there), the dimensions of a length, of X, of Y (the value in the length unit of the project, or the
text given instead) and of an angle (at its second point), and axes (two corners, with ticks and the coordinates of the
model). The one chosen shows its control points. Touching (:func:`annotation_at`): its line, its inside when it is
filled, its text or its picture, within a few pixels. The commands (:class:`AddAnnotation`) take points as the drawing
commands of spec 002 do: by a click (snapped) or by the X,Y entry; the pencil by dragging.
"""

from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QImage, QImageReader, QPainter, QPainterPath, QPen, QPolygonF

from ogr_ui.i18n import tr
from ogr_ui.numbers import format_number
from ogr_ui.themes import theme_color

from ogr_infrablock.core.views.image import box_of, image_size, resolved_image
from ogr_infrablock.core.views.model import DIMENSIONS, FILLED, KINDS, Annotation, dimension_value, length_of
from ogr_infrablock.gui.section_commands import Command, prompt_text

#: a click this near (pixels) the line of an annotation is on it
TOUCH_PX = 6.0
#: the half side of a control point, in pixels
HANDLE_PX = 4.0
#: the length of the head of an arrow and of the ticks of a dimension, in pixels
HEAD_PX = 10.0
#: the English name of each tool as the prompt says it (the kinds of ``core.views.model``)
PROMPTS = {
    "text": "Enter the point of the text", "line": "Enter a point of the line", "arrow": "Enter the point of the arrow",
    "pencil": "Drag to draw the line", "polyline": "Enter a vertex of the polyline",
    "polygon": "Enter a vertex of the polygon", "rectangle": "Enter a corner of the rectangle",
    "circle": "Enter the centre of the circle", "dimension_length": "Enter a point of the dimension",
    "dimension_x": "Enter a point of the dimension", "dimension_y": "Enter a point of the dimension",
    "dimension_angle": "Enter the points of the angle: a point, its vertex and another point",
    "axes": "Enter a corner of the axes",
}


#: decision 74 (R01-35): the most memory (MB) a picture may take when it is read (Qt allows 256: a scanned plan of a
#: large format takes more), and how many are kept
PICTURE_MB = 1024
PICTURES_KEPT = 4
_pictures: dict[tuple, QImage] = {}


def picture(path: Path) -> QImage:
    """The picture of ``path``, read once while the file does not change (it was read again at each repaint); null when
    it cannot be read."""

    try:
        state = path.stat()
    except OSError:
        return QImage()
    key = (str(path), state.st_mtime_ns, state.st_size)
    image = _pictures.pop(key, None)
    if image is None:
        before = QImageReader.allocationLimit()
        QImageReader.setAllocationLimit(PICTURE_MB)
        try:
            image = QImage(str(path))
        finally:
            QImageReader.setAllocationLimit(before)
        for old in [k for k in _pictures if k[0] == key[0]]:
            del _pictures[old]  # an earlier state of the same file
        while len(_pictures) >= PICTURES_KEPT:
            del _pictures[next(iter(_pictures))]
    _pictures[key] = image  # the last used, last
    return image


def image_box(annotation: Annotation):
    """The box of an image annotation: its corners and its angle (decision 71)."""

    return box_of(annotation.points, (annotation.image or {}).get("angle", 0.0))


def missing_image(annotation: Annotation, folder: Path | None) -> bool:
    return annotation.kind == "image" and resolved_image(annotation, folder) is None


def _pen(annotation: Annotation) -> QPen:
    style = annotation.style
    colour = QColor(style.colour or theme_color("ink"))
    pen = QPen(colour, style.width)
    pen.setStyle({"solid": Qt.PenStyle.SolidLine, "dash": Qt.PenStyle.DashLine,
                  "dot": Qt.PenStyle.DotLine}[style.line])
    return pen


def _font(painter: QPainter, annotation: Annotation) -> QFont:
    font = QFont(painter.font())
    font.setPointSizeF(annotation.style.font_size)
    font.setBold(annotation.style.bold)
    font.setItalic(annotation.style.italic)
    return font


def dimension_text(annotation: Annotation, length: tuple) -> str:
    """What a dimension writes: its text when given, else its value with its unit (``length``: (shown, symbol) of the
    project)."""

    if annotation.text:
        return annotation.text
    value = dimension_value(annotation)
    if annotation.kind == "dimension_angle":
        return f"{format_number(value, annotation.decimals)}°"
    shown, symbol = length
    return f"{format_number(shown(value), annotation.decimals)} {symbol}"


def _head(painter: QPainter, tip: QPointF, tail: QPointF, size: float = HEAD_PX) -> None:
    """A filled head at ``tip`` pointing away from ``tail``."""

    dx, dy = tip.x() - tail.x(), tip.y() - tail.y()
    n = math.hypot(dx, dy)
    if n == 0.0:
        return
    ux, uy = dx / n, dy / n
    left = QPointF(tip.x() - size * ux + 0.4 * size * uy, tip.y() - size * uy - 0.4 * size * ux)
    right = QPointF(tip.x() - size * ux - 0.4 * size * uy, tip.y() - size * uy + 0.4 * size * ux)
    painter.save()
    painter.setBrush(painter.pen().color())
    painter.drawPolygon(QPolygonF([tip, left, right]))
    painter.restore()


def paint_annotation(painter: QPainter, view, annotation: Annotation, length: tuple, folder: Path | None,
                     paint=lambda c: QColor(c)) -> None:
    """One annotation on ``view`` (a ``SectionView``); ``length`` is (shown, symbol) of the length unit of the
    project; ``paint`` gives the colour drawn (the grayscale of RF-19)."""

    painter.save()
    painter.setOpacity(annotation.style.opacity)
    pen = _pen(annotation)
    pen.setColor(paint(pen.color().name()))
    painter.setPen(pen)
    fill = QBrush(paint(annotation.style.fill_colour)) if annotation.style.fill and annotation.kind in FILLED \
        else Qt.BrushStyle.NoBrush
    painter.setBrush(fill)
    s = [view.to_screen(x, y) for x, y in annotation.points]
    kind = annotation.kind
    if kind == "text":
        painter.setFont(_font(painter, annotation))
        rect = text_rect(painter, view, annotation)
        painter.drawText(rect, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop), annotation.text)
    elif kind in ("line", "arrow"):
        painter.drawLine(s[0], s[1])
        if kind == "arrow":
            _head(painter, s[0], s[1])
    elif kind in ("pencil", "polyline"):
        path = QPainterPath(s[0])
        for p in s[1:]:
            path.lineTo(p)
        painter.drawPath(path)
    elif kind == "polygon":
        painter.drawPolygon(QPolygonF(s))
    elif kind == "rectangle":
        painter.drawRect(QRectF(s[0], s[1]).normalized())
    elif kind == "circle":
        r = math.dist((s[0].x(), s[0].y()), (s[1].x(), s[1].y()))
        painter.drawEllipse(s[0], r, r)
    elif kind == "image":
        box = image_box(annotation)
        width, height = box.width * view.scale, box.height * view.scale
        rect = QRectF(-width / 2.0, -height / 2.0, width, height)
        painter.translate(view.to_screen(*box.centre))
        painter.rotate(-box.angle)  # the screen has y down
        path = resolved_image(annotation, folder)
        image = picture(path) if path is not None else QImage()
        if not image.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawImage(rect, image)
        else:  # decision 28: the frame, and what is missing
            painter.setPen(QPen(QColor(theme_color("error")), 1.2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rect)
            name = Path((annotation.image or {}).get("path", "")).name
            painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter) | int(Qt.TextFlag.TextWordWrap),
                             (tr("Image not found: {name}") if path is None
                              else tr("The image cannot be read: {name}")).format(name=name))
    elif kind in DIMENSIONS:
        _paint_dimension(painter, view, annotation, s, length)
    elif kind == "axes":
        _paint_axes(painter, view, annotation, length)
    painter.restore()


def text_rect(painter_or_font, view, annotation: Annotation) -> QRectF:
    """The rectangle (screen) of a text box: its point is its top left corner."""

    if isinstance(painter_or_font, QPainter):
        metrics = QFontMetricsF(painter_or_font.font())
    else:
        metrics = QFontMetricsF(painter_or_font)
    lines = annotation.text.splitlines() or [""]
    width = max(metrics.horizontalAdvance(line) for line in lines) + 4.0
    height = metrics.lineSpacing() * len(lines) + 2.0
    at = view.to_screen(*annotation.points[0])
    return QRectF(at.x(), at.y(), width, height)


def _paint_dimension(painter, view, annotation, s, length) -> None:
    kind = annotation.kind
    text = dimension_text(annotation, length)
    if kind == "dimension_angle":
        a, b, c = s
        painter.drawLine(b, a)
        painter.drawLine(b, c)
        ra = math.degrees(math.atan2(-(a.y() - b.y()), a.x() - b.x()))
        rc = math.degrees(math.atan2(-(c.y() - b.y()), c.x() - b.x()))
        span = (rc - ra + 540.0) % 360.0 - 180.0
        radius = 0.4 * min(math.dist((a.x(), a.y()), (b.x(), b.y())), math.dist((c.x(), c.y()), (b.x(), b.y())))
        radius = max(radius, 12.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(QRectF(b.x() - radius, b.y() - radius, 2 * radius, 2 * radius), int(ra * 16), int(span * 16))
        middle = math.radians(ra + span / 2.0)
        at = QPointF(b.x() + (radius + 6.0) * math.cos(middle), b.y() - (radius + 6.0) * math.sin(middle))
    else:
        p, q = s
        if kind == "dimension_x":
            q = QPointF(q.x(), p.y())
            painter.drawLine(QPointF(q.x(), s[1].y()), q)  # the extension line of the second point
        elif kind == "dimension_y":
            q = QPointF(p.x(), q.y())
            painter.drawLine(QPointF(s[1].x(), q.y()), q)
        painter.drawLine(p, q)
        _head(painter, p, q, 8.0)
        _head(painter, q, p, 8.0)
        at = QPointF((p.x() + q.x()) / 2.0 + 4.0, (p.y() + q.y()) / 2.0 - 4.0)
    painter.setFont(_font(painter, annotation))
    painter.drawText(at, text)


def _paint_axes(painter, view, annotation, length) -> None:
    """Axes: the bottom and the left sides of the rectangle of its two corners, ticked every round step with the
    coordinates of the model (in the unit of the project)."""

    shown, symbol = length
    (x0, y0), (x1, y1) = annotation.points
    left, right, bottom, top = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    a, b = view.to_screen(left, bottom), view.to_screen(right, bottom)
    c = view.to_screen(left, top)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawLine(a, b)
    painter.drawLine(a, c)
    painter.setFont(_font(painter, annotation))
    for low, high, horizontal in ((left, right, True), (bottom, top, False)):
        step = round_step((high - low) / 5.0)
        if step <= 0.0:
            continue
        k = math.ceil(low / step - 1e-9)
        while k * step <= high + 1e-9:
            value = k * step
            if horizontal:
                p = view.to_screen(value, bottom)
                painter.drawLine(p, QPointF(p.x(), p.y() + 5.0))
                painter.drawText(QPointF(p.x() - 10.0, p.y() + 17.0), format_number(shown(value), annotation.decimals))
            else:
                p = view.to_screen(left, value)
                painter.drawLine(p, QPointF(p.x() - 5.0, p.y()))
                painter.drawText(QPointF(p.x() - 48.0, p.y() + 4.0), format_number(shown(value), annotation.decimals))
            k += 1
    painter.drawText(QPointF(b.x() + 4.0, b.y() + 4.0), symbol)


def round_step(raw: float) -> float:
    """The first of 1, 2, 5 × 10ᵏ not below ``raw``."""

    if raw <= 0.0 or not math.isfinite(raw):
        return 0.0
    power = 10.0 ** math.floor(math.log10(raw))
    for step in (1.0, 2.0, 5.0, 10.0):
        if step * power >= raw:
            return step * power
    return 10.0 * power


def paint_handles(painter: QPainter, view, annotation: Annotation) -> None:
    """The control points of the annotation chosen (RF-21)."""

    accent = QColor(theme_color("accent"))
    painter.save()
    painter.setPen(QPen(accent, 1.2))
    painter.setBrush(QColor(theme_color("canvas_bg")))
    for x, y in annotation.points:
        at = view.to_screen(x, y)
        painter.drawRect(QRectF(at.x() - HANDLE_PX, at.y() - HANDLE_PX, 2 * HANDLE_PX, 2 * HANDLE_PX))
    painter.restore()


# ------------------------------------------------------------ touching (RF-18, RF-21)


def _to_segment(p, a, b) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    n2 = dx * dx + dy * dy
    t = 0.0 if n2 == 0.0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / n2))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def _inside(p, polygon) -> bool:
    inside = False
    n = len(polygon)
    for i in range(n):
        (x1, y1), (x2, y2) = polygon[i], polygon[(i + 1) % n]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def touches(view, annotation: Annotation, point: QPointF, font: QFont | None = None) -> bool:
    """Whether the screen point ``point`` is on ``annotation`` (within :data:`TOUCH_PX`)."""

    p = (point.x(), point.y())
    s = [(q.x(), q.y()) for q in (view.to_screen(x, y) for x, y in annotation.points)]
    kind = annotation.kind
    if kind == "text":
        rect = text_rect(font or QFont(), view, _sized(annotation))
        return rect.adjusted(-TOUCH_PX, -TOUCH_PX, TOUCH_PX, TOUCH_PX).contains(point)
    if kind in ("rectangle", "image", "axes"):
        (x0, y0), (x1, y1) = s
        ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if kind == "image":
            ring = [(q.x(), q.y()) for q in (view.to_screen(x, y) for x, y in image_box(annotation).corners())]
        if kind != "axes" and (annotation.style.fill or kind == "image") and _inside(p, ring):
            return True
        return min(_to_segment(p, ring[k], ring[(k + 1) % 4]) for k in range(4)) <= TOUCH_PX
    if kind == "circle":
        r = math.dist(s[0], s[1])
        d = math.dist(p, s[0])
        return abs(d - r) <= TOUCH_PX or (annotation.style.fill and d <= r)
    if kind == "polygon":
        if annotation.style.fill and _inside(p, s):
            return True
        ring = s + [s[0]]
    elif kind == "dimension_angle":
        ring = [s[0], s[1], s[2]]
    elif kind == "dimension_x":
        ring = [s[0], (s[1][0], s[0][1])]
    elif kind == "dimension_y":
        ring = [s[0], (s[0][0], s[1][1])]
    else:
        ring = s
    return any(_to_segment(p, ring[k], ring[k + 1]) <= TOUCH_PX for k in range(len(ring) - 1))


def _sized(annotation: Annotation) -> Annotation:
    return annotation


def annotation_font(annotation: Annotation, base: QFont) -> QFont:
    font = QFont(base)
    font.setPointSizeF(annotation.style.font_size)
    font.setBold(annotation.style.bold)
    font.setItalic(annotation.style.italic)
    return font


def annotation_at(view, items, point: QPointF):
    """The index (in the project) of the visible annotation of ``items`` (index, annotation) under the screen point
    ``point``, the last drawn first; None if none. The images are drawn under the rest (decision 72): last here."""

    items = list(items)
    order = [i for i in items if i[1].kind == "image"] + [i for i in items if i[1].kind != "image"]
    for index, annotation in reversed(order):
        if annotation.hidden:
            continue
        if touches(view, annotation, point, annotation_font(annotation, view.font())):
            return index
    return None


def handle_at(view, annotation: Annotation, point: QPointF) -> int | None:
    """The control point of ``annotation`` under the screen point ``point``, or None."""

    for k, (x, y) in enumerate(annotation.points):
        at = view.to_screen(x, y)
        if abs(at.x() - point.x()) <= HANDLE_PX + 2 and abs(at.y() - point.y()) <= HANDLE_PX + 2:
            return k
    return None


def annotation_tip(annotation: Annotation, length: tuple, full: bool) -> str:
    """RF-18: «Polyline», with its length on «Max»; a dimension with its value."""

    from ogr_infrablock.core.views.model import KIND_NAMES

    name = tr(KIND_NAMES[annotation.kind])
    if not full:
        return name
    shown, symbol = length
    if annotation.kind in ("pencil", "polyline", "line", "arrow"):
        return tr("{what}: length {length} {unit}").format(what=name, length=format_number(
            shown(length_of(annotation.points)), 3), unit=symbol)
    if annotation.kind in DIMENSIONS:
        return f"{name}: {dimension_text(annotation, length)}"
    return name


# ------------------------------------------------------------ the commands (RF-20)


class ScaleImage(Command):
    """RF-28: two points clicked on the image ``annotation`` (drawn in ``box``, of ``size`` pixels), then
    ``done(pixels, marks)``, with the command still running so that the two points show, numbered, while their
    coordinates are written. The points are not snapped (``free``): they are read on the drawing scanned, and the grid
    or a vertex would move them."""

    #: the points are taken where they are clicked
    free = True

    def __init__(self, window, box, size: tuple[int, int], done) -> None:
        super().__init__(window)
        self.box, self.size, self.done = box, size, done
        self.pixels: list[tuple[float, float]] = []
        self.marks: list[tuple[float, float]] = []

    def prompt(self) -> str:
        if len(self.marks) >= 2:
            return prompt_text(tr("Write the coordinates of the two points"), ())
        return prompt_text(tr("Click the second known point on the image") if self.marks
                           else tr("Click a known point on the image"), ())

    def labels(self) -> list:
        """The points marked, numbered ((x, y, text))."""

        return [(x, y, str(k + 1)) for k, (x, y) in enumerate(self.marks)]

    def typed(self, x: float, y: float) -> None:
        self.window.statusBar().showMessage(
            tr("Click the point on the image: its coordinates are asked after the two points"), 8000)

    def point(self, x: float, y: float) -> None:
        if len(self.marks) >= 2:
            return
        pixel = self.box.pixel(x, y, self.size)
        if pixel is None or not self.box.contains(x, y):
            self.window.statusBar().showMessage(tr("That point is outside the image"), 8000)
            return
        if pixel in self.pixels:
            self.window.statusBar().showMessage(tr("The two points are the same: they give no scale"), 8000)
            return
        self.pixels.append(pixel)
        self.marks.append((x, y))
        self.changed()
        if len(self.marks) == 2:
            self.done(list(self.pixels), list(self.marks))


class AddAnnotation(Command):
    """The points of a new annotation of ``kind``; ``done(points)`` takes them (a text box asks then for its text, an
    image for its file)."""

    def __init__(self, window, kind: str, done) -> None:
        super().__init__(window)
        self.kind = kind
        self.done = done
        self.points: list[tuple[float, float]] = []
        self.hover: tuple[float, float] | None = None

    def prompt(self) -> str:
        least, most = KINDS[self.kind]
        enter = most is None and len(self.points) >= least
        text = tr(PROMPTS[self.kind])
        if self.points and self.kind in ("line", "arrow", "rectangle", "dimension_length", "dimension_x",
                                         "dimension_y", "axes"):
            text = tr("Enter the second point")
        elif self.points and self.kind == "circle":
            text = tr("Enter a point on the circle")
        return prompt_text(text, (), enter)

    def preview(self) -> list:
        points = list(self.points)
        if self.kind == "polygon" and len(points) >= 3:
            points.append(points[0])
        return points

    def rubber(self) -> bool:
        return bool(self.points) and self.kind != "pencil"

    def reference(self):
        return self.points[-1] if self.points else None

    def point(self, x: float, y: float) -> None:
        if self.kind == "pencil":
            if len(self.points) >= 2:
                self._end()
            return
        self.points.append((x, y))
        least, most = KINDS[self.kind]
        if most is not None and len(self.points) >= most:
            self._end()
            return
        self.changed()

    def dragged(self, x: float, y: float) -> None:
        """The pencil: a point each time the cursor moves with the button down."""

        if self.kind == "pencil":
            if not self.points or math.dist(self.points[-1], (x, y)) > 1e-9:
                self.points.append((x, y))
                self.changed()

    def can_finish(self) -> bool:
        least, most = KINDS[self.kind]
        return most is None and len(self.points) >= least

    def finish(self) -> None:
        if self.can_finish():
            self._end()

    def _end(self) -> None:
        points = list(self.points)
        self.window.end_command()
        self.done(points)
