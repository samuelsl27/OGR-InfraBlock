# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Tracing a section (Revision 01, R01-35): an image at scale by two known points (spec 011, RF-28, decisions 70 to 74)
and the polylines of a DXF as guides that points snap to (spec 002, RF-38 and RF-39, decisions 35 to 37).

The check from outside is the drawing of the reference program's tutorial 06, whose coordinates are known (private
references; skipped without them): drawn turned and at another scale on an image, it is traced with the mouse."""

from __future__ import annotations

import json
import math
import random
import time
import unittest

from _gui import answers, folder, program, qapp
from _reference import private_examples
from _shared import ROOT
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtTest import QTest

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.section import dxf
from ogr_infrablock.core.views.image import box_of, image_size, place
from ogr_infrablock.core.views.model import VIEWS_PART

#: a D-shaped opening, its corners round numbers
SECTION = ((60.0, 30.0), (68.0, 30.0), (68.0, 36.0), (66.0, 39.0), (64.0, 40.0), (62.0, 39.0), (60.0, 36.0))
SIZE = (900, 700)
#: the image drawn: metres of a pixel, angle of the drawing in it and the pixel of the first vertex
METRES, TURN, FIRST = 0.025, 7.0, (300.0, 520.0)


def _pixel(point, first) -> tuple[float, float]:
    """Where a point of the section is in the image drawn (worked out here, not with the program)."""

    a = math.radians(TURN)
    dx, dy = (point[0] - first[0]) / METRES, (point[1] - first[1]) / METRES
    return FIRST[0] + dx * math.cos(a) - dy * math.sin(a), FIRST[1] - (dx * math.sin(a) + dy * math.cos(a))


def _drawing(path, vertices, size=SIZE) -> list:
    """An image with a red dot at each vertex, smoothed so that its centre is where the vertex is and not at the
    nearest whole pixel; the centres of the dots, in pixels."""

    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor("#ffffff"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#ff0000"))
    centres = [_pixel(vertex, vertices[0]) for vertex in vertices]
    for centre in centres:
        painter.drawEllipse(QPointF(*centre), 3.0, 3.0)
    painter.end()
    assert image.save(str(path))
    return centres


def _refused(code, operation, workspace, **arguments) -> ProjectError:
    try:
        call(workspace, operation, **arguments)
    except ProjectError as error:
        assert error.said.code == code, error.said.code
        return error
    raise AssertionError(f"{operation} accepted {arguments}")


# ------------------------------------------------------------ the core


def test_rf28_the_two_points_fall_where_they_are_told_and_the_image_keeps_its_proportions():
    size = (400, 100)
    placed = place(size, [(0.0, 100.0), (400.0, 100.0)], [(10.0, 5.0), (10.0, 13.0)])
    # by hand: 400 pixels are 8 m, and the bottom side of the image goes straight up: a turn of 90°
    assert math.isclose(placed.scale, 0.02) and math.isclose(placed.angle, 90.0)
    box = box_of(placed.points, placed.angle)
    assert math.isclose(box.width, 8.0) and math.isclose(box.height, 2.0)
    expected = ((8.0, 5.0), (8.0, 13.0), (10.0, 13.0), (10.0, 5.0))  # top left, top right, bottom right, bottom left
    assert all(math.isclose(a, b, abs_tol=1e-9) for p, q in zip(box.corners(), expected) for a, b in zip(p, q))
    column, row = box.pixel(10.0, 13.0, size)
    assert math.isclose(column, 400.0, abs_tol=1e-9) and math.isclose(row, 100.0, abs_tol=1e-9)
    assert place(size, [(1.0, 1.0), (1.0, 1.0)], [(0.0, 0.0), (1.0, 0.0)]) is None
    assert place(size, [(1.0, 1.0), (2.0, 1.0)], [(3.0, 3.0), (3.0, 3.0)]) is None


def test_rf28_the_box_takes_its_corners_in_any_order():
    for points in (((0.0, 2.0), (4.0, 0.0)), ((4.0, 0.0), (0.0, 2.0)), ((0.0, 0.0), (4.0, 2.0))):
        box = box_of(points)
        assert (box.width, box.height, box.corners()[0]) == (4.0, 2.0, (0.0, 2.0))


def test_rf28_the_size_of_an_image_is_read_from_its_header():
    with folder() as where:
        image = QImage(321, 123, QImage.Format.Format_RGB32)
        image.fill(QColor("#123456"))
        for suffix in ("png", "jpg", "bmp"):
            path = where / f"plan.{suffix}"
            assert image.save(str(path)), suffix
            assert image_size(path) == (321, 123), suffix
        (where / "plan.gif").write_bytes(b"GIF89a" + (321).to_bytes(2, "little") + (123).to_bytes(2, "little"))
        assert image_size(where / "plan.gif") == (321, 123)
        (where / "none.png").write_bytes(b"not an image")
        assert image_size(where / "none.png") is None and image_size(where / "gone.png") is None
        (where / "cut.jpg").write_bytes(b"\xff\xd8\xff\xe0\x00")
        assert image_size(where / "cut.jpg") is None


def test_decision71_an_image_of_a_file_of_version_17_is_not_turned():
    document = json.loads((ROOT / "tests" / "data" / "format_v17.ogrib").read_bytes())
    style = {"colour": None, "width": 1.5, "line": "solid", "fill": False, "fill_colour": "#ffffff", "opacity": 1.0,
             "font_size": 10.0, "bold": False, "italic": False}
    document["model"]["views"]["annotations"] = [
        {"kind": "image", "view": "section", "points": [[0.0, 1.0], [2.0, 0.0]], "text": "", "style": style,
         "decimals": 2, "image": {"path": "plan.png", "relative": ""}, "hidden": False}]
    loaded = fileformat.from_bytes(json.dumps(document).encode("utf-8"), unit_systems.UNIT_KEYS)
    assert loaded.converted_from == 17
    assert loaded.project.section("views").annotations[0].image == {"path": "plan.png", "relative": "", "angle": 0.0}


def _joined_as_before(pieces, tol):
    """The joining of before decision 37, pair by pair again after each join, to compare."""

    closed = [(list(p.points), {p.layer}) for p in pieces if p.closed]
    chains = [(list(p.points), {p.layer}) for p in pieces if not p.closed]
    joining = True
    while joining:
        joining = False
        for i, (chain, layers) in enumerate(chains):
            if len(chain) >= 4 and dxf._near(chain[0], chain[-1], tol):
                closed.append((chain[:-1], layers))
                del chains[i]
                joining = True
                break
            for j in range(i + 1, len(chains)):
                joined = dxf._join(chain, chains[j][0], tol)
                if joined is not None:
                    chains[i] = (joined, layers | chains[j][1])
                    del chains[j]
                    joining = True
                    break
            if joining:
                break
    return [c for c in closed if len(c[0]) >= 3], chains


def test_decision37_the_lines_of_a_drawing_are_joined_as_before():
    chance = random.Random(35)
    for case in range(150):
        # few places for many ends, so that they meet in every way, some within the tolerance and some just out of it
        def at():
            return (chance.randint(0, 4) + chance.choice((0.0, 0.0, 0.03, -0.06, 0.09)),
                    chance.randint(-2, 2) + chance.choice((0.0, 0.0, 0.05, -0.02)))

        pieces = [dxf.Piece(tuple(at() for _ in range(chance.randint(2, 4))), chance.random() < 0.1, "LINE",
                            chance.choice("ABC")) for _ in range(chance.randint(1, 25))]
        tol = chance.choice((0.0, 0.02, 0.07))
        found = dxf.contours(dxf.Drawing(tuple(pieces)), tol)
        closed, chains = _joined_as_before(pieces, tol)
        assert found.closed == tuple(tuple(c) for c, _ in closed), case
        assert found.open == tuple(tuple(c) for c, _ in chains), case
        assert found.closed_layers == tuple(tuple(sorted(layers)) for _, layers in closed), case
        assert found.open_layers == tuple(tuple(sorted(layers)) for _, layers in chains), case


def test_decision37_a_drawing_of_ten_thousand_lines_is_joined_in_seconds():
    pieces = []
    for k in range(200):
        points = [(k * 10.0 + 4.0 * math.cos(2 * math.pi * i / 50), 4.0 * math.sin(2 * math.pi * i / 50))
                  for i in range(50)]
        pieces += [dxf.Piece((points[i], points[(i + 1) % 50]), False) for i in range(50)]
    random.Random(1).shuffle(pieces)
    start = time.perf_counter()
    found = dxf.contours(dxf.Drawing(tuple(pieces)))
    assert time.perf_counter() - start < 10.0  # 800 lines took 4.6 s before, and the time grew with their cube
    assert len(found.closed) == 200 and not found.open and all(len(c) == 50 for c in found.closed)


# ------------------------------------------------------------ the API


def test_rf28_the_operation_places_the_image_in_one_step_and_refuses_what_gives_no_scale():
    with folder() as where:
        _drawing(where / "plan.png", SECTION)
        workspace = Workspace()
        pid = call(workspace, "project_new")["project_id"]
        call(workspace, "annotation_add", project_id=pid, kind="image", points=[[0, 3], [1, 0]],
             image=str(where / "plan.png"))
        before = call(workspace, "views_get", project_id=pid)["views"]
        given = {"project_id": pid, "number": 1, "pixels": [[0, 0], [900, 0]], "section_points": [[0, 0], [9, 0]]}
        _refused("image.same_point", "image_scale", workspace, **{**given, "pixels": [[5, 5], [5, 5]]})
        _refused("image.same_point", "image_scale", workspace, **{**given, "section_points": [[5, 5], [5, 5]]})
        _refused("image.two_points", "image_scale", workspace, **{**given, "pixels": [[5, 5]]})
        error = _refused("image.outside", "image_scale", workspace, **{**given, "pixels": [[0, 0], [901, 0]]})
        assert error.said.fields["path"] == "pixels[1]"
        assert call(workspace, "views_get", project_id=pid)["views"] == before
        done = call(workspace, "image_scale", **given)
        assert math.isclose(done["metres_per_pixel"], 0.01) and math.isclose(done["angle"], 0.0)
        assert done["views"]["annotations"][0]["points"] == [[0.0, 0.0], [9.0, -7.0]]  # the proportions of the file
        call(workspace, "image_scale", **{**given, "section_points": [[0, 0], [0, 9]]})
        # linked again, it stays where it was put, turned
        again = call(workspace, "annotation_edit", project_id=pid, number=1, image=str(where / "plan.png"))
        assert math.isclose(again["views"]["annotations"][0]["image"]["angle"], 90.0)
        for _ in range(2):  # linking the same file again changed nothing: no step
            call(workspace, "undo", project_id=pid)
        assert call(workspace, "views_get", project_id=pid)["views"] == before
        call(workspace, "annotation_add", project_id=pid, kind="line", points=[[0, 3], [1, 0]])
        _refused("image.not_image", "image_scale", workspace, **{**given, "number": 2})
        (where / "bad.png").write_bytes(b"x")
        for name, code in (("bad.png", "image.unreadable"), ("gone.png", "image.not_found")):
            call(workspace, "annotation_edit", project_id=pid, number=1, image=str(where / name))
            _refused(code, "image_scale", workspace, **given)


def test_rf38_the_polylines_of_a_drawing_are_guides_in_one_step_and_change_no_result():
    ground, notes = ((50.0, 60.0), (80.0, 62.0)), ((0.0, 1.0), (2.0, 3.0), (4.0, 1.0))
    with folder() as where:
        path = str(where / "plan.dxf")
        dxf.save_dxf(path, {"WALLS": SECTION, "TOP": ground, "NOTES": notes}, open_layers=("TOP", "NOTES"))
        workspace = Workspace()
        pid = call(workspace, "project_new")["project_id"]
        document = workspace.get(pid)
        section = document.project.section("section")
        done = call(workspace, "dxf_guides", project_id=pid, path=path)
        assert done["count"] == 3 and done["numbers"] == [1, 2, 3]
        guides = document.project.section("views").annotations
        assert [(g.kind, g.points, g.view) for g in guides] == [
            ("polygon", SECTION, "section"), ("polyline", ground, "section"), ("polyline", notes, "section")]
        assert document.project.section("section") == section  # a guide is no section and enters no calculation
        assert VIEWS_PART.fingerprint_data(document.project.section("views")) == {}
        assert document.history.undo_name() == "Import DXF guides"
        call(workspace, "undo", project_id=pid)
        assert document.project.section("views").annotations == ()
        done = call(workspace, "dxf_guides", project_id=pid, path=path, chains=[2], unit="mm")
        guide = document.project.section("views").annotations[0]
        assert done["count"] == 1 and all(math.isclose(a, b / 1000.0, abs_tol=1e-12) for p, q in zip(guide.points, notes)
                                          for a, b in zip(p, q))
        assert _refused("dxf.no_chain", "dxf_guides", workspace, project_id=pid, path=path,
                        chains=[3]).said.fields["path"] == "chains[0]"
        _refused("dxf.guides_none", "dxf_guides", workspace, project_id=pid, path=path, contours=[])
        (where / "empty.dxf").write_text("0\nSECTION\n2\nENTITIES\n0\nENDSEC\n0\nEOF\n")
        _refused("dxf.no_guides", "dxf_guides", workspace, project_id=pid, path=str(where / "empty.dxf"))


# ------------------------------------------------------------ the window


def _window(app):
    window = app.new_project()
    window.resize(1100, 800)
    qapp().processEvents()
    window.view.fit()
    return window


def _annotations(window):
    return window.document.project.section("views").annotations


def _click(view, x, y):
    """A click of the mouse at the pixel of the view nearest (x, y)."""

    QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, view.to_screen(x, y).toPoint())


def _put_image(window, path):
    with answers(open_image_path=lambda parent: str(path)):
        window.do_tool_image()


def _world(annotation, pixel, size=SIZE):
    """Where a pixel of the image is drawn (worked out from its corners)."""

    from ogr_infrablock.gui.annotations import image_box

    (x0, y0), (x1, y1), _c, (x3, y3) = image_box(annotation).corners()
    u, v = pixel[0] / size[0], pixel[1] / size[1]
    return x0 + u * (x1 - x0) + v * (x3 - x0), y0 + u * (y1 - y0) + v * (y3 - y0)


def _trace(vertices, size=SIZE):
    """RF-28 from end to end with the mouse: the image of ``vertices`` put at scale by the two farthest apart, then each
    vertex clicked on the red dot the view paints; how far each one falls from its place, in pixels of the image."""

    with program() as app, folder() as where:
        centres = _drawing(where / "plan.png", vertices, size)
        window = _window(app)
        view = window.view
        _put_image(window, where / "plan.png")
        window.do_scale_image()
        known = max(((i, j) for i in range(len(vertices)) for j in range(i)),
                    key=lambda pair: math.dist(vertices[pair[0]], vertices[pair[1]]))
        for k in known:
            at = _world(_annotations(window)[0], centres[k], size)
            view.show_rect(at[0] - 0.2, at[1] - 0.2, at[0] + 0.2, at[1] + 0.2)  # zoomed in, as a user does
            _click(view, *at)
        dialog = window.scale_image_dialog
        assert len(view.labels) == 2 and window.command is not None
        for box, value in zip(dialog.boxes, (*vertices[known[0]], *vertices[known[1]])):
            box.set_internal(value)
        assert dialog.problem() == "" and "°" in dialog.given.text()
        dialog.accept()
        assert window.command is None and view.labels == []
        assert window.document.history.undo_name() == "Scale image"
        image = _annotations(window)[0]
        assert math.isclose(image.image["angle"], -TURN, abs_tol=0.2)
        view.grid_visible = False
        off = []
        for vertex in vertices:
            # a pixel of the image is 2 of the view here: the centre of the red dot is where the user clicks
            half = view.width() * METRES / 4.0
            view.show_rect(vertex[0] - half, vertex[1] - half * 0.1, vertex[0] + half, vertex[1] + half * 0.1)
            painted = view.grab().toImage()
            ratio = painted.width() / view.width()
            middle = view.to_screen(*vertex)
            red = [(c, r) for c in range(round(middle.x()) - 20, round(middle.x()) + 21)
                   for r in range(round(middle.y()) - 20, round(middle.y()) + 21)
                   for p in [painted.pixelColor(round(c * ratio), round(r * ratio))]
                   if p.red() > 200 and p.green() < 128 and p.blue() < 128]
            assert red, vertex
            clicked = QPointF(sum(c for c, _ in red) / len(red) + 0.5, sum(r for _, r in red) / len(red) + 0.5)
            x, y = view.to_world(clicked)
            off.append(math.dist((x, y), vertex) / METRES)
        return off


def test_rf28_an_image_of_a_known_section_is_traced_within_a_pixel():
    off = _trace(SECTION)
    assert max(off) < 1.0, off


def test_rf28_the_section_of_the_reference_programs_tutorial_06_is_traced_within_a_pixel():
    files = private_examples("Tutorial 06*.dxf")
    if not files:
        raise unittest.SkipTest("the private references (../Referencias/) are not next to the repository")
    vertices = dxf.contours(dxf.read_dxf(files[0])).closed[0]
    # the drawing, of tens of metres, needs a larger image at the same metres of a pixel
    xs, ys = [_pixel(v, vertices[0])[0] for v in vertices], [_pixel(v, vertices[0])[1] for v in vertices]
    global FIRST
    before = FIRST
    size = (math.ceil(max(xs) - min(xs)) + 100, math.ceil(max(ys) - min(ys)) + 100)
    FIRST = (before[0] - min(xs) + 50.0, before[1] - min(ys) + 50.0)
    try:
        off = _trace(vertices, size)
    finally:
        FIRST = before
    assert len(off) == 16 and max(off) < 1.0, off


def test_rf28_a_point_out_of_the_image_the_same_point_and_a_typed_one_are_refused_and_escape_leaves_it():
    with program() as app, folder() as where:
        _drawing(where / "plan.png", SECTION)
        window = _window(app)
        assert not window.actions_by_key["scale_image"].isEnabled()
        _put_image(window, where / "plan.png")
        assert window.actions_by_key["scale_image"].isEnabled()
        steps = len(window.document.history.steps())
        window.do_scale_image()
        command = window.command
        window.view.picked.emit(1000.0, 1000.0)
        assert "outside" in window.statusBar().currentMessage() and command.marks == []
        window._typed_point(0.0, 0.0)
        assert command.marks == []
        # the grid does not move a point marked on the image
        window.view.engine.settings.snap = True
        assert tuple(window.view.snapped((0.013, 0.021))) == (0.013, 0.021)
        window.view.picked.emit(0.013, 0.021)
        window.view.picked.emit(0.013, 0.021)
        assert len(command.marks) == 1 and "same" in window.statusBar().currentMessage()
        window.view.picked.emit(1.0, 0.5)
        dialog = window.scale_image_dialog
        for box in dialog.boxes:
            box.setValue(4.0)
        assert not dialog.buttons.button(dialog.buttons.StandardButton.Ok).isEnabled() and "same" in dialog.problem()
        dialog.reject()
        assert window.command is None and len(window.document.history.steps()) == steps
        assert not window.view.free_points


def test_decision72_the_section_is_drawn_over_the_image_and_a_turned_image_is_touched_where_it_is():
    from ogr_infrablock.gui.annotations import annotation_at

    with program() as app, folder() as where:
        image = QImage(100, 100, QImage.Format.Format_RGB32)
        image.fill(QColor("#ff0000"))
        image.save(str(where / "red.png"))
        window = _window(app)
        view = window.view
        view.grid_visible = False
        window.run("section_set", vertices=[[-2, -2], [2, -2], [2, 2], [-2, 2]], compute=False)
        half = 6.0 * math.sqrt(0.5)
        window.run("annotation_add", kind="image", points=[[-6.0, 0.0], [6.0, 0.0]],
                   image={"path": str(where / "red.png"), "angle": 45.0})
        window.changed()
        view.show_rect(-8.0, -8.0, 8.0, 8.0)

        def colour(x, y):
            at = view.to_screen(x, y).toPoint()
            painted = view.grab().toImage()
            return painted.pixelColor(round(at.x() * painted.width() / view.width()),
                                      round(at.y() * painted.height() / view.height()))

        side = colour(2.0, 0.6)
        assert side.red() < 200, side.name()  # the line of the section, over the red
        # corners at (±6, 0) turned 45°: a square on its point; (4, 4) is out of it and in the square not turned
        assert colour(4.5, 0.5).name() == "#ff0000" and colour(4.0, 4.0).name() != "#ff0000"
        assert annotation_at(view, view.annotations, view.to_screen(4.5, 0.5)) == 0
        assert annotation_at(view, view.annotations, view.to_screen(4.0, 4.0)) is None
        assert half > 4.0
        # the menu of the section over the image is that of the section; beside it, that of the image
        assert not window.annotation_menu(view, view.to_screen(0.0, 0.0), QPoint(0, 0))
        assert window.annotation_menu(view, view.to_screen(4.5, 0.5), QPoint(0, 0))
        assert "Scale Image..." in [a.text() for a in window.annotation_context.actions()]
        window.annotation_context.close()


def test_decision72_the_section_is_read_over_a_white_plan_in_both_themes():
    """The contrast of the line with what is beside it, 3 to 1 at least (WCAG 2.2, 1.4.11), over a white image."""

    def luminance(colour) -> float:
        parts = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                 for c in (colour.redF(), colour.greenF(), colour.blueF())]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]

    def contrast(view, y) -> float:
        """The greatest between two pixels of the strip of 13 across the right side of the section."""

        painted = view.grab().toImage()
        ratio = painted.width() / view.width()
        at = view.to_screen(2.0, y)
        strip = [luminance(painted.pixelColor(round((at.x() + k) * ratio), round(at.y() * ratio))) for k in range(-6, 7)]
        return (max(strip) + 0.05) / (min(strip) + 0.05)

    with program() as app, folder() as where:
        image = QImage(100, 100, QImage.Format.Format_RGB32)
        image.fill(QColor("#ffffff"))
        image.save(str(where / "white.png"))
        window = _window(app)
        window.view.grid_visible = False
        window.run("section_set", vertices=[[-2, -2], [2, -2], [2, 2], [-2, 2]], compute=False)
        window.run("annotation_add", kind="image", points=[[-6.0, 6.0], [6.0, -6.0]],
                   image={"path": str(where / "white.png")})
        window.changed()
        window.view.show_rect(-8.0, -8.0, 8.0, 8.0)
        try:
            for theme in ("light", "dark"):
                app.change_theme(theme)
                assert window.view.over_image()
                assert contrast(window.view, 0.6) >= 3.0, (theme, contrast(window.view, 0.6))
        finally:
            app.change_theme("light")


def test_decision73_a_click_that_trembles_moves_nothing():
    with program() as app:
        window = _window(app)
        view = window.view
        window.run("annotation_add", kind="line", points=[[0.0, 0.0], [4.0, 0.0]])
        window.refresh()
        steps = len(window.document.history.steps())
        at = view.to_screen(2.0, 0.0).toPoint()
        QTest.mousePress(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at)
        QTest.mouseMove(view, at + QPoint(2, 1))
        QTest.mouseRelease(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at + QPoint(2, 1))
        assert window.chosen_annotation == 0 and len(window.document.history.steps()) == steps


def test_decision74_a_picture_is_read_once_and_again_when_its_file_changes():
    from ogr_infrablock.gui.annotations import picture

    with folder() as where:
        path = where / "plan.png"
        _drawing(path, SECTION)
        first = picture(path)
        assert picture(path) is first and first.width() == SIZE[0]
        _drawing(path, SECTION, (1000, 700))
        assert picture(path).width() == 1000
        (where / "bad.png").write_bytes(b"x")
        assert picture(where / "bad.png").isNull() and picture(where / "gone.png").isNull()


def _dxf_dialog(window, path):
    with answers(open_dxf_path=lambda w: str(path)):
        window.actions_by_key["import_dxf"].trigger()
    dialog = window.dxf_dialog
    dialog.target.setCurrentIndex(dialog.target.findData("guide"))
    return dialog


def test_rf38_the_dialog_imports_the_pieces_ticked_and_the_view_shows_them():
    with program() as app, folder() as where:
        path = where / "plan.dxf"
        dxf.save_dxf(path, {"A": SECTION, "B": ((50.0, 60.0), (80.0, 62.0)), "C": ((0.0, 0.0), (1.0, 1.0))},
                     open_layers=("B", "C"))
        window = _window(app)
        dialog = _dxf_dialog(window, path)
        assert dialog.contours.count() == 3 and dialog.problem() == "" and not dialog.none.isHidden()
        dialog.none.click()
        assert dialog.problem() and not dialog.buttons.button(dialog.buttons.StandardButton.Ok).isEnabled()
        dialog.all.click()
        dialog.contours.item(2).setCheckState(Qt.CheckState.Unchecked)
        section = window.document.project.section("section")
        dialog.accept()
        guides = _annotations(window)
        assert [g.points for g in guides] == [SECTION, ((50.0, 60.0), (80.0, 62.0))]
        assert window.document.project.section("section") == section
        x0, y0, x1, y1 = window.view.visible_rect()
        assert all(x0 < x < x1 and y0 < y < y1 for g in guides for x, y in g.points)
        # the other targets still take one piece and have no boxes
        dialog = _dxf_dialog(window, path)
        dialog.target.setCurrentIndex(dialog.target.findData("section"))
        assert dialog.none.isHidden() and dialog.contours.item(0).data(Qt.ItemDataRole.CheckStateRole) is None
        assert dialog.values()["contour"] == 1
        dialog.reject()


def test_rf38_rf39_the_drawing_of_the_reference_programs_tutorial_06_is_a_guide_with_its_coordinates():
    files = private_examples("Tutorial 06*.dxf")
    if not files:
        raise unittest.SkipTest("the private references (../Referencias/) are not next to the repository")
    # the coordinates, read here line by line and not with the reader of the program
    lines = [line.strip() for line in files[0].read_text(encoding="cp1252").splitlines()]
    pairs = list(zip(lines[::2], lines[1::2]))
    start = next(k for k, pair in enumerate(pairs) if pair == ("0", "VERTEX"))
    xs = [float(v) for c, v in pairs[start:] if c == "10"]
    ys = [float(v) for c, v in pairs[start:] if c == "20"]
    expected = list(zip(xs, ys))
    if expected[0] == expected[-1]:
        expected.pop()
    with program() as app:
        window = _window(app)
        _dxf_dialog(window, files[0]).accept()
        guide, = _annotations(window)
        assert guide.kind == "polygon" and list(guide.points) == expected
        # and traced with the mouse, a little off each vertex, the section has the very same coordinates
        view = window.view
        view.engine.settings.snap = True
        window.do_add_section()
        for x, y in expected:
            at = view.to_screen(x, y).toPoint() + QPoint(3, -2)
            QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at)
        window.do_draw_close()
        traced = window.document.project.section("section").vertices
        assert sorted(traced) == sorted(expected)


def test_rf39_points_snap_to_the_annotations_shown_and_not_to_the_hidden_ones():
    from ogr_ui.canvas import SnapKind

    with program() as app:
        window = _window(app)
        view = window.view
        view.grid_visible = False
        view.engine.settings.snap = True
        window.run("section_delete", compute=False)
        window.run("annotation_add", kind="rectangle", points=[[1.0, 1.0], [5.0, 4.0]])
        window.run("annotation_add", kind="circle", points=[[-4.0, -4.0], [-3.0, -4.0]])
        window.changed()
        off = 3.0 / view.scale
        assert tuple(view.snapped((5.0 + off, 1.0 - off))) == (5.0, 1.0) and view.snap_kind == SnapKind.VERTEX
        point = view.snapped((3.0, 4.0 + off))
        assert view.snap_kind == SnapKind.LINE and math.isclose(point.y, 4.0) and math.isclose(point.x, 3.0)
        view.snapped((-4.0 + off, -4.0))
        assert view.snap_kind == SnapKind.NONE  # the centre of a circle is no vertex drawn
        window.do_hide_all_annotations()
        view.snapped((5.0 + off, 1.0 - off))
        assert view.snap_kind == SnapKind.NONE


def test_rf39_the_filter_gives_the_engine_what_it_would_have_found_among_all():
    from ogr_ui.canvas import SnapShape
    from ogr_ui.canvas.snap_engine import SnapPoint

    from ogr_infrablock.core.views.model import Annotation

    chance = random.Random(7)
    with program() as app:
        view = _window(app).view
        view.grid_visible = False
        lines = [tuple((chance.uniform(-9, 9), chance.uniform(-9, 9)) for _ in range(4)) for _ in range(30)]
        view.set_section(())
        view.annotations = [(k, Annotation("polyline", points)) for k, points in enumerate(lines)]
        whole = [SnapShape.polyline([SnapPoint(*p) for p in points]) for points in lines]
        settings = view.engine.settings
        for ortho in (False, True):
            settings.snap, settings.ortho, settings.osnap = True, ortho, True
            settings.grid_tolerance_px = 0.0  # no grid: the view does the same while it is not drawn
            view.set_reference((0.5, 0.5))
            for _ in range(300):
                world = chance.uniform(-9, 9), chance.uniform(-9, 9)
                point = view.snapped(world)
                expected = view.engine.resolve(SnapPoint(*world), whole, view.scale)
                assert point == expected.point and view.snap_kind == expected.kind, (world, ortho)


def test_rf39_twenty_thousand_vertices_do_not_slow_the_mouse():
    from ogr_infrablock.core.views.model import Annotation

    with program() as app:
        view = _window(app).view
        view.annotations = [(k, Annotation("polyline", tuple((k * 0.01 + i * 0.001, i * 0.02) for i in range(100))))
                            for k in range(200)]
        view.snapped((1.0, 1.0))
        view.scale = 5000.0  # zoomed in, as when a vertex is chosen
        start = time.perf_counter()
        for k in range(20):
            view.snapped((1.0 + k * 0.01, 1.0))
        assert (time.perf_counter() - start) / 20 < 0.03
