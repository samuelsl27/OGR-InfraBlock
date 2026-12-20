# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, decision 55: the 3D views of the window paint the result of the moment, without waiting for the mouse.

The window is shown off screen with VTK not painting: Qt still sends its paint events, and a filter on each canvas
counts them and keeps what the canvas held when it painted (its data and its options). The criterion is outside the
code: what is painted is what the window shows at that moment (the scene the wedge panel lists), as the review found
it was not (the wedges before a change stayed in 3D until the view was turned).

OGR-CoreBlock tests each call of its view that changes the scene (its spec 015, change of 2026-12-15); here, the ways
this program changes its views: a new result in each of the four 3D pages and in a window of views, the options of the
side panel, a wedge chosen with the mouse, several changes in a row, and a page that is not in front.
"""

from __future__ import annotations

from contextlib import contextmanager

from _gui import program, qapp
from PySide6.QtCore import QEvent, QObject, QPoint, QPointF, Qt
from PySide6.QtTest import QTest

from test_view3d_pages import _window

#: the 3D pages of the window (spec 011, RF-6, RF-10, RF-11)
PAGES = ("wedges3d", "multi", "ends", "front_perspective")


class Painted(QObject):
    """What a canvas painted: one entry per paint event, with its data and options at that moment."""

    def __init__(self, canvas) -> None:
        super().__init__(canvas)
        self.canvas = canvas
        self.paints: list = []
        canvas.installEventFilter(self)

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() == QEvent.Type.Paint:
            self.paints.append((self.canvas.data(), self.canvas.options()))
        return False

    def clear(self) -> None:
        self.paints.clear()

    def all_of(self, data) -> bool:
        """Every paint since the last ``clear`` drew ``data``: no picture of a result before."""

        return all(painted is data for painted, _options in self.paints)

    def count(self) -> int:
        return len(self.paints)

    def last_data(self):
        return self.paints[-1][0] if self.paints else None

    def last_options(self):
        return self.paints[-1][1] if self.paints else None


@contextmanager
def _no_vtk():
    """VTK does not paint (rule 5: put back after); Qt still sends the paint events of the canvas."""

    from ogr_coreblock.ui.view3d import set_rendering_allowed

    previous = set_rendering_allowed(False)
    try:
        yield
    finally:
        set_rendering_allowed(previous)


def _settle() -> None:
    for _ in range(4):
        qapp().processEvents()


def _shown(app):
    window = _window(app)
    window.show()
    QTest.qWaitForWindowExposed(window)
    _settle()
    return window


def _trace(window, length: float) -> None:
    """A new result, as the review saw it: every wedge scaled to ``length`` of trace on the first joint."""

    window.run("scaling_set", target="all", limits={"trace": [{"on": True, "value": length}, None, None]})
    window.recompute()
    _settle()


def _boxes(data) -> list:
    """The volume of the box around each block of the data of a view: a mark of the result drawn."""

    import numpy as np

    out = []
    for block in data.blocks:
        points = np.asarray(block.vertices, dtype=float)
        out.append(round(float(np.ptp(points, axis=0).prod()), 9))
    return out


def _block_point(canvas) -> QPoint:
    """A pixel of the canvas over a wedge."""

    w, h = canvas.width(), canvas.height()
    for fy in [k / 40 for k in range(2, 39)]:
        for fx in [k / 40 for k in range(2, 39)]:
            point = QPoint(int(w * fx), int(h * fy))
            if canvas.key_at(QPointF(point)) is not None:
                return point
    raise AssertionError("no wedge under the canvas")


# ------------------------------------------------------------ RF-1: a new result


def test_decision55_a_new_result_is_painted_in_each_3d_page_without_the_mouse():
    with _no_vtk(), program() as app:
        window = _shown(app)
        for key in PAGES:
            assert window.set_view(key), key
            _settle()
            views = window.pages[key].views
            painted = [Painted(widget.canvas) for widget in views]
            for length in (4.0, 2.0):  # two results in a row (the next test: the three of the review)
                before = [widget.data() for widget in views]
                for p in painted:
                    p.clear()
                _trace(window, length)
                for index, (widget, p) in enumerate(zip(views, painted)):
                    where = (key, index, length)
                    assert widget.data() is not before[index], where  # the view got the new result
                    assert p.count() >= 1, (where, "the view kept the picture of the result before")
                    assert p.all_of(widget.data()), where
                    # one paint; «Multi Perspective» lays its tiles out again when their titles change length, and a
                    # tile moved or resized paints once more (Qt's own paint), with the same new result
                    assert p.count() <= (2 if key == "multi" else 1), (where, p.count())
            for p in painted:
                p.canvas.removeEventFilter(p)


def test_decision55_the_painted_wedges_are_those_of_the_wedge_panel():
    """The volumes drawn follow the scaling: the result of the moment, not the one before."""

    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("wedges3d")
        _settle()
        widget = window.pages["wedges3d"].views[0]
        painted = Painted(widget.canvas)
        drawn = []
        for length in (4.0, 3.0, 2.0):
            painted.clear()
            _trace(window, length)
            scene = window.scene()
            assert painted.count() == 1 and painted.all_of(widget.data())
            data = painted.last_data()
            # each wedge drawn is a wedge of the scene, with the same number
            drawn_keys = sorted(b.key for b in data.blocks)
            assert drawn_keys == sorted(f"w{w.number}" for w in scene.wedges if w.drawable), length
            drawn.append(_boxes(data))
        assert drawn[0] != drawn[1] != drawn[2]  # three results, three pictures


# ------------------------------------------------------------ RF-1: the options and the selection


def test_decision55_the_options_of_the_side_panel_are_painted_at_once():
    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("wedges3d")
        _settle()
        widget = window.pages["wedges3d"].views[0]
        painted = Painted(widget.canvas)
        painted.clear()
        window.view_panel.slider.setValue(60)  # RF-14: the separation
        _settle()
        assert painted.count() == 1 and painted.last_options().separation == 0.6
        painted.clear()
        window.run("display_set", excavation_opacity=0.6)  # RF-19: the display options
        window.refresh()
        _settle()
        assert painted.count() == 1 and painted.last_options().opacity == 0.6


def test_decision55_a_wedge_chosen_with_the_mouse_is_painted_chosen():
    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("wedges3d")
        _settle()
        widget = window.pages["wedges3d"].views[0]
        canvas = widget.canvas
        point = _block_point(canvas)
        key = canvas.key_at(QPointF(point))
        painted = Painted(canvas)
        painted.clear()
        QTest.mouseClick(canvas, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
        _settle()
        assert widget.selection() == key
        assert painted.count() == 1 and painted.all_of(widget.data())


# ------------------------------------------------------------ edge cases: several changes, a page not in front


def test_decision55_several_changes_in_a_row_paint_once():
    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("wedges3d")
        _settle()
        widget = window.pages["wedges3d"].views[0]
        painted = Painted(widget.canvas)
        painted.clear()
        window.run("scaling_set", target="all", limits={"trace": [{"on": True, "value": 3.0}, None, None]})
        window.recompute()
        window.view_panel.slider.setValue(40)
        window.run("display_set", excavation_opacity=0.5)
        window.refresh()
        _settle()
        assert painted.count() == 1
        data, options = painted.paints[-1]
        assert data is widget.data() and options.separation == 0.4 and options.opacity == 0.5


def test_decision55_a_page_not_in_front_paints_the_new_result_when_shown():
    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("wedges3d")
        _settle()
        widget = window.pages["wedges3d"].views[0]
        painted = Painted(widget.canvas)
        window.set_view("section")
        _settle()
        painted.clear()
        _trace(window, 3.0)
        assert painted.count() == 0  # hidden: nothing painted
        window.set_view("wedges3d")
        _settle()
        assert painted.count() >= 1 and painted.all_of(widget.data())
        assert sorted(b.key for b in painted.last_data().blocks) == sorted(
            f"w{w.number}" for w in window.scene().wedges if w.drawable)


def test_decision55_a_window_of_views_paints_the_new_result():
    with _no_vtk(), program() as app:
        window = _shown(app)
        window.set_view("perimeter")
        window.actions_by_key["new_view_window"].trigger()
        (views,) = window.view_windows
        QTest.qWaitForWindowExposed(views)
        _settle()
        widget = views.pages["wedges3d"].views[0]
        painted = Painted(widget.canvas)
        for length in (4.0, 2.0):
            painted.clear()
            before = widget.data()
            _trace(window, length)
            assert widget.data() is not before
            assert painted.count() == 1 and painted.all_of(widget.data()), length
