# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The view of the section (spec 002, RF-19, RF-23 to RF-25, RF-35; plan, «La vista de la sección es
un QWidget pintado con QPainter»).

It draws what the window gives it — the section, the ground and the truncation surfaces (spec 006, RF-25), the
points of the water pressure grid (spec 007, RF-15) and the pressure it gives, in colour under the rest with its
legend at the right (spec 007, RF-27), the
polyline being drawn, the vertices chosen, the points where a refused section or surface crosses — over a grid,
with Y up. The wheel zooms about the
cursor, the middle button drags the drawing, «Zoom All» frames the section and «View Limits...» a
rectangle. It never edits the model: a click, a window drawn with the mouse or Enter are signals the
window passes to the drawing command running (``gui.section_commands``), with the point already
snapped by the snap engine of OGR-GUI (``ogr_ui.canvas.SnapEngine``).

Until spec 011 brings the selector of views, this is the central widget of the window; it does not
rely on being so.
"""

from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from ogr_ui.canvas import SnapEngine, SnapKind, SnapSettings, SnapShape
from ogr_ui.canvas.snap_engine import SnapPoint
from ogr_ui.themes import current_theme, theme_color

#: the rectangle a view with nothing to show frames (metres)
EMPTY_FRAME = (-10.0, -10.0, 10.0, 10.0)
#: the room left around what is framed, as a fraction of its size
MARGIN = 0.1
#: spec 007, RF-27: the opacity of the colour of the water pressure, so that the grid below and the points above show
WATER_OPACITY = 0.55
#: and the room its legend takes at the right of the view (pixels)
WATER_LEGEND = (112, 240, 8)
#: one notch of the wheel zooms by this factor
WHEEL_STEP = 1.2
#: spec 002, RF-39 (R01-35): the annotations whose vertices and segments points snap to
SNAPPED_KINDS = ("line", "polyline", "polygon", "rectangle")
#: a press that moves more than this (pixels) draws a window instead of picking a point
DRAG_PX = 4
#: a click this near a vertex (pixels) is on it
PICK_PX = 8
#: the automatic grid: 1, 2 or 5 × 10ᵏ, with at least this many pixels between lines (plan, «Rejilla»)
AUTO_GRID_PX = 40
#: a grid whose lines would be closer than this (pixels) is not drawn (RF-23)
HIDDEN_GRID_PX = 4
#: spec 011, RF-3: the height of the ruler at the top (the one at the left is 2.4 times as wide), and the least room
#: between two values written, in pixels
RULER_PX = 18.0
RULER_LABEL_PX = 60.0
#: spec 006, RF-25: the ground surface, a green with a contrast of 3:1 or more on the canvas of each theme (the
#: WCAG 2.1 minimum for graphics, as the state colours of OGR-CoreBlock); the truncation surface is dashed in
#: the colour «caution» of the theme
GROUND_COLOURS = {"light": "#007a5a", "dark": "#3ddc97"}


def distance_to_polyline(points, x: float, y: float, closed: bool = False) -> float:
    """Spec 002, decision 34 (R01-09, RF-5): how far (x, y) is from the polyline ``points`` (closed: its last point
    joins its first), in its units; infinite without points."""

    count = len(points)
    if count == 0:
        return math.inf
    if count == 1:
        return math.hypot(x - points[0][0], y - points[0][1])
    best = math.inf
    for i in range(count if closed else count - 1):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % count]
        dx, dy = x1 - x0, y1 - y0
        length = dx * dx + dy * dy
        t = 0.0 if length == 0.0 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length))
        best = min(best, math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)))
    return best


def inside_polygon(points, x: float, y: float) -> bool:
    """Whether (x, y) is inside the polygon ``points`` (even-odd rule)."""

    inside = False
    count = len(points)
    for i in range(count):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % count]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def ground_colour(theme: str | None = None) -> str:
    """The colour of the ground surface in ``theme`` (the current one by default)."""

    theme = theme or current_theme()
    return GROUND_COLOURS.get(theme, GROUND_COLOURS["light"])


class SectionView(QWidget):
    """The drawing of the section. World coordinates are metres (internal units)."""

    #: the snapped point under the cursor
    cursor_moved = Signal(float, float)
    #: a left click, at the snapped point
    picked = Signal(float, float)
    #: a window drawn with the left button (x0, y0, x1, y1), in metres
    window_picked = Signal(float, float, float, float)
    #: Enter pressed in the view
    finished = Signal()
    #: spec 010, RF-10: the right button at a point of the section (x, y) and where on the screen
    context_requested = Signal(float, float, object)
    #: spec 011, RF-20: the cursor moved with the left button down (the pencil), at the world point
    dragged = Signal(float, float)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("section_view")
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(200, 150)
        #: what is drawn
        self.section: tuple = ()
        #: spec 006: the vertices of the ground surface and of the truncation surface, and whether this is closed
        self.ground: tuple = ()
        self.truncation: tuple = ()
        self.truncation_closed = False
        #: spec 007, RF-15: the points of the water pressure grid and, when the user wants them, their values
        self.water_points: tuple = ()
        self.water_labels: tuple = ()
        #: spec 007, RF-27: the pressure of the grid as an image over a rectangle of the section, None when not shown
        self.water_image: QImage | None = None
        self.water_box: tuple | None = None
        self.water_legend = None
        self.preview: list = []
        #: spec 009, RF-1, RF-2: what the view is — the section, or one of the two support designers — and what the
        #: designer draws (``support_drawing.Scene``), None in the section
        self.mode = "section"
        self.scene = None
        self.selected: set[int] = set()
        self.markers: list = []
        self.empty_text = ""
        #: spec 011, RF-18: the data tip shown now
        self.tip_text = ""
        #: spec 011, RF-19: every colour in grays
        self.grayscale = False
        #: spec 011, RF-20, RF-21: the annotations of this view ((index, annotation)), the one chosen, the one being
        #: dragged ((index, annotation) as it goes), the folder of the project (images by their relative path), the
        #: length unit of the project ((shown, symbol), for the rulers and the dimensions) and who hears the mouse on
        #: an annotation (the window)
        self.annotations: list = []
        self.chosen_annotation = None
        self.dragging = None
        self.annotation_folder = None
        self.length_unit = (lambda value: value, "m")
        self.hook = None
        self._hooked = False
        #: spec 011, RF-3: the rulers
        self.rulers = True
        #: the snapped point under the cursor and how it was snapped
        self.cursor: SnapPoint | None = None
        self.snap_kind = SnapKind.NONE
        self.extension_lines: list = []
        #: draw a line from the last point of ``preview`` to the cursor
        self.rubber = False
        #: whether a press and drag draws a window (choosing vertices)
        self.windows_enabled = False
        #: spec 011, RF-28: the points are taken where they are clicked, without snapping, and the numbered points of the
        #: command running ((x, y, text))
        self.free_points = False
        self.labels: list = []
        #: spec 002, RF-39: the vertices and the segments of the annotations that points snap to, and the list they
        #: were taken from
        self._guides = None
        self._guides_of = None
        self.engine = SnapEngine(SnapSettings(snap=True, ortho=False, osnap=False))
        #: the grid (RF-23): shown, «dots» or «lines», spacing (None: automatic) and colour (None: the theme's)
        self.grid_visible = True
        self.grid_style = "lines"
        self.grid_spacing: float | None = None
        self.grid_colour: str | None = None
        # the transform: pixels per metre and the world point at the centre of the widget
        self.scale = 1.0
        self.centre = (0.0, 0.0)
        self._frame = EMPTY_FRAME
        self._auto_frame = True
        self._pan_from: QPointF | None = None
        self._press: QPointF | None = None
        self._band: QRectF | None = None

    # -------------------------------------------------------- what to show

    def set_section(self, vertices) -> None:
        """The section to draw (a tuple of points, empty for none); the view frames it when it has
        not been zoomed or moved by hand since it was last framed."""

        self.section = tuple(vertices)
        self.markers = []
        if self._auto_frame:
            self.fit()
        self.update()

    def set_boundaries(self, ground, truncation, truncation_closed: bool) -> None:
        """Spec 006, RF-25: the surfaces to draw (tuples of points, empty for none)."""

        self.ground, self.truncation = tuple(ground), tuple(truncation)
        self.truncation_closed = bool(truncation_closed)
        if self._auto_frame:
            self.fit()
        self.update()

    def set_water_grid(self, points, labels=()) -> None:
        """Spec 007, RF-15: the points (x, y) of the water pressure grid, and their values written with their unit
        (empty: not shown)."""

        points, labels = tuple(points), tuple(labels)
        if (points, labels) != (self.water_points, self.water_labels):
            moved = points != self.water_points
            self.water_points, self.water_labels = points, labels
            if moved and self._auto_frame:
                self.fit()
            self.update()

    def set_water_pressure(self, field: dict | None) -> None:
        """Spec 007, RF-27: the pressure of the grid to colour, or None. ``field``: ``box`` (x0, y0, x1, y1) in m,
        ``colours`` (rows, columns) of ``#rrggbb`` strings from the top row down, "" where there is nothing (inside
        the excavation), and the legend: ``vmin``, ``vmax``, ``colour`` (value → colour), ``bands``, ``labels``
        and ``title``."""

        if field is None:
            self.water_image, self.water_box = None, None
            if self.water_legend is not None:
                self.water_legend.hide()
            self.update()
            return
        colours = field["colours"]
        rows, columns = len(colours), len(colours[0]) if colours else 0
        image = QImage(max(columns, 1), max(rows, 1), QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.transparent)
        cache: dict[str, int] = {}
        for row, line in enumerate(colours):
            for column, colour in enumerate(line):
                if colour:
                    rgba = cache.get(colour)
                    if rgba is None:
                        rgba = cache[colour] = QColor(colour).rgba()
                    image.setPixel(column, row, rgba)
        self.water_image, self.water_box = image, tuple(field["box"])
        if self.water_legend is None:
            from ogr_ui.widgets.legend import ColourScaleLegend

            self.water_legend = ColourScaleLegend(self)
            self.water_legend.setObjectName("water_pressure_legend")
        self.water_legend.configure(field["vmin"], field["vmax"], field["colour"], title=field["title"],
                                    bands=field["bands"], labels=field["labels"])
        self._place_legend()
        self.water_legend.show()
        self.update()

    def _place_legend(self) -> None:
        if self.water_legend is None:
            return
        width, height, gap = WATER_LEGEND
        top = gap + (int(RULER_PX) if self.rulers else 0)  # below the ruler at the top (spec 011, RF-3)
        height = max(120, min(height, self.height() - top - gap))
        self.water_legend.setGeometry(self.width() - width - gap, top, width, height)

    # -------------------------------------------------------- the transform

    def to_screen(self, x: float, y: float) -> QPointF:
        return QPointF(self.width() / 2.0 + (x - self.centre[0]) * self.scale,
                       self.height() / 2.0 - (y - self.centre[1]) * self.scale)

    def to_world(self, point) -> tuple[float, float]:
        return (self.centre[0] + (point.x() - self.width() / 2.0) / self.scale,
                self.centre[1] - (point.y() - self.height() / 2.0) / self.scale)

    def pick_tolerance(self) -> float:
        """How near (metres) a click must be to a vertex to be on it: :data:`PICK_PX` pixels."""

        return PICK_PX / self.scale

    def visible_rect(self) -> tuple[float, float, float, float]:
        """(x min, y min, x max, y max) of what the view shows, in metres."""

        x0, y1 = self.to_world(QPointF(0.0, 0.0))
        x1, y0 = self.to_world(QPointF(float(self.width()), float(self.height())))
        return x0, y0, x1, y1

    def _apply_frame(self) -> None:
        x0, y0, x1, y1 = self._frame
        w, h = max(x1 - x0, 1e-9), max(y1 - y0, 1e-9)
        width, height = max(self.width(), 1), max(self.height(), 1)
        self.scale = min(width / w, height / h)
        self.centre = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)

    def show_rect(self, x0: float, y0: float, x1: float, y1: float) -> None:
        """RF-25: the view contains the rectangle (in both directions of the window), centred on it."""

        self._frame = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        self._auto_frame = False
        self._apply_frame()
        self.update()

    def fit(self) -> None:
        """RF-35, «Zoom All»: frame the section and what is being drawn, with a margin."""

        points = list(self.section) + list(self.preview) + list(self.ground) + list(self.truncation)
        points += list(self.water_points)  # spec 007, RF-15: the grid is part of the model shown
        if self.scene is not None:  # spec 009: the wedges and the bolts of a designer
            points += list(self.scene.extent())
        for _index, annotation in self.annotations:  # spec 011, decision 72: and what is traced
            if not annotation.hidden:
                points += self._annotation_extent(annotation)
        if points:
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
            size = max(x1 - x0, y1 - y0, 1e-6)
            dx, dy = MARGIN * size, MARGIN * size
            self._frame = (x0 - dx, y0 - dy, x1 + dx, y1 + dy)
        else:
            self._frame = EMPTY_FRAME
        self._auto_frame = True
        self._apply_frame()
        self.update()

    @staticmethod
    def _annotation_extent(annotation) -> list:
        if annotation.kind != "image":
            return list(annotation.points)
        from ogr_infrablock.gui.annotations import image_box

        return list(image_box(annotation).corners())

    def follow(self, points) -> None:
        """Spec 002, decision 32 (Revision 01, R01-09, RF-3): when the last of ``points`` (what a command is drawing) is
        out of the view, centre the view on the rectangle round ``points``, at the same scale if it fits there with the
        margin of :meth:`fit` and further out if not; never closer. What is already shown keeps the view. The frame
        becomes what is shown, so a new size keeps it; whether the view frames itself (``_auto_frame``) stays."""

        if not points or self.width() <= 0 or self.height() <= 0:
            return
        x0, y0, x1, y1 = self.visible_rect()
        px, py = points[-1]
        if x0 <= px <= x1 and y0 <= py <= y1:
            return
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        low_x, high_x, low_y, high_y = min(xs), max(xs), min(ys), max(ys)
        size = max(high_x - low_x, high_y - low_y, 1e-6)
        width, height = (high_x - low_x) + 2.0 * MARGIN * size, (high_y - low_y) + 2.0 * MARGIN * size
        self.scale = min(self.scale, self.width() / max(width, 1e-9), self.height() / max(height, 1e-9))
        self.centre = ((low_x + high_x) / 2.0, (low_y + high_y) / 2.0)
        self._frame = self.visible_rect()
        self.update()

    def zoom_at(self, at, factor: float) -> None:
        """Zoom by ``factor`` keeping the world point under ``at`` (screen) where it is."""

        before = self.to_world(at)
        self.scale *= factor
        after = self.to_world(at)
        self.centre = (self.centre[0] + before[0] - after[0], self.centre[1] + before[1] - after[1])
        self._auto_frame = False
        self.update()

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().resizeEvent(event)
        self._place_legend()
        if self._auto_frame:
            self._apply_frame()  # what was framed stays framed in the new size
        self.update()

    # -------------------------------------------------------- the grid (RF-23)

    def grid_step(self) -> float:
        """The spacing of the grid in metres: the one given, or the first of 1, 2, 5 × 10ᵏ with at
        least :data:`AUTO_GRID_PX` pixels between lines."""

        if self.grid_spacing:
            return float(self.grid_spacing)
        raw = AUTO_GRID_PX / self.scale
        power = 10.0 ** math.floor(math.log10(raw))
        for step in (1.0, 2.0, 5.0, 10.0):
            if step * power >= raw:
                return step * power
        return 10.0 * power

    def grid_shown(self) -> bool:
        """Whether the grid is drawn: on, and its lines no closer than :data:`HIDDEN_GRID_PX`."""

        return self.grid_visible and self.grid_step() * self.scale >= HIDDEN_GRID_PX

    def grid_pen_colour(self) -> QColor:
        return QColor(self.grid_colour or theme_color("grid_minor"))

    # -------------------------------------------------------- snapping (RF-24)

    def snap_shapes(self) -> list:
        shapes = []
        if self.section:
            shapes.append(SnapShape.polyline([SnapPoint(*p) for p in self.section], closed=True))
        if self.ground:
            shapes.append(SnapShape.polyline([SnapPoint(*p) for p in self.ground], closed=False))
        if self.truncation:
            shapes.append(SnapShape.polyline([SnapPoint(*p) for p in self.truncation], closed=self.truncation_closed))
        if self.preview:
            shapes.append(SnapShape.polyline([SnapPoint(*p) for p in self.preview], closed=False))
        return shapes

    def _guide_arrays(self) -> tuple:
        """The vertices (n, 2) and the ends (m, 4) of the segments of the lines, polylines, polygons and rectangles
        shown in this view, made once for each list of annotations."""

        if self._guides_of is not self.annotations:
            vertices, segments = [], []
            for _index, annotation in self.annotations:
                if annotation.hidden or annotation.kind not in SNAPPED_KINDS:
                    continue
                points = list(annotation.points)
                if annotation.kind == "rectangle":
                    (x0, y0), (x1, y1) = points
                    points = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                vertices += points
                if annotation.kind in ("polygon", "rectangle"):
                    points = points + points[:1]
                segments += [(*a, *b) for a, b in zip(points, points[1:])]
            self._guides = (np.array(vertices, float).reshape(-1, 2), np.array(segments, float).reshape(-1, 4))
            self._guides_of = self.annotations
        return self._guides

    def guide_shape(self, world: tuple[float, float]) -> SnapShape | None:
        """Spec 002, RF-39: the vertices and the segments of the annotations near ``world`` for the snap engine, or None:
        only what it could snap to, as a drawing of guides may have thousands and the engine looks at each one."""

        vertices, segments = self._guide_arrays()
        if not len(vertices):
            return None
        settings, (x, y) = self.engine.settings, world
        reach = max(settings.vertex_tolerance_px, settings.line_tolerance_px,
                    3.0 * settings.extension_tolerance_px) / self.scale
        near = vertices[np.hypot(vertices[:, 0] - x, vertices[:, 1] - y) <= reach]
        ax, ay, bx, by = segments.T
        in_x = (np.minimum(ax, bx) - reach <= x) & (x <= np.maximum(ax, bx) + reach)
        in_y = (np.minimum(ay, by) - reach <= y) & (y <= np.maximum(ay, by) + reach)
        # with ORTHO the engine looks for the segment that crosses the axis, which may be far along the other axis
        found = segments[(in_x | in_y) if settings.ortho else (in_x & in_y)]
        if not len(near) and not len(found):
            return None
        return SnapShape(tuple(SnapPoint(*p) for p in near.tolist()),
                         tuple((SnapPoint(p[0], p[1]), SnapPoint(p[2], p[3])) for p in found.tolist()))

    def snapped(self, world: tuple[float, float]) -> SnapPoint:
        """The point the engine gives for ``world`` with the indicators as they are; the grid is
        snapped to only while it is drawn."""

        if self.free_points:
            self.snap_kind, self.extension_lines = SnapKind.NONE, []
            return SnapPoint(*world)
        shapes = self.snap_shapes()
        guides = self.guide_shape(world)
        if guides is not None:
            shapes.append(guides)
        settings = self.engine.settings
        step = self.grid_step()
        settings.grid_h = settings.grid_v = step
        keep = settings.grid_tolerance_px
        if not self.grid_shown():
            settings.grid_tolerance_px = 0.0
        try:
            result = self.engine.resolve(SnapPoint(*world), shapes, self.scale)
        finally:
            settings.grid_tolerance_px = keep
        self.snap_kind = result.kind
        self.extension_lines = list(result.extension_lines)
        return result.point

    def set_reference(self, point) -> None:
        """The point ORTHO locks to (the last vertex drawn), or None."""

        self.engine.set_reference(None if point is None else SnapPoint(*point))

    # -------------------------------------------------------- the mouse and the keys

    def wheelEvent(self, event) -> None:  # noqa: N802 (Qt API)
        notches = event.angleDelta().y() / 120.0
        if notches:
            self.zoom_at(event.position(), WHEEL_STEP ** notches)
        event.accept()

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        self.setFocus()
        if (event.button() == Qt.MouseButton.LeftButton and self.hook is not None
                and self.hook.annotation_press(self, event.position())):
            self._hooked = True  # spec 011, RF-21: an annotation chosen, and its drag
            event.accept()
            return
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_from = event.position()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._press = event.position()
            self._band = None
        event.accept()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 (Qt API)
        at = event.position()
        if self._hooked:
            self.hook.annotation_move(self, at)
            return
        if self._press is not None and not self.windows_enabled and event.buttons() & Qt.MouseButton.LeftButton:
            world = self.to_world(at)
            self.dragged.emit(world[0], world[1])  # spec 011, RF-20: the pencil
        if self._pan_from is not None:
            dx, dy = at.x() - self._pan_from.x(), at.y() - self._pan_from.y()
            self.centre = (self.centre[0] - dx / self.scale, self.centre[1] + dy / self.scale)
            self._pan_from = at
            self._auto_frame = False
        if self._press is not None and self.windows_enabled:
            if (at - self._press).manhattanLength() > DRAG_PX:
                self._band = QRectF(self._press, at).normalized()
        self.cursor = self.snapped(self.to_world(at))
        self.cursor_moved.emit(self.cursor.x, self.cursor.y)
        self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if self._hooked and event.button() == Qt.MouseButton.LeftButton:
            self._hooked = False
            self.hook.annotation_release(self, event.position())
            event.accept()
            return
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_from = None
        elif event.button() == Qt.MouseButton.LeftButton and self._press is not None:
            band, self._band, self._press = self._band, None, None
            if band is not None:
                x0, y1 = self.to_world(band.topLeft())
                x1, y0 = self.to_world(band.bottomRight())
                self.window_picked.emit(x0, y0, x1, y1)
            else:
                point = self.snapped(self.to_world(event.position()))
                self.picked.emit(point.x, point.y)
        self.update()
        event.accept()

    def mouseDoubleClickEvent(self, event) -> None:  # noqa: N802 (Qt API)
        """Spec 011, RF-21: a double click on an annotation opens its format; spec 009, decision 34 (R01-08, RF-2): on
        an item of the support of a designer, its dialog (``double_click``, the window's, says whether it took it)."""

        if self.hook is not None and self.hook.annotation_double(self, event.position()):
            event.accept()
            return
        handler = getattr(self, "double_click", None)
        if event.button() == Qt.MouseButton.LeftButton and handler is not None:
            x, y = self.to_world(event.position())
            if handler(float(x), float(y)):
                self._press = None
                event.accept()
                return
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event) -> None:  # noqa: N802 (Qt API)
        """Spec 010, RF-10: the point of the section under the right button, for the window's menu of a wedge; spec
        011, RF-21: the menu of an annotation first."""

        if self.hook is not None and self.hook.annotation_menu(self, QPointF(event.pos()), event.globalPos()):
            event.accept()
            return
        x, y = self.to_world(QPointF(event.pos()))
        self.context_requested.emit(float(x), float(y), event.globalPos())
        event.accept()

    def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if self.hook is not None and self.hook.annotation_key(event.key()):
            event.accept()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.finished.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802 (Qt API)
        self.cursor = None
        self.update()
        super().leaveEvent(event)

    # -------------------------------------------------------- painting

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt API)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(theme_color("canvas_bg")))
        if self.grid_shown():
            self._paint_grid(painter)
        self._paint_annotations(painter, images=True)
        self._paint_water_pressure(painter)
        ink = QColor(theme_color("ink"))
        accent = QColor(theme_color("accent"))
        if self.section:
            polygon = QPolygonF([self.to_screen(x, y) for x, y in self.section])
            fill = QColor(ink)
            fill.setAlpha(24)
            if self.over_image():
                painter.setPen(self.halo_pen())
                painter.drawPolygon(polygon)
                for vertex in polygon:
                    painter.drawRect(QRectF(vertex.x() - 2.5, vertex.y() - 2.5, 5.0, 5.0))
            painter.setBrush(fill)
            painter.setPen(QPen(ink, 1.6))
            painter.drawPolygon(polygon)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for index, (x, y) in enumerate(self.section):
                at = self.to_screen(x, y)
                chosen = index in self.selected
                painter.setPen(QPen(accent if chosen else ink, 1.2))
                painter.setBrush(accent if chosen else Qt.BrushStyle.NoBrush)
                size = 7.0 if chosen else 5.0
                painter.drawRect(QRectF(at.x() - size / 2, at.y() - size / 2, size, size))
            painter.setBrush(Qt.BrushStyle.NoBrush)
        elif self.empty_text and not self.preview:
            painter.setPen(QColor(theme_color("muted")))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.empty_text)
        self._paint_boundaries(painter)
        self._paint_water_grid(painter)
        if self.scene is not None:
            from ogr_infrablock.gui.support_drawing import paint_scene

            paint_scene(painter, self, self.scene)
        self._paint_annotations(painter, images=False)
        if self.preview:
            path = QPainterPath(self.to_screen(*self.preview[0]))
            for x, y in self.preview[1:]:
                path.lineTo(self.to_screen(x, y))
            if self.over_image():
                painter.setPen(self.halo_pen())
                painter.drawPath(path)
            painter.setPen(QPen(accent, 1.6))
            painter.drawPath(path)
            for x, y in self.preview:
                at = self.to_screen(x, y)
                painter.drawRect(QRectF(at.x() - 2.5, at.y() - 2.5, 5.0, 5.0))
            if self.rubber and self.cursor is not None:
                painter.setPen(QPen(accent, 1.0, Qt.PenStyle.DashLine))
                painter.drawLine(self.to_screen(*self.preview[-1]), self.to_screen(self.cursor.x, self.cursor.y))
        self._paint_markers(painter)
        self._paint_labels(painter, accent)
        self._paint_snap(painter, accent)
        if self._band is not None:
            painter.setPen(QPen(accent, 1.0, Qt.PenStyle.DashLine))
            band_fill = QColor(accent)
            band_fill.setAlpha(30)
            painter.setBrush(band_fill)
            painter.drawRect(self._band)
        if self.rulers:
            self._paint_rulers(painter)
        painter.end()

    def _paint_labels(self, painter: QPainter, accent: QColor) -> None:
        """Spec 011, RF-28: the numbered points marked on an image: a cross, so that the point itself is seen, over
        its halo (decision 72)."""

        font = QFont(painter.font())
        font.setBold(True)
        for x, y, text in self.labels:
            at = self.to_screen(x, y)
            mark = QPainterPath()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                mark.moveTo(at + QPointF(3 * dx, 3 * dy))
                mark.lineTo(at + QPointF(12 * dx, 12 * dy))
            number = QPainterPath()
            number.addText(at + QPointF(8.0, -8.0), font, text)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(self.halo_pen())
            painter.drawPath(mark)
            painter.drawPath(number)
            painter.setPen(QPen(accent, 1.6))
            painter.drawPath(mark)
            painter.fillPath(number, accent)

    def over_image(self) -> bool:
        """Whether an image is shown in this view: what is traced over it needs its halo."""

        return any(annotation.kind == "image" and not annotation.hidden for _, annotation in self.annotations)

    @staticmethod
    def halo_pen() -> QPen:
        """Spec 011, decision 72: the wide stroke in the colour of the canvas under a line over an image. The lines
        are chosen to be read on the canvas: in the dark theme they are light, and are lost on a scanned plan."""

        return QPen(QColor(theme_color("canvas_bg")), 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin)

    def _paint_annotations(self, painter: QPainter, images: bool) -> None:
        """Spec 011, RF-20, RF-21: the annotations of this view, the one being dragged where it goes, and the control
        points of the one chosen. Decision 72: the ``images`` first, under the section and the rest of the model, so
        that what is traced over them shows; the control points of one, over it."""

        from ogr_infrablock.gui.annotations import paint_annotation, paint_handles

        dragging = self.dragging
        for index, annotation in self.annotations:
            if dragging is not None and dragging[0] == index:
                annotation = dragging[1]
            if annotation.hidden:
                continue
            if annotation.kind == "image" and not images:
                if index == self.chosen_annotation:
                    paint_handles(painter, self, annotation)
                continue
            if images:
                if annotation.kind == "image":
                    paint_annotation(painter, self, annotation, self.length_unit, self.annotation_folder,
                                     self.shown_colour)
                continue
            paint_annotation(painter, self, annotation, self.length_unit, self.annotation_folder, self.shown_colour)
            if index == self.chosen_annotation:
                paint_handles(painter, self, annotation)

    def ruler_ticks(self, low: float, high: float, pixels: float) -> list[tuple[float, bool]]:
        """Spec 011, RF-3 (decision 7): the ticks of a ruler from ``low`` to ``high`` metres: every step of the grid,
        each with whether it is written (at least :data:`RULER_LABEL_PX` between two written)."""

        step = self.grid_step()
        if step <= 0.0 or high <= low:
            return []
        every = max(1, math.ceil(RULER_LABEL_PX / max(step * self.scale, 1e-9)))
        first, last = math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9)
        if last - first > 2000:
            return []
        return [(k * step, k % every == 0) for k in range(first, last + 1)]

    def _paint_rulers(self, painter: QPainter) -> None:
        """Spec 011, RF-3 (decision 7): a band at the top and one at the left, ticked at the grid and written in the
        length unit of the project."""

        from ogr_ui.numbers import format_number

        shown, symbol = self.length_unit
        band = QColor(theme_color("canvas_bg"))
        band.setAlpha(225)
        ink = QColor(theme_color("muted"))
        width, height = float(self.width()), float(self.height())
        x0, y0, x1, y1 = self.visible_rect()
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(band)
        painter.drawRect(QRectF(0.0, 0.0, width, RULER_PX))
        painter.drawRect(QRectF(0.0, 0.0, RULER_PX * 2.4, height))
        font = painter.font()
        if font.pointSizeF() > 0:
            font.setPointSizeF(max(6.5, font.pointSizeF() - 1.5))
        painter.setFont(font)
        painter.setPen(QPen(ink, 1.0))
        painter.drawLine(QPointF(0.0, RULER_PX), QPointF(width, RULER_PX))
        painter.drawLine(QPointF(RULER_PX * 2.4, 0.0), QPointF(RULER_PX * 2.4, height))
        # as many decimals as the step of the rulers needs in the unit shown
        step = abs(shown(self.grid_step()) - shown(0.0)) or 1.0
        decimals = max(0, min(6, -math.floor(math.log10(step) + 1e-9)))
        for value, written in self.ruler_ticks(x0, x1, width):
            at = self.to_screen(value, 0.0).x()
            painter.drawLine(QPointF(at, RULER_PX), QPointF(at, RULER_PX - (6.0 if written else 3.0)))
            if written:
                painter.drawText(QPointF(at + 2.0, RULER_PX - 6.0), format_number(shown(value), decimals))
        for value, written in self.ruler_ticks(y0, y1, height):
            at = self.to_screen(0.0, value).y()
            painter.drawLine(QPointF(RULER_PX * 2.4, at), QPointF(RULER_PX * 2.4 - (6.0 if written else 3.0), at))
            if written:
                painter.drawText(QPointF(2.0, at - 2.0), format_number(shown(value), decimals))
        painter.drawText(QPointF(2.0, RULER_PX - 5.0), symbol)
        painter.restore()

    def _paint_grid(self, painter: QPainter) -> None:
        step = self.grid_step()
        x0, y0, x1, y1 = self.visible_rect()
        colour = self.grid_pen_colour()
        i0, i1 = math.floor(x0 / step), math.ceil(x1 / step)
        j0, j1 = math.floor(y0 / step), math.ceil(y1 / step)
        if self.grid_style == "dots":
            painter.setPen(QPen(colour, 2.0))
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    painter.drawPoint(self.to_screen(i * step, j * step))
            return
        painter.setPen(QPen(colour, 1.0))
        for i in range(i0, i1 + 1):
            painter.drawLine(self.to_screen(i * step, y0), self.to_screen(i * step, y1))
        for j in range(j0, j1 + 1):
            painter.drawLine(self.to_screen(x0, j * step), self.to_screen(x1, j * step))

    def shown_colour(self, colour: str) -> QColor:
        """Spec 011, RF-19: ``colour``, or its gray when the view is in grayscale."""

        if self.grayscale:
            from ogr_infrablock.gui.view3d_pages import grey

            return QColor(grey(colour))
        return QColor(colour)

    def surface_pens(self) -> dict[str, QPen]:
        """Spec 006, RF-25 (B10): the pen of each surface — the ground continuous and thick, the truncation
        dashed in another colour —, distinct between them and from the section (ink, 1.6 px)."""

        ground = QPen(self.shown_colour(ground_colour()), 2.4)
        truncation = QPen(self.shown_colour(theme_color("caution")), 2.0, Qt.PenStyle.DashLine)
        return {"ground": ground, "truncation": truncation}

    def _paint_boundaries(self, painter: QPainter) -> None:
        pens = self.surface_pens()
        for key, points, closed in (("ground", self.ground, False),
                                    ("truncation", self.truncation, self.truncation_closed)):
            if not points:
                continue
            painter.setBrush(Qt.BrushStyle.NoBrush)
            path = QPainterPath(self.to_screen(*points[0]))
            for x, y in points[1:]:
                path.lineTo(self.to_screen(x, y))
            if closed:
                path.closeSubpath()
            if self.over_image():
                painter.setPen(self.halo_pen())
                painter.drawPath(path)
            painter.setPen(pens[key])
            painter.drawPath(path)
            dot = QPen(pens[key].color(), 1.2)
            painter.setPen(dot)
            for x, y in points:
                at = self.to_screen(x, y)
                painter.drawEllipse(at, 2.5, 2.5)

    def _paint_water_pressure(self, painter: QPainter) -> None:
        """Spec 007, RF-27: the pressure of the grid in colour over its rectangle, under the section and the points."""

        if self.water_image is None or self.water_box is None:
            return
        x0, y0, x1, y1 = self.water_box
        target = QRectF(self.to_screen(x0, y1), self.to_screen(x1, y0))
        painter.save()
        painter.setOpacity(WATER_OPACITY)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.drawImage(target, self.water_image)
        painter.restore()

    def _paint_water_grid(self, painter: QPainter) -> None:
        """Spec 007, RF-15: a triangle at each point of the water pressure grid, in the accent colour of the
        theme, with its value beside it when it is given."""

        if not self.water_points:
            return
        colour = self.shown_colour(theme_color("accent"))
        painter.setPen(QPen(colour, 1.2))
        fill = QColor(colour)
        fill.setAlpha(110)
        painter.setBrush(fill)
        for x, y in self.water_points:
            at = self.to_screen(x, y)
            painter.drawPolygon(QPolygonF([at + QPointF(0.0, -5.0), at + QPointF(4.5, 3.0), at + QPointF(-4.5, 3.0)]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.water_labels:
            painter.setPen(QColor(theme_color("ink")))
            for (x, y), text in zip(self.water_points, self.water_labels):
                painter.drawText(self.to_screen(x, y) + QPointF(6.0, -4.0), text)

    def _paint_markers(self, painter: QPainter) -> None:
        """RF-19: a cross where a refused section crosses itself."""

        if not self.markers:
            return
        painter.setPen(QPen(QColor(theme_color("error")), 2.4))
        for x, y in self.markers:
            at = self.to_screen(x, y)
            painter.drawLine(at + QPointF(-7, -7), at + QPointF(7, 7))
            painter.drawLine(at + QPointF(-7, 7), at + QPointF(7, -7))
            painter.drawEllipse(at, 10.0, 10.0)

    def _paint_snap(self, painter: QPainter, accent: QColor) -> None:
        if self.cursor is None:
            return
        at = self.to_screen(self.cursor.x, self.cursor.y)
        if self.extension_lines:
            painter.setPen(QPen(QColor(theme_color("error")), 1.0, Qt.PenStyle.DotLine))
            for a, b in self.extension_lines:
                painter.drawLine(self.to_screen(a.x, a.y), self.to_screen(b.x, b.y))
        painter.setPen(QPen(accent, 1.4))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.snap_kind == SnapKind.VERTEX:
            painter.drawRect(QRectF(at.x() - 6, at.y() - 6, 12, 12))
        elif self.snap_kind in (SnapKind.LINE, SnapKind.EXTENSION):
            painter.drawLine(at + QPointF(-6, -6), at + QPointF(6, 6))
            painter.drawLine(at + QPointF(-6, 6), at + QPointF(6, -6))
        elif self.snap_kind == SnapKind.GRID:
            painter.drawEllipse(at, 5.0, 5.0)
