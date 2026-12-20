# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the window hears of the mouse over a 3D view (spec 011, RF-7, RF-8, RF-10, RF-12, RF-14, RF-16; plan,
«Coordenadas, medida y rueda»).

A filter of the events of the canvas of each 3D view of OGR-CoreBlock: Shift or Ctrl with the wheel move the wedges
in large or small steps (RF-14, decision 21; the wheel alone still zooms); the cursor over a panel of the plan, the
front or the side gives its local coordinates on the status bar (RF-8, decision 14); while measuring, a click takes a
point (RF-16, decision 23) instead of turning the view. The right button opens the menu of the window: the commands of
OGR-CoreBlock and, over a wedge, «Scale Wedge [n]...», «Hide Wedge» and «Show All Wedges» (RF-12; spec 010, RF-10).
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QEvent, QObject, QPointF, Qt
from PySide6.QtWidgets import QMenu

from ogr_ui.i18n import tr

from ogr_infrablock.core.views.scene import nearest_on_screen, ray_plane, view_axes
from ogr_infrablock.gui.view3d_pages import number_of

#: the sources of the bolts that have a menu of their own (decision 59, R01-08: every bolt of the support)
BOLT_SOURCES = ("pattern", "spot", "end_pattern", "end_spot")

#: a measure snaps to a vertex this near the cursor, in pixels (decision 23)
SNAP_PX = 10.0
#: the steps of the separation with Shift and with Ctrl and the wheel (decision 21)
LARGE_STEP, SMALL_STEP = 0.10, 0.01
#: the groups of commands of OGR-CoreBlock in the menu of a 3D view (its «Hide block» and «Show all blocks» are the
#: window's own here, which keep the visibility of the panel)
CORE_GROUPS = (("view_perspective", "view_plan", "view_front", "view_side", "four_views"),
               ("zoom_fit", "zoom_fit_all", "previous_view"),
               ("show_context", "show_edges", "show_labels", "show_segments", "show_fields"),
               ("copy",))


def panel_at(canvas, pos: QPointF):
    """(key, view, rect, camera) of the panel of ``canvas`` under ``pos``, or None."""

    for key, view, rect in canvas.panels():
        if rect.contains(pos):
            camera = canvas.camera(key)
            return (key, camera.view if key == "single" and camera is not None else view, rect, camera)
    return None


def cursor_point(canvas, pos: QPointF):
    """The global point under ``pos`` in the plane of the screen through the centre of its panel, and the panel; None
    off the panels."""

    found = panel_at(canvas, pos)
    if found is None or found[3] is None:
        return None
    key, view, rect, camera = found
    from ogr_coreblock.ui.view3d.camera import ray

    origin, direction = ray(camera, pos.x() - rect.left(), pos.y() - rect.top(), rect.width(), rect.height())
    point = ray_plane(origin, direction, camera.focal, camera.direction)
    return None if point is None else (point, found)


def measure_point(host, canvas, pos: QPointF):
    """RF-16 (decision 23): the point a click takes: the vertex drawn nearest the cursor within :data:`SNAP_PX`, else
    the point of the wedge under it, else the point of the plane of the screen through the centre of its panel; the
    vertices and the wedge only of the classes the measure snaps to (decision 44)."""

    from ogr_coreblock.ui.view3d.camera import project

    found = panel_at(canvas, pos)
    if found is None or found[3] is None:
        return None
    key, view, rect, camera = found
    scene = host.scene()
    snap = host.view_state.snap  # change of 2026-12-11, decision 44: what the measure snaps to
    points = scene.snap_points(snap)
    # the wedges are drawn where the separation moved them
    moved = _moved_points(canvas, scene) if "wedges" in snap else np.zeros((0, 3))
    if len(moved):
        points = np.vstack([points, moved])
    if len(points):
        screen, depth = project(camera, points, rect.width(), rect.height())
        k = nearest_on_screen(screen, depth, pos.x() - rect.left(), pos.y() - rect.top(), SNAP_PX)
        if k is not None:
            return points[k]
    hit = canvas.block_at(pos) if "wedges" in snap else None
    if hit is not None:
        return np.asarray(hit[1], dtype=float)
    got = cursor_point(canvas, pos)
    return None if got is None else got[0]


def _moved_points(canvas, scene) -> np.ndarray:
    mesh = canvas.mesh
    if not mesh.count:
        return np.zeros((0, 3))
    return mesh.moved(canvas.offsets())


class ViewInput(QObject):
    """The filter of the events of the canvas of ``widget`` for ``host`` (the window)."""

    def __init__(self, host, widget) -> None:
        super().__init__(widget)
        self.host = host
        self.widget = widget
        canvas = widget.canvas
        canvas.installEventFilter(self)
        try:
            canvas.customContextMenuRequested.disconnect()
        except (RuntimeError, TypeError):
            pass
        canvas.customContextMenuRequested.connect(self.context_menu)

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        kind = event.type()
        if kind == QEvent.Type.Wheel:
            modifiers = event.modifiers()
            if modifiers & (Qt.KeyboardModifier.ShiftModifier | Qt.KeyboardModifier.ControlModifier):
                notches = event.angleDelta().y() / 120.0
                step = LARGE_STEP if modifiers & Qt.KeyboardModifier.ShiftModifier else SMALL_STEP
                if notches:
                    # forward moves the wedges into the excavation (the help of the reference program)
                    self.host.step_separation(-notches * step)
                event.accept()
                return True
        elif kind == QEvent.Type.MouseMove:
            self.host.show_view_coordinates(self.widget, event.position())
        elif kind == QEvent.Type.Leave:
            self.host.show_view_coordinates(self.widget, None)
        elif (kind == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton
              and self.host.measuring()):
            if self.widget.canvas.handle_at(event.position()) is not None:
                return False  # a click on a handle drags it and takes no point (decision 44)
            point = measure_point(self.host, self.widget.canvas, event.position())
            if point is not None:
                self.host.measure_click(point)
            event.accept()
            return True
        elif (kind == QEvent.Type.MouseButtonDblClick and event.button() == Qt.MouseButton.LeftButton
              and not self.host.measuring() and hasattr(self.host, "edit_bolt")):
            # spec 011, decision 59 (R01-08, RF-2): a double click right on a bolt opens its dialog; elsewhere the view
            # keeps it (it maximizes the panel, RF-7)
            bolt = self.bolt_at(event.position())
            if bolt is not None:
                self.host.edit_bolt(bolt)
                event.accept()
                return True
        elif kind == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape:
            if self.host.dragging():
                return False  # the view lets the handle go (OGR-CoreBlock)
            if self.host.measuring():
                self.host.end_measure()
            elif self.host.moving_spots():
                self.host.end_moving_spots()
            else:
                return False
            event.accept()
            return True
        return False

    def bolt_at(self, pos):
        """The bolt (``BoltSegment``) under ``pos`` and its segment (layer, index), or (None, None)."""

        segment = self.widget.segment_at(QPointF(pos))
        bolts = getattr(self.widget, "bolt_layers", {}).get(segment[0], []) if segment is not None else []
        if segment is not None and segment[1] < len(bolts):
            self._segment = segment
            return bolts[segment[1]]
        return None

    def context_menu(self, pos) -> None:
        """RF-7, RF-12 (spec 010, RF-10): the commands of OGR-CoreBlock and, over a wedge, those of the wedge."""

        widget = self.widget
        canvas = widget.canvas
        menu = QMenu(widget)
        # change of 2026-12-11 (decision 43), decision 59 (R01-08, RF-1): over a bolt, its own commands first
        bolt = self.bolt_at(pos)
        if bolt is not None and bolt.key[0] in BOLT_SOURCES:
            widget.set_segment_selection(*self._segment)
            self.host.fill_bolt_menu(menu, bolt)
            menu.addSeparator()
            key = None
        else:
            key = canvas.key_at(QPointF(pos))
        number = number_of(key or "")
        if key is not None:
            widget.set_selection(key)
        actions = widget.actions()
        if hasattr(widget, "_sync_actions"):
            widget._sync_actions()  # the commands say now what they can do (B6)
        for k, group in enumerate(CORE_GROUPS):
            if k:
                menu.addSeparator()
            for name in group:
                if name in actions:
                    menu.addAction(actions[name])
        menu.addSeparator()
        self.host.fill_view_menu(menu, number)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.menu = menu
        menu.popup(canvas.mapToGlobal(pos))  # popup, not exec: nothing waits (AGENTS.md)


def coordinates_text(host, canvas, pos) -> str:
    """RF-8 (decision 14): «X: … Z: … m» in a panel of the plan, the front or the side; "" elsewhere."""

    from ogr_coreblock.units import Quantity
    from ogr_ui.numbers import format_number

    if pos is None:
        return ""
    got = cursor_point(canvas, QPointF(pos))
    if got is None:
        return ""
    point, (key, view, rect, camera) = got
    if not camera.parallel:
        return ""
    frame = host.scene().frame
    local = frame @ point
    first, second = view_axes(frame, camera.direction)
    units = host.units()
    names = "XYZ"
    text = "   ".join(f"{names[i]}: {format_number(units.shown(float(local[i]), Quantity.LENGTH), 3, signed=True)}"
                      for i in (first, second))
    return f"{text} {units.symbol(Quantity.LENGTH)}"
