# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006: the surfaces and planes in the window, off screen (RF-1, RF-4, RF-8, RF-9, RF-14, RF-16, RF-17,
RF-21, RF-24, RF-25, RF-29 to RF-31).

The default project has a circle of radius 5 m at the origin. The commands take points as the view and the X,Y
entry give them (``test_section_commands.py``)."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ogr_coreblock.ui.colours import contrast_ratio
from ogr_ui import themes

from ogr_infrablock.gui.section_commands import DrawSurface, MoveSurface
from ogr_infrablock.gui.section_view import GROUND_COLOURS

GROUND_LINE = [(-10.0, 7.0), (10.0, 7.0)]
RING = [(-8.0, -8.0), (8.0, -8.0), (8.0, 8.0), (-8.0, 8.0)]


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _click(window, x, y):
    window.view.picked.emit(float(x), float(y))


def _type(window, text):
    entry = window.statusBar().coord_input
    entry.setText(text)
    QTest.keyClick(entry, Qt.Key.Key_Return)


def _boundaries(window):
    return window.document.project.section("boundaries")


def _steps(window):
    return window.document.history.steps()


# ------------------------------------------------------------ T8: the view (RF-25)


def test_rf25_the_view_draws_the_surfaces_in_styles_of_their_own_and_snaps_to_them():
    with program() as app:
        window = _window(app)
        view = window.view
        assert view.ground == () and view.truncation == ()
        window.run("surface_set", kind="ground", vertices=[list(p) for p in GROUND_LINE])
        window.run("surface_set", kind="truncation", vertices=[list(p) for p in RING], closed=True)
        window.refresh()
        assert view.ground == tuple(GROUND_LINE) and view.truncation == tuple(RING) and view.truncation_closed
        pens = view.surface_pens()
        # B10: the ground continuous, the truncation dashed, in two colours, neither the ink of the section
        assert pens["ground"].style() == Qt.PenStyle.SolidLine and pens["truncation"].style() == Qt.PenStyle.DashLine
        assert pens["ground"].color() != pens["truncation"].color()
        ink = themes.theme_color("ink")
        assert pens["ground"].color().name() != ink and pens["truncation"].color().name() != ink
        # the vertices of the surfaces are points to snap to
        point = view.snapped((10.0 + 0.5 / view.scale, 7.0))
        assert (point.x, point.y) == (10.0, 7.0)
        # «Zoom All» frames them too
        view.fit()
        x0, y0, x1, y1 = view.visible_rect()
        assert x0 < -10 and x1 > 10
        view.grab()  # it paints without error


def test_the_green_of_the_ground_contrasts_3_to_1_with_the_canvas_of_each_theme():
    for theme, colour in GROUND_COLOURS.items():
        assert contrast_ratio(colour, themes.ROLE_COLORS[theme]["canvas_bg"]) >= 3.0, theme


# ------------------------------------------------------------ T9: drawing (RF-1, RF-4, RF-8, RF-9, RF-29, RF-31)


def test_rf1_the_ground_surface_takes_points_and_enter_finishes_it():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_ground_surface"].trigger()
        assert isinstance(window.command, DrawSurface)
        assert window.status_slot("command").text().startswith("Enter a vertex of the ground surface")
        _type(window, "-10,7")
        _type(window, "@20,0")
        assert window.actions_by_key["finish_command"].isEnabled()
        assert not window.actions_by_key["draw_close"].isEnabled()  # a ground surface does not close
        _type(window, "")  # Enter on an empty entry finishes the command
        assert window.command is None
        assert _boundaries(window).ground.vertices == tuple(GROUND_LINE)
        assert _steps(window) == ["Add ground surface"]
        # RF-8: a second one replaces it, said and undone with Ctrl+Z
        window.actions_by_key["add_ground_surface"].trigger()
        for x, y in ((-10, 9), (0, 10), (10, 9)):
            _click(window, x, y)
        window.actions_by_key["finish_command"].trigger()
        assert _boundaries(window).ground.count == 3
        assert "replaced" in window.statusBar().currentMessage()
        window.actions_by_key["undo"].trigger()
        assert _boundaries(window).ground.vertices == tuple(GROUND_LINE)


def test_rf4_a_ground_surface_through_the_section_is_refused_and_the_crossings_are_marked():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_ground_surface"].trigger()
        _click(window, -10, 0)
        _click(window, 10, 0)
        window.actions_by_key["finish_command"].trigger()
        assert window.command is not None and _boundaries(window).ground is None  # the drawing stays
        assert window.statusBar().currentMessage() == "The surface goes into the section: it may touch it, not cut it"
        assert sorted(window.view.markers) == [(-5.0, 0.0), (5.0, 0.0)]


def test_rf9_rf31_a_truncation_surface_closes_round_the_section_or_is_refused():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_truncation_surface"].trigger()
        for x, y in RING:
            _click(window, x, y)
        window.actions_by_key["draw_close"].trigger()
        assert window.command is None
        assert _boundaries(window).truncation.closed and _boundaries(window).truncation.count == 4
        assert _steps(window) == ["Add truncation surface"]
        # one beside the section is refused
        window.actions_by_key["add_truncation_surface"].trigger()
        for x, y in ((10, 0), (20, 0), (20, 10)):
            _click(window, x, y)
        _type(window, "c")
        assert window.command is not None
        assert window.statusBar().currentMessage() == "The closed truncation surface does not go round the section"
        window.actions_by_key["cancel_command"].trigger()
        # a circle round the section (the letter i, as for a section)
        window.actions_by_key["add_truncation_surface"].trigger()
        assert "i" in window.command.letters()
        window.command.take_circle({"method": "centre_radius", "radius": 9.0, "segments": 40})
        _click(window, 0, 0)
        assert window.command is None and _boundaries(window).truncation.count == 40


def test_rf29_rf16_rf17_the_actions_are_grey_saying_why():
    with program() as app:
        window = _window(app)
        actions = window.actions_by_key
        for key in ("edit_ground_surface", "move_ground_surface", "delete_ground_surface"):
            assert not actions[key].isEnabled() and actions[key].statusTip() == "There is no ground surface"
        assert actions["add_ground_surface"].isEnabled() and actions["end_truncation_planes"].isEnabled()
        assert not actions["end_ground_plane"].isEnabled()
        assert actions["end_ground_plane"].statusTip() == "Only in a vertical shaft: choose it in Project Settings"
        window.apply_settings({"mode": "shaft"})
        assert not actions["add_ground_surface"].isEnabled()
        assert actions["add_ground_surface"].statusTip().startswith("In a vertical shaft the ground is a plane")
        assert actions["end_ground_plane"].isEnabled()
        window.apply_settings({"end_wedges": False})
        assert not actions["end_truncation_planes"].isEnabled()
        assert actions["end_truncation_planes"].statusTip() == \
            "The end wedges are not computed: turn them on in Project Settings"
        window.run("section_delete")
        window.refresh()
        assert not actions["add_truncation_surface"].isEnabled()
        assert actions["add_truncation_surface"].statusTip().startswith("There is no section")


# ------------------------------------------------------------ T10: edit, move, delete (RF-24)


def test_rf24_a_surface_is_edited_in_the_table_moved_and_deleted_and_each_is_undone():
    with program() as app:
        window = _window(app)
        window.run("surface_set", kind="truncation", vertices=[list(p) for p in RING], closed=True)
        window.refresh()
        actions = window.actions_by_key
        assert actions["edit_truncation_surface"].isEnabled()
        actions["edit_truncation_surface"].trigger()
        table = window.table_dialog
        # a closed surface goes to the table with its first vertex again at the end, so it stays closed
        assert table.points()[0] == table.points()[-1] and len(table.points()) == 5
        table.table.item(2, 0).setText("9")
        table.table.item(2, 1).setText("9")
        table.accept()
        assert _boundaries(window).truncation.vertices[2] == (9.0, 9.0) and _boundaries(window).truncation.closed
        assert _steps(window)[-1] == "Change truncation surface"
        # moved by two points, and by a displacement typed after the base point
        actions["move_truncation_surface"].trigger()
        assert isinstance(window.command, MoveSurface)
        _click(window, 0, 0)
        _click(window, 1, 0)
        assert _boundaries(window).truncation.vertices[0] == (-7.0, -8.0)
        actions["move_truncation_surface"].trigger()
        _click(window, 0, 0)
        _type(window, "@-1,0")
        assert _boundaries(window).truncation.vertices[0] == (-8.0, -8.0)
        assert _steps(window)[-2:] == ["Move truncation surface", "Move truncation surface"]
        actions["delete_truncation_surface"].trigger()
        assert _boundaries(window).truncation is None
        assert "Ctrl+Z" in window.statusBar().currentMessage()
        actions["undo"].trigger()
        assert _boundaries(window).truncation is not None


# ------------------------------------------------------------ T11: the planes (RF-14, RF-17)


def test_rf14_the_end_truncation_planes_dialog_in_spanish_and_dark():
    from ogr_ui.i18n import set_language

    with program() as app:
        app.qapp.setStyleSheet("")
        themes.apply_theme(app.qapp, "dark")
        set_language("es")
        window = _window(app)
        window.actions_by_key["end_truncation_planes"].trigger()
        dialog = window.planes_dialog
        assert dialog.windowTitle() == "Planos de truncamiento de frente"
        assert not dialog.near_distance.isEnabled()  # the distance of a plane that is off is grey
        dialog.near.setChecked(True)
        dialog.near_distance.set_internal(0.5)
        dialog.far.setChecked(True)
        dialog.far_distance.set_internal(-1.0)
        assert dialog.far_distance.internal_value() == 0.0  # RF-14: 0 or more, the box goes no lower
        dialog.far_distance.set_internal(0.7)
        dialog.accept()
        planes = _boundaries(window)
        assert (planes.near_end.on, planes.near_end.distance, planes.far_end.on, planes.far_end.distance) == \
            (True, 0.5, True, 0.7)
        assert _steps(window) == ["End truncation planes"]
        # the end wedges say what truncates them
        data, _ = window.wedges_result()
        assert {w["number"]: w["truncated_by"] for w in data["wedges"] if w["kind"] == "end"} == \
            {9: ["near_end_plane"], 10: ["far_end_plane"]}


def test_rf17_the_ground_plane_dialog_in_a_shaft():
    with program() as app:
        window = _window(app)
        window.apply_settings({"mode": "shaft"})
        window.actions_by_key["end_ground_plane"].trigger()
        dialog = window.planes_dialog
        dialog.on.setChecked(True)
        dialog.distance.set_internal(1.5)
        dialog.accept()
        plane = _boundaries(window).ground_plane
        assert plane.on and plane.distance == 1.5 and _steps(window)[-1] == "End ground plane"


# ------------------------------------------------------------ T12: «Import as» in the DXF dialog (RF-30)


def test_rf30_the_dxf_dialog_imports_a_polyline_as_the_ground_and_a_contour_as_the_truncation_surface():
    from _gui import answers, folder

    from ogr_infrablock.core.section.dxf import save_dxf

    with program() as app, folder() as where:
        path = where / "boundaries.dxf"
        save_dxf(path, {"SECTION": ((-6.0, -6.0), (4.0, -6.0), (4.0, 4.0), (-6.0, 4.0)),
                        "GROUND": tuple(GROUND_LINE), "RING": tuple(RING)}, open_layers=("GROUND",))
        window = _window(app)
        with answers(open_dxf_path=lambda w: str(path)):
            window.actions_by_key["import_dxf"].trigger()
        dialog = window.dxf_dialog
        # as the section (by default): the two closed contours, none chosen
        assert dialog.target.currentData() == "section" and dialog.contours.count() == 2
        dialog.target.setCurrentIndex(dialog.target.findData("ground"))
        assert dialog.contours.count() == 1 and dialog.contours.item(0).text().startswith("Polyline 1: 2 vertices")
        assert dialog.problem() == ""  # the only one, chosen
        dialog.accept()
        assert _boundaries(window).ground.vertices == tuple(GROUND_LINE)
        assert window.document.project.section("section").count == 40  # the section is not touched
        assert _steps(window) == ["Import DXF"]
        with answers(open_dxf_path=lambda w: str(path)):
            window.actions_by_key["import_dxf"].trigger()
        dialog = window.dxf_dialog
        dialog.target.setCurrentIndex(dialog.target.findData("truncation"))
        assert dialog.contours.count() == 3  # two contours and a polyline
        # a square of 10 m off the centre crosses the circle of the section: refused, and said in its line
        dialog.contours.setCurrentRow(0)
        assert dialog.problem() == "The surface goes into the section: it may touch it, not cut it"
        assert "goes into the section" in dialog.contours.item(0).text()
        dialog.contours.setCurrentRow(1)
        assert dialog.problem() == ""
        dialog.accept()
        truncation = _boundaries(window).truncation
        assert truncation.closed and truncation.vertices == tuple(RING)


def test_decision17_a_dxf_imported_as_the_ground_does_not_say_what_is_only_for_the_section():
    # R01-28, RF-8: «No set of entities of the drawing forms a closed contour» stayed with the target «ground surface»,
    # whose pieces are open polylines
    from _gui import answers, folder

    from ogr_infrablock.core.section.dxf import save_dxf

    with program() as app, folder() as where:
        path = where / "ground.dxf"
        # a layer that proposes no target (decision 19): the dialog opens as the section, as this test needs
        save_dxf(path, {"LINES": tuple(GROUND_LINE)}, open_layers=("LINES",))
        window = _window(app)
        with answers(open_dxf_path=lambda w: str(path)):
            window.actions_by_key["import_dxf"].trigger()
        dialog = window.dxf_dialog
        assert dialog.target.currentData() == "section"
        assert "closed contour" in dialog.message.text()  # for the section it is so
        dialog.target.setCurrentIndex(dialog.target.findData("ground"))
        assert dialog.message.text() == "" and dialog.problem() == ""
        dialog.target.setCurrentIndex(dialog.target.findData("truncation"))
        assert "closed contour" not in dialog.message.text()
        dialog.reject()


# ------------------------------------------------------------ T13: the mark of a cut (RF-21)


def test_rf21_the_panel_and_the_wedge_information_say_what_truncates_each_wedge():
    with program() as app:
        window = _window(app)
        window.run("end_planes_set", near=True, near_distance=0.5)
        window.changed()
        panel = window.wedges_panel
        lines = {n: panel.row_text(i) for i, n in enumerate(panel.numbers())}  # spec 005, decision 18
        assert "Truncated by the near end truncation plane" in lines[9]
        assert "Truncated" not in lines[10]
        window.actions_by_key["wedge_info"].trigger()
        info = window.wedge_info_window
        text = info.text()
        row = next(line for line in text.splitlines() if line.startswith("Truncated By"))
        cells = row.split("\t")[1:]
        headers = text.splitlines()[0].split("\t")[1:]
        by_wedge = dict(zip(headers, cells))
        assert by_wedge["Near End [9]"] == "the near end truncation plane" and by_wedge["Far End [10]"] == "—"
        info.close()
        # with nothing cut, the table has no such row
        window.run("end_planes_set", near=False)
        window.changed()
        window.actions_by_key["wedge_info"].trigger()
        assert "Truncated By" not in window.wedge_info_window.text()
        window.wedge_info_window.close()
