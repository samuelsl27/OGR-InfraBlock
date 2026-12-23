# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The view «Probability View» (spec 012, RF-14 to RF-16; decisions 21 to 24).

The section with a bar normal to each segment, outward (or into the excavation), whose length is in proportion to the
datum the panel chooses at its percentile (``probability_view`` of the API), filled or hatched in its colour, with its
value (all, only the least and the largest, or none), written once for the segments in a row that have the same, and
«—» where no wedge rests; the probability of failure of each end wedge written at the top left. A click chooses the
segment under the pointer and a drag along the perimeter those it goes over (Ctrl adds them to those chosen): the
window shows their critical sample at the percentile in every view (RF-16); the right button gives their charts
(decision 53). A page of the selector
(Ctrl+0): its own frame fits the section and its bars.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QVBoxLayout, QWidget

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.gui.wedge_colours import shown_colour

#: RF-14: the data of the view, as the panel names them (the names of the reference program)
DATUM_TEXTS = {"pressure": "Maximum Support Pressure", "depth": "Maximum Wedge Depth", "weight": "Maximum Wedge Weight",
               "fs": "Minimum Factor of Safety", "probability": "Probability of Failure"}
#: the quantity of each (OGR-CoreBlock 012), None without unit
DATUM_QUANTITIES = {"pressure": "stress", "depth": "length", "weight": "force", "fs": None, "probability": None}
#: the margin of the frame, in pixels
MARGIN = 36
#: decision 54: how far a value moves along its bar not to cover another one (steps, and pixels of each)
LABEL_STEPS, LABEL_STEP = 20, 4.0


def value_text(value: float, datum: str, units: str) -> str:
    """A value of the view written with its unit or criterion (B5): «—» without value, «Stable» for an infinite FS."""

    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "—"
    if datum == "fs":
        from ogr_infrablock.gui.wedge_fields import fs_text

        return fs_text(float(value))
    if datum == "probability":
        return f"{float(value):.3f}"
    return unit_systems.write(float(value), DATUM_QUANTITIES[datum], units)


def segment_geometry(section) -> list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]]:
    """For each segment of the section (anticlockwise, spec 002), its two ends and its outward unit normal."""

    out = []
    count = len(section)
    for k in range(count):
        a, b = section[k], section[(k + 1) % count]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1.0
        out.append((tuple(a), tuple(b), (dy / length, -dx / length)))
    return out


def bar_lengths(values, options, section) -> list[float]:
    """RF-15: the length of the bar of each segment (m): the largest value takes the size of the options (a per cent of
    the extent of the section, or a length in the model) and the others in proportion; none for NaN or infinity."""

    xs = [p[0] for p in section]
    ys = [p[1] for p in section]
    extent = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
    largest_bar = options.size / 100.0 * extent if options.size_mode == "extent" else options.size
    finite = [abs(v) for v in values if v is not None and math.isfinite(v)]
    top = max(finite, default=0.0)
    out = []
    for value in values:
        if value is None or not math.isfinite(value) or top <= 0.0:
            out.append(0.0)
        else:
            out.append(abs(value) / top * largest_bar)
    return out


def label_groups(texts) -> list[list[int]]:
    """Decision 54: the segments in a row round the section (indices from 0) whose value reads the same, which take one
    label between them."""

    count = len(texts)
    start = next((k for k in range(count) if texts[k] != texts[k - 1]), 0)  # where a group begins, round the end
    groups: list[list[int]] = []
    for k in ((start + i) % count for i in range(count)):
        if groups and texts[k] == texts[groups[-1][-1]]:
            groups[-1].append(k)
        else:
            groups.append([k])
    return groups


def middle_of(group, section) -> int:
    """The segment of ``group`` where half of its length is."""

    lengths = [math.dist(section[k], section[(k + 1) % len(section)]) for k in group]
    left = sum(lengths) / 2.0
    for k, length in zip(group, lengths):
        left -= length
        if left <= 0.0:
            return k
    return group[-1]


def way_round(a: int, b: int, section) -> int:
    """How many segments from ``a`` to ``b`` (indices from 0) round the section by the shorter way: positive
    anticlockwise, as the segments go."""

    count = len(section)
    ahead = (b - a) % count
    lengths = [math.dist(section[k], section[(k + 1) % count]) for k in range(count)]
    going = sum(lengths[(a + i) % count] for i in range(1, ahead))
    back = sum(lengths[(b + i) % count] for i in range(1, count - ahead))
    return ahead if ahead == 0 or going <= back else ahead - count


class ProbabilityCanvas(QWidget):
    """The drawing of the view; ``segments_marked(segments, add)`` with a click or a drag, and
    ``menu_requested(segment or 0, where)`` with the right button."""

    segments_marked = Signal(list, bool)
    menu_requested = Signal(int, QPoint)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("probability_view")
        self.setMinimumSize(200, 160)
        self.setMouseTracking(True)
        self.section: list[tuple[float, float]] = []
        self.values: list[float] = []
        self.datum = "pressure"
        self.units = "metric_kpa"
        self.options = None
        self.chosen: set[int] = set()
        self.ends_text: list[str] = []
        self.empty_text = ""
        self.grayscale = False
        self._polygons: list[QPolygonF] = []
        #: the boxes of the values written, as they were last painted
        self.label_boxes: list[QRectF] = []
        #: the drag in course: (first segment, how many from it, whether it adds), or None
        self._drag: tuple[int, int, bool] | None = None

    # -------------------------------------------------------- the frame
    def _frame(self):
        points = list(self.section)
        if self.options is not None and self.section:
            lengths = bar_lengths(self.values, self.options, self.section)
            sign = 1.0 if self.options.outward else -1.0
            for (a, b, n), length in zip(segment_geometry(self.section), lengths):
                for p in (a, b):
                    points.append((p[0] + sign * n[0] * length, p[1] + sign * n[1] * length))
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        width, height = max(xs) - min(xs) or 1.0, max(ys) - min(ys) or 1.0
        scale = min((self.width() - 2 * MARGIN) / width, (self.height() - 2 * MARGIN) / height)
        scale = max(scale, 1e-6)
        cx, cy = (max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0
        return scale, cx, cy

    def to_screen(self, x: float, y: float, frame) -> QPointF:
        scale, cx, cy = frame
        return QPointF(self.width() / 2.0 + (x - cx) * scale, self.height() / 2.0 - (y - cy) * scale)

    # -------------------------------------------------------- painting
    def paintEvent(self, event) -> None:  # noqa: N802 (Qt API)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(theme_color("canvas_bg")))
        ink = QColor(theme_color("ink"))
        self._polygons = []
        self.label_boxes = []
        if not self.section:
            painter.setPen(QColor(theme_color("muted")))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.empty_text)
            painter.end()
            return
        frame = self._frame()
        outline = QPolygonF([self.to_screen(x, y, frame) for x, y in self.section])
        painter.setPen(QPen(ink, 1.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(outline)
        if self.options is not None and self.values:
            self._paint_bars(painter, frame, ink)
        elif self.empty_text:
            painter.setPen(QColor(theme_color("muted")))
            painter.drawText(self.rect().adjusted(8, 8, -8, -8), Qt.AlignmentFlag.AlignBottom
                             | Qt.AlignmentFlag.AlignHCenter, self.empty_text)
        painter.setPen(ink)
        font = QFont(painter.font())
        font.setBold(True)
        painter.setFont(font)
        for k, line in enumerate(self.ends_text):
            painter.drawText(QPointF(10, 18 + 16 * k), line)
        painter.end()

    def _colour(self) -> QColor:
        # spec 001, decision 59 (R01-28, RF-3): drawn at 3:1 on the canvas (the default blue had 2.49 on the dark one)
        colour = QColor(shown_colour(self.options.colour))
        if self.grayscale:
            grey = round(0.299 * colour.red() + 0.587 * colour.green() + 0.114 * colour.blue())
            colour = QColor(grey, grey, grey)
        return colour

    def _paint_bars(self, painter: QPainter, frame, ink: QColor) -> None:
        options = self.options
        lengths = bar_lengths(self.values, options, self.section)
        sign = 1.0 if options.outward else -1.0
        colour = self._colour()
        accent = QColor(theme_color("error"))
        finite = [(v, k) for k, v in enumerate(self.values) if v is not None and not math.isnan(v)]
        lowest = min(finite)[1] if finite else None
        highest = max(finite)[1] if finite else None
        marked = self.chosen if self._drag is None else (
            set(self._dragged()) | (self.chosen if self._drag[2] else set()))
        tips = []
        for k, ((a, b, n), length) in enumerate(zip(segment_geometry(self.section), lengths)):
            ends = [a, b, (b[0] + sign * n[0] * length, b[1] + sign * n[1] * length),
                    (a[0] + sign * n[0] * length, a[1] + sign * n[1] * length)]
            polygon = QPolygonF([self.to_screen(x, y, frame) for x, y in ends])
            self._polygons.append(polygon)
            chosen = (k + 1) in marked
            pen_colour = accent if chosen else colour
            if length > 0.0:
                brush = QBrush(Qt.BrushStyle.NoBrush)
                if options.fill:
                    fill = QColor(pen_colour)
                    fill.setAlpha(110)
                    brush = QBrush(fill)
                elif options.hatch:
                    brush = QBrush(pen_colour, Qt.BrushStyle.BDiagPattern)
                painter.setBrush(brush)
                painter.setPen(QPen(pen_colour, 1.2))
                painter.drawPolygon(polygon)
            if chosen:  # the segment chosen, in red (RF-16)
                painter.setPen(QPen(accent, 3.0))
                painter.drawLine(self.to_screen(*a, frame), self.to_screen(*b, frame))
            tips.append((self.to_screen((a[0] + b[0]) / 2 + sign * n[0] * length,
                                        (a[1] + b[1]) / 2 + sign * n[1] * length, frame),
                         QPointF(sign * n[0], -sign * n[1])))
        # the values over every bar, one for each run of segments that read the same (decision 54)
        texts = [value_text(value, self.datum, self.units) for value in self.values]
        for group in label_groups(texts) if options.values != "none" else ():
            if options.values == "min_max" and lowest not in group and highest not in group:
                continue
            k = middle_of(group, self.section)
            box = painter.fontMetrics().boundingRect(texts[k]).adjusted(-3, -2, 3, 2)
            at, away = tips[k]
            for step in range(LABEL_STEPS + 1):  # further along the bar while it would cover another value
                box.moveCenter((at + away * (step * LABEL_STEP)).toPoint())
                if not any(QRectF(box).intersects(other) for other in self.label_boxes):
                    break
            else:
                box.moveCenter(at.toPoint())
            self.label_boxes.append(QRectF(box))
            painter.setPen(QPen(ink, 1.0))
            painter.setBrush(QColor(theme_color("canvas_bg")))
            painter.drawRect(box)
            painter.drawText(box, Qt.AlignmentFlag.AlignCenter, texts[k])
        painter.setBrush(Qt.BrushStyle.NoBrush)

    # -------------------------------------------------------- choosing a segment (RF-16)
    def segment_at(self, point: QPointF) -> int | None:
        """The segment (from 1) whose bar or side is under ``point``, within 6 pixels."""

        if not self.section:
            return None
        for k, polygon in enumerate(self._polygons):
            if polygon.containsPoint(point, Qt.FillRule.OddEvenFill):
                return k + 1
        frame = self._frame()
        best, nearest = None, 6.0
        for k, (a, b, _n) in enumerate(segment_geometry(self.section)):
            p, q = self.to_screen(*a, frame), self.to_screen(*b, frame)
            dx, dy = q.x() - p.x(), q.y() - p.y()
            length2 = dx * dx + dy * dy or 1.0
            t = max(0.0, min(1.0, ((point.x() - p.x()) * dx + (point.y() - p.y()) * dy) / length2))
            distance = math.hypot(point.x() - (p.x() + t * dx), point.y() - (p.y() + t * dy))
            if distance <= nearest:
                best, nearest = k + 1, distance
        return best

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if event.button() == Qt.MouseButton.LeftButton:
            segment = self.segment_at(event.position())
            if segment is not None:
                self._drag = (segment, 0, bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier))
                self.update()
        super().mousePressEvent(event)

    def _dragged(self) -> list[int]:
        """The segments the drag in course goes over, in its order."""

        first, steps, _ = self._drag
        count = len(self.section)
        way = 1 if steps >= 0 else -1
        return [(first - 1 + way * i) % count + 1 for i in range(min(abs(steps), count - 1) + 1)]

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 (Qt API)
        """Decision 53: the drag goes on to the segment under the pointer, by the shorter way round from the last one (a
        quick movement skips some), so going back takes them away."""

        if self._drag is not None and event.buttons() & Qt.MouseButton.LeftButton:
            segment = self.segment_at(event.position())
            if segment is not None:
                first, steps, add = self._drag
                count = len(self.section)
                steps += way_round((first - 1 + steps) % count, segment - 1, self.section)
                self._drag = (first, max(1 - count, min(count - 1, steps)), add)
                self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if self._drag is not None and event.button() == Qt.MouseButton.LeftButton:
            segments, add = self._dragged(), self._drag[2]
            self._drag = None
            self.segments_marked.emit(segments, add)
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event) -> None:  # noqa: N802 (Qt API)
        self.menu_requested.emit(self.segment_at(QPointF(event.pos())) or 0, event.globalPos())
        event.accept()


class ProbabilityPage(QWidget):
    """The page of the selector; ``refresh()`` draws what the window says (``probability_data``)."""

    key = "probability"

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__()
        self.host = host
        self.views: list = []
        self.canvas = ProbabilityCanvas()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)
        self.canvas.segments_marked.connect(lambda segments, add: host.choose_probability_segments(segments, add))
        self.canvas.menu_requested.connect(lambda segment, where: host.probability_menu(segment, where))

    def active_view(self):
        return None

    def refresh(self, force: bool = False) -> None:
        host = self.host
        project = host.document.project
        section = project.section("section")
        canvas = self.canvas
        canvas.section = [tuple(v) for v in section.vertices] if section is not None else []
        canvas.units = project.units
        state = host.probability_state
        canvas.datum = state.datum
        canvas.chosen = set(state.segments)
        canvas.grayscale = host.display().grayscale
        view = host.probability_data()
        if view is None:
            canvas.values, canvas.options, canvas.ends_text = [], None, []
            canvas.empty_text = host.probability_reason()
        else:
            canvas.values = [row["value"] for row in view["segments"]]
            canvas.options = project.section("views").probability
            canvas.empty_text = ""
            near, far = view["ends"]["near"], view["ends"]["far"]
            canvas.ends_text = [
                tr("Near End Wedge Probability of Failure = {value}").format(value=_probability(near)),
                tr("Far End Wedge Probability of Failure = {value}").format(value=_probability(far))]
        canvas.update()


def _probability(row: dict) -> str:
    return "—" if row["valid"] == 0 and row["samples"] == 0 else f"{row['probability_of_failure']:.3f}"
