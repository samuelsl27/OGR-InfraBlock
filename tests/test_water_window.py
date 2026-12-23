# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007: the water in the window, off screen.

T7: RF-1, RF-5 — the page «Water Pressure» of the joint properties of «Input Data». T8: RF-10, RF-11, RF-21 — the
dialog of the grid. T9: RF-15 — the grid in the view. T10: RF-9, RF-18 — the panel and «Wedge Information». T14
(change of 2026-12-09): RF-22 — the notes of the water whole in Spanish."""

from __future__ import annotations

from dataclasses import replace

from _gui import menu_tree, program, qapp

from ogr_ui import themes

from ogr_infrablock.core.water.model import WaterPressure


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _properties(window):
    window.actions_by_key["joint_properties"].trigger()
    qapp().processEvents()
    dialog = window.input_dialog
    editor = dialog.properties_editor
    editor.tabs.setCurrentWidget(dialog.water_page)
    return dialog, dialog.water_page


def _steps(window) -> list[str]:
    return window.document.history.steps()


def _shaft(window, length_on=True):
    project = window.document.project
    project = project.with_section("analysis", replace(project.section("analysis"), mode="shaft"))
    project = project.with_section("excavation", replace(project.section("excavation"), length_on=length_on,
                                                         length=10.0))
    window.document.edit("Project settings", project)
    window.refresh()


# ------------------------------------------------------------ T7: the page of the joint properties (RF-1, RF-5)


def test_rf1_the_page_of_a_property_puts_its_water_in_the_project_in_the_step_of_input_data():
    with program() as app:
        window = _window(app)
        dialog, page = _properties(window)
        assert dialog.properties_editor.tabs.tabText(1) == "Water Pressure"
        assert page.type_combo.currentData() == "none"
        page.type_combo.setCurrentIndex(page.type_combo.findData("constant"))
        page.pressure.set_internal(30.0)
        dialog.accept()
        prop = window.document.project.section("joints").properties[0]
        assert prop.water == WaterPressure("constant", 30.0)
        assert _steps(window) == ["Input data"]
        # the wedges carry it
        data, current = window.wedges_result()
        joint = next(w for w in data["wedges"] if w["valid"])["joints"][0]
        assert current and abs(joint["water_force"] - 30.0 * joint["area"]) < 1e-6
        # opened again, the page shows it; accepted unchanged, the water stays
        dialog, page = _properties(window)
        assert page.type_combo.currentData() == "constant" and page.pressure.internal_value() == 30.0
        dialog.accept()
        assert window.document.project.section("joints").properties[0].water == WaterPressure("constant", 30.0)


def test_rf1_the_types_of_the_other_mode_are_grey_with_their_reason():
    with program() as app:
        window = _window(app)
        _, page = _properties(window)
        model = page.type_combo.model()
        for kind, enabled in (("none", True), ("constant", True), ("elevation", True), ("surface", True),
                              ("grid", True), ("distance", False), ("plane", False)):
            item = model.item(page.type_combo.findData(kind))
            assert item.isEnabled() == enabled, kind
            assert enabled or item.toolTip() == "Only in a vertical shaft: choose it in Project Settings"
        window.input_dialog.reject()
        _shaft(window)
        _, page = _properties(window)
        model = page.type_combo.model()
        assert not model.item(page.type_combo.findData("elevation")).isEnabled()
        assert model.item(page.type_combo.findData("distance")).isEnabled()
        assert model.item(page.type_combo.findData("grid")).toolTip() == \
            "Only in a tunnel: in a vertical shaft the section is horizontal"


def test_rf5_the_fields_are_those_of_the_type_and_the_note_says_what_it_takes():
    with program() as app:
        window = _window(app)
        _, page = _properties(window)

        def shown(widget):
            return page.form.isRowVisible(widget)

        page.type_combo.setCurrentIndex(page.type_combo.findData("elevation"))
        # spec 012: the pressure shares its row with the button of its distribution
        assert shown(page.elevation) and shown(page.zero) and not shown(page.pressure_row) and not shown(page.distance)
        page.type_combo.setCurrentIndex(page.type_combo.findData("constant"))
        assert shown(page.pressure_row) and not shown(page.zero)
        page.type_combo.setCurrentIndex(page.type_combo.findData("grid"))
        assert not shown(page.zero)
        assert page.note.text() == "The water pressure grid has no points: give them in Analysis → Water Pressure " \
                                   "Grid..."
        page.type_combo.setCurrentIndex(page.type_combo.findData("surface"))
        assert page.note.text() == "There is no ground or truncation surface that fits the section: its joints " \
                                   "have no water"
        # a pressure is 0 or more: the box goes no lower (B8)
        page.type_combo.setCurrentIndex(page.type_combo.findData("constant"))
        page.pressure.set_internal(-5.0)
        assert page.pressure.internal_value() == 0.0 and page.invalid_reason() == ""


def test_rf5_zero_pressure_on_the_boundary_and_the_elevation_go_to_the_project():
    with program() as app:
        window = _window(app)
        dialog, page = _properties(window)
        page.type_combo.setCurrentIndex(page.type_combo.findData("elevation"))
        page.elevation.set_internal(12.5)
        page.zero.setChecked(True)
        dialog.accept()
        water = window.document.project.section("joints").properties[0].water
        assert (water.type, water.elevation, water.zero_on_boundary) == ("elevation", 12.5, True)


def test_decision31_the_zero_pressure_on_the_boundary_says_it_is_an_assumption_and_where_it_falls_short():
    """R01-21: with its limit (``test_water_drained``, against the closed form), in English and in Spanish."""

    from ogr_ui.i18n import set_language

    for language, said in (("en", ("up to the hydrostatic one", "an assumption, usually conservative",
                                   "deeper than the excavation is wide it can give less")),
                           ("es", ("hasta la hidrostática", "una hipótesis, prudente por lo general",
                                   "más que el ancho de la excavación puede dar menos"))):
        with program() as app:
            set_language(language)
            _dialog, page = _properties(_window(app))
            assert all(text in page.zero.toolTip() for text in said), page.zero.toolTip()


def test_the_page_in_spanish_and_dark_and_a_shaft_without_length_says_so():
    from ogr_ui.i18n import set_language

    with program() as app:
        app.qapp.setStyleSheet("")
        themes.apply_theme(app.qapp, "dark")
        set_language("es")
        window = _window(app)
        _shaft(window, length_on=False)
        dialog, page = _properties(window)
        assert dialog.properties_editor.tabs.tabText(1) == "Presión de agua"
        assert page.type_combo.itemText(page.type_combo.findData("distance")) == "Distancia sobre el frente de techo"
        page.type_combo.setCurrentIndex(page.type_combo.findData("distance"))
        assert page.note.text() == "La profundidad se mide desde el frente de techo: marca «Longitud del túnel» " \
                                   "en la pestaña «General»"


def test_rf22_the_notes_of_the_water_read_whole_in_spanish_in_the_panel():
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app)
        joints = window.run("joints_get")["joints"]
        prop = {**joints["properties"][0], "water": {"type": "distance"}}  # a type of a shaft, in a tunnel
        window.run("joints_set", properties=[prop])
        window.recompute()
        qapp().processEvents()
        notes = window.wedges_panel.notes.text()
        # the name of the property, as a project made in Spanish names it (spec 001, decision 57; R01-28)
        assert ("La presión de agua «Distancia sobre el frente de techo» de la propiedad de junta «Propiedad de junta "
                "1» es para un pozo vertical: sus juntas no llevan agua") in notes, notes
        # the API gives the English, with which fields are terms
        data, _ = window.wedges_result()
        note = next(n for n in data["notes"] if n["code"] == "water.mode")
        assert note["terms"] == ["type", "mode"] and "for a vertical shaft" in note["message"]


# ------------------------------------------------------------ T8: the dialog of the grid (RF-10, RF-11, RF-21)


def _grid_dialog(window):
    window.actions_by_key["water_grid"].trigger()
    qapp().processEvents()
    return window.grid_dialog_water


def test_rf10_the_grid_is_in_the_analysis_menu_and_in_the_command_search():
    with program() as app:
        window = _window(app)
        action = window.actions_by_key["water_grid"]
        assert window.menus["analysis"].actions().count(action) == 1 and action.isEnabled()
        assert action.text() == "Water Pressure Grid..."
        # in a shaft it is grey and says why (B6)
        _shaft(window)
        assert not action.isEnabled()
        assert action.statusTip() == "In a vertical shaft the section is horizontal: the water is given by depth " \
                                     "(Joint Properties)"


def test_rf10_rf11_the_dialog_takes_points_with_the_unit_of_their_kind_and_puts_them_in_one_step():
    with program() as app:
        window = _window(app)
        dialog = _grid_dialog(window)
        assert dialog.windowTitle() == "Water Pressure Grid" and dialog.table.columnCount() == 3
        assert dialog.table.horizontalHeaderItem(2).text() == "Pore pressure (kPa)"
        assert dialog.method.currentData() == "local_thin_plate_spline"
        assert dialog.paste_text("x\ty\tu\n0\t0\t10\n5\t0\t20,5\n0\t5\t30")
        dialog.method.setCurrentIndex(dialog.method.findData("delaunay"))
        assert dialog.values() == {"points": [[0.0, 0.0, 10.0], [5.0, 0.0, 20.5], [0.0, 5.0, 30.0]],
                                   "kind": "pore_pressure", "method": "delaunay", "drained": False}
        # a head is a length: the header says it and the numbers are read in metres as they are written
        dialog.kind.setCurrentIndex(dialog.kind.findData("total_head"))
        assert dialog.table.horizontalHeaderItem(2).text() == "Total head (m)"
        dialog.accept()
        grid = window.document.project.section("water").grid
        assert grid.kind == "total_head" and grid.method == "delaunay" and grid.points[1] == (5.0, 0.0, 20.5)
        assert _steps(window) == ["Water pressure grid"]
        window.actions_by_key["undo"].trigger()
        assert window.document.project.section("water").grid.count == 0


def test_rf21_two_rows_at_one_place_with_different_values_leave_ok_grey_saying_which():
    with program() as app:
        window = _window(app)
        dialog = _grid_dialog(window)
        dialog.paste_text("0 0 10\n5 0 20\n\n0 0 30")
        ok = dialog.buttons.button(dialog.buttons.StandardButton.Ok)
        assert not ok.isEnabled()
        assert dialog.message.text() == "Rows 1 and 3 are at the same place with different values"
        # the same point with the same value is one: accepted
        dialog.table.item(2, 2).setText("10")
        assert ok.isEnabled()


def test_rf11_a_grid_is_imported_and_exported_in_the_units_of_the_project():
    import tempfile
    from pathlib import Path
    from unittest import mock

    with program() as app:
        window = _window(app)
        dialog = _grid_dialog(window)
        folder = Path(tempfile.mkdtemp())
        source = folder / "grid.csv"
        source.write_text("X (m),Y (m),Pore pressure (kPa)\n1,2,30\n4,2,40\n1,6,50\n", encoding="utf-8")
        with mock.patch("ogr_infrablock.gui.questions.open_text_path", return_value=str(source)):
            dialog.import_file()
        assert dialog.points() == [(1.0, 2.0, 30.0), (4.0, 2.0, 40.0), (1.0, 6.0, 50.0)]
        target = folder / "out.csv"
        with mock.patch("ogr_infrablock.gui.questions.save_text_path", return_value=str(target)):
            dialog.export_file()
        assert target.read_text(encoding="utf-8").splitlines() == [
            "X (m),Y (m),Pore pressure (kPa)", "1.0,2.0,30.0", "4.0,2.0,40.0", "1.0,6.0,50.0"]


def test_the_dialog_of_the_grid_in_spanish_and_dark():
    from ogr_ui.i18n import set_language

    with program() as app:
        app.qapp.setStyleSheet("")
        themes.apply_theme(app.qapp, "dark")
        set_language("es")
        window = _window(app)
        dialog = _grid_dialog(window)
        assert dialog.windowTitle() == "Malla de presiones de agua"
        assert dialog.table.horizontalHeaderItem(2).text() == "Presión de poro (kPa)"
        assert dialog.method.itemText(dialog.method.findData("chugh")) == "Chugh"
        assert dialog.buttons.button(dialog.buttons.StandardButton.Ok).text() == "Aceptar"


# ------------------------------------------------------------ T9: the grid in the view (RF-15)


def test_rf15_the_view_draws_the_points_of_the_grid_and_their_values_when_asked():
    with program() as app:
        window = _window(app)
        window.run("water_grid_set", points=[[1, 2, 30], [4, 2, 45.5]], compute=False)
        window.refresh()
        assert window.view.water_points == ((1.0, 2.0), (4.0, 2.0)) and window.view.water_labels == ()
        action = window.actions_by_key["water_grid_values"]
        assert menu_tree(window.menus["view"]).count(action) == 1 and not action.isChecked()
        action.trigger()
        assert action.isChecked() and app.water_grid_values()
        assert window.view.water_labels == ("30.00 kPa", "45.50 kPa")
        window.view.grab()  # it paints
        # a head is written as a length
        window.run("water_grid_set", kind="pressure_head", compute=False)
        window.refresh()
        assert window.view.water_labels == ("30.00 m", "45.50 m")
        action.trigger()
        assert window.view.water_labels == () and not app.water_grid_values()


# ------------------------------------------------------------ T10: the panel and «Wedge Information» (RF-9, RF-18)


def _steep_roof(window, pressure):
    """Steep joints whose roof wedge falls dry and that the water on J3 presses against the others (RF-18)."""

    window.run("section_set", vertices=[[-3, 0], [3, 0], [3, 6], [-3, 6]], compute=False)
    water = {"type": "constant", "pressure": pressure}
    window.run("joints_set", joints=[{"dip": 85, "dip_direction": 0, "property": "dry"},
                                     {"dip": 80, "dip_direction": 120, "property": "dry"},
                                     {"dip": 75, "dip_direction": 240, "property": "wet"}],
               properties=[{"key": "dry", "name": "Dry", "parameters": {"mohr_coulomb": [0, 35, 0]}},
                           {"key": "wet", "name": "Wet", "parameters": {"mohr_coulomb": [0, 35, 0]}, "water": water}],
               compute=True)
    window.refresh()


def test_rf18_the_panel_and_the_information_say_which_wedge_the_water_raises():
    with program() as app:
        window = _window(app)
        _steep_roof(window, 50.0)
        texts = {n: window.wedges_panel.row_text(i) for i, n in enumerate(window.wedges_panel.numbers())}
        assert "The water raises its factor of safety" in texts[8]
        data, _ = window.wedges_result()
        raised = {w["number"] for w in data["wedges"] if w["water_raises_fs"]}
        assert 8 in raised and raised != set(texts)  # the panel says it of those, and only of those
        assert all(("water raises" in t) == (n in raised) for n, t in texts.items())
        window.actions_by_key["wedge_info"].trigger()
        info = window.wedge_info_window
        table = info.table
        # the last of the extra rows but «Position» (spec 005, decision 20, R01-06: the end wedges of this section slide)
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        last = labels.index("Water and FS")
        assert labels[last + 1:] in ([], ["Position"]), labels
        columns = {table.horizontalHeaderItem(c).text(): c for c in range(table.columnCount())}
        roof = next(c for title, c in columns.items() if title.endswith("[8]"))
        assert table.item(last, roof).text() == "The water raises its factor of safety"
        # RF-9: the water force of each joint, chosen in the filter, written with its unit
        window.app.set_wedge_fields(["fs", "water_force"])
        info.refresh()
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        row = labels.index("Joint Water Force — J3")
        assert table.item(row, roof).text().endswith(" kN") and table.item(row, roof).text() != "0.00 kN"
        # dry, no such row
        _steep_roof(window, 0.0)
        info.refresh()
        assert "Water and FS" not in [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]


def test_rf15_zoom_all_frames_the_points_of_the_grid_with_the_section():
    with program() as app:
        window = _window(app)
        window.run("water_grid_set", points=[[-30, -20, 30], [40, 25, 45]], compute=False)
        window.refresh()
        x0, y0, x1, y1 = window.view.visible_rect()
        assert x0 <= -30 and y0 <= -20 and x1 >= 40 and y1 >= 25


# ------------------------------------------------------------ T20, T21 (change of 2026-12-21, R01-20): the excavation
# that drains in the dialog (RF-23, RF-24, RF-26) and the pressure of the grid in the view (RF-27)


def test_rf24_rf26_ticking_the_box_takes_the_modified_chugh_and_greys_the_others_saying_why():
    from ogr_ui.themes import theme_color

    with program() as app:
        window = _window(app)
        dialog = _grid_dialog(window)
        assert not dialog.drained.isChecked() and dialog.drained.text() == "The excavation drains"
        assert dialog.note.text().startswith("The values are interpolated as they are given and turned into pressure")
        assert dialog.risk.styleSheet() == f"color: {theme_color('muted')};"  # there, but not acting
        model = dialog.method.model()
        assert all(model.item(row).isEnabled() for row in range(dialog.method.count()))
        dialog.drained.setChecked(True)
        assert dialog.method.currentData() == "modified_chugh"
        for row in range(dialog.method.count()):
            item = model.item(row)
            if dialog.method.itemData(row) == "modified_chugh":
                assert item.isEnabled() and item.toolTip() == ""
            else:
                assert not item.isEnabled() and item.toolTip() == ("With the excavation draining, the other methods "
                                                                   "fall well below the pressure near it")
        assert dialog.risk.styleSheet() == f"color: {theme_color('warning')};"
        assert dialog.risk.text().endswith("with no points near it, the small wedges may take less water than they have.")
        dialog.paste_text("0 -3 30\n10 -3 40\n5 12 20")
        assert dialog.values()["drained"] is True
        dialog.accept()
        grid = window.document.project.section("water").grid
        assert grid.drained and grid.method == "modified_chugh" and _steps(window) == ["Water pressure grid"]
        # opened again it shows it; unticked, every method is there again and the method stays
        dialog = _grid_dialog(window)
        assert dialog.drained.isChecked() and dialog.method.currentData() == "modified_chugh"
        dialog.drained.setChecked(False)
        assert all(dialog.method.model().item(row).isEnabled() for row in range(dialog.method.count()))
        assert dialog.method.currentData() == "modified_chugh"
        assert dialog.risk.styleSheet() == f"color: {theme_color('muted')};"
        dialog.reject()


def test_rf26_the_dialog_says_what_it_interpolates_in_spanish():
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app)
        dialog = _grid_dialog(window)
        dialog.drained.setChecked(True)
        assert dialog.drained.text() == "La excavación drena"
        assert dialog.note.text().startswith("Los valores se interpolan tal como se dan y se pasan a presión")
        assert dialog.risk.text().endswith("sin puntos cerca, las cuñas pequeñas pueden llevar menos agua de la que "
                                           "tienen.")
        assert dialog.method.currentText() == "Chugh modificado"


def test_rf27_the_view_colours_the_pressure_of_the_grid_with_its_legend_when_asked():
    with program() as app:
        window = _window(app)
        action = window.actions_by_key["water_grid_pressure"]
        assert menu_tree(window.menus["view"]).count(action) == 1 and action.text() == "Water Grid Pressure"
        # without points it is grey and says why (B6)
        assert not action.isEnabled()
        assert action.statusTip() == ("The water pressure grid has no points: give them in Analysis → Water Pressure "
                                      "Grid...")
        window.run("water_grid_set", points=[[-8, -8, 30], [8, -8, 40], [8, 8, 20], [-8, 8, 10]], compute=False)
        window.refresh()
        assert action.isEnabled() and not action.isChecked() and window.view.water_image is None
        action.trigger()
        assert action.isChecked() and app.water_grid_pressure()
        view = window.view
        assert view.water_image is not None and view.water_box == (-8.0, -8.0, 8.0, 8.0)
        assert view.water_legend.isVisible()
        assert view.water_legend._title == "Water pressure (kPa)"
        low, high = view.water_legend.value_range()
        assert 9.0 < low < high <= 40.0
        # nothing inside the excavation: the pixel at its centre is transparent, one near a corner is not
        image = view.water_image
        assert image.pixelColor(image.width() // 2, image.height() // 2).alpha() == 0
        assert image.pixelColor(1, 1).alpha() == 255
        view.grab()  # it paints
        # in a shaft the grid is not used: grey, and the colour goes
        _shaft(window)
        assert not action.isEnabled() and view.water_image is None and not view.water_legend.isVisible()
        assert action.statusTip() == "In a vertical shaft the water pressure grid is not used: the water is given by depth"


def test_rf27_the_pressure_follows_the_box_and_goes_when_unticked():
    with program() as app:
        window = _window(app)
        window.run("water_grid_set", points=[[-8, -8, 30], [8, -8, 40], [8, 8, 20], [-8, 8, 10]], compute=False)
        window.refresh()
        action = window.actions_by_key["water_grid_pressure"]
        action.trigger()
        before = window.view.water_legend.value_range()
        # ticking the box puts the boundary at zero pressure: the lowest pressure is now near zero
        window.run("water_grid_set", method="modified_chugh", drained=True, compute=False)
        window.refresh()
        after = window.view.water_legend.value_range()
        assert before[0] > 10.0 and after[0] < 0.1  # at the centre of the cells next to the boundary
        action.trigger()
        assert not app.water_grid_pressure() and window.view.water_image is None
        assert not window.view.water_legend.isVisible()
