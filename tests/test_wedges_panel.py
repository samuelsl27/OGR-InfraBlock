# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-16, RF-17, RF-19, RF-22 to RF-24: the panel of the wedges and the critical wedges in the status
bar, off screen, with the quick-start tutorial of the reference program put through the API."""

from __future__ import annotations

from _gui import program, qapp
from _reference import QUICK_START_SECTION
from PySide6.QtCore import Qt

from ogr_infrablock.gui.wedge_colours import WEDGE_COLOURS, wedge_colour


def quick_start_window(app):
    """A window with the quick-start tutorial (spec 005, ``_wedge_projects.quick_start``), computed."""

    window = app.new_project()
    window.resize(1366, 768)
    window.show()
    window.run("section_set", vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
    window.run("excavation_set", trend=45.0, compute=False)
    window.run("joints_set", compute=False,
               properties=[{"key": "rough", "name": "rough", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                           {"key": "smooth", "name": "smooth", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}],
               joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                       {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                       {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}])
    window.recompute()
    qapp().processEvents()
    return window


def texts(window) -> list[str]:
    items = window.wedges_panel.list
    return [items.item(i).text() for i in range(items.count())]


def test_the_panel_lists_every_wedge_with_its_colour_and_number_and_stable_in_words():
    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        assert panel.isVisible() and window.actions_by_key["show_wedges_panel"].isChecked()
        assert panel.numbers() == [1, 3, 6, 8, 9, 10]
        lines = texts(window)
        assert lines[0].startswith("Floor [1]") and "Factor of Safety: Stable" in lines[0]
        assert lines[3].startswith("Roof [8]") and "Factor of Safety: 0.000" in lines[3]
        assert "kN" in lines[1] and "kPa" in lines[1]  # the units of the project with each value (B12)
        # RF-24: a colour per number, the same everywhere; ten different ones
        assert len(set(WEDGE_COLOURS)) == 10 and wedge_colour(8) == WEDGE_COLOURS[7]
        icon = panel.list.item(3).icon().pixmap(4, 4).toImage().pixelColor(1, 1).name()
        assert icon == wedge_colour(8)
        # the two codes that form no wedge say why, and RF-3: the prismatic ones
        assert "Code 001" in panel.notes.text() and "prismatic" in panel.notes.text()


def test_the_critical_wedges_are_marked_in_the_list_and_in_the_status_bar():
    with program() as app:
        window = quick_start_window(app)
        roof = window.wedges_panel.list.item(3)
        assert roof.font().bold() and "lowest FS" in roof.text() and "most pressure" in roof.text()
        assert not window.wedges_panel.list.item(1).font().bold()
        status = window.status_slot("wedges").text()
        assert status.startswith("Lowest FS: Roof [8] 0.000") and "Most pressure: Roof [8] 31.8" in status


def test_a_wedge_below_the_minimum_size_is_grey_with_its_reason():
    with program() as app:
        window = quick_start_window(app)
        window.run("excavation_set", minimum_size={"on": True, "weight": 1000.0}, compute=False)
        window.recompute()
        item = window.wedges_panel.list.item(1)  # wedge 3, 998 kN
        assert "Not valid: Lighter than the minimum wedge size" in item.text()
        assert item.toolTip() == "Lighter than the minimum wedge size"
        assert item.foreground().color().name() != window.wedges_panel.list.item(0).foreground().color().name()


def test_the_fields_chosen_are_those_of_the_panel_and_an_old_result_is_grey():
    with program() as app:
        window = quick_start_window(app)
        app.set_wedge_fields(["volume", "apex_height"])
        line = texts(window)[0]
        assert "Wedge Volume: 89.024 m³" in line or "Wedge Volume: 89.02 m³" in line
        assert "Apex Height" in line and "Factor of Safety" not in line
        # an edit without computing leaves the list out of date, and says so
        app.set_auto_compute(False)
        window.run("excavation_set", trend=50.0, compute=False)
        window.changed()
        assert window.wedges_panel.state.isVisibleTo(window) and "Out of date" in window.wedges_panel.state.text()
        assert window.status_slot("wedges").text() == ""


def test_the_seismic_force_applied_is_written_under_the_list():
    with program() as app:
        window = quick_start_window(app)
        window.run("excavation_set", seismic={"on": True, "direction": "trend_plunge", "coefficient": 0.1,
                                              "trend": 90.0, "plunge": 0.0}, compute=False)
        window.recompute()
        assert "Seismic force: k = 0.1 towards 090/00" in window.wedges_panel.notes.text()


def test_the_panel_hides_and_shows_from_the_view_menu():
    with program() as app:
        window = quick_start_window(app)
        window.actions_by_key["show_wedges_panel"].trigger()
        assert not window.wedges_panel.isVisible()
        window.actions_by_key["show_wedges_panel"].trigger()
        assert window.wedges_panel.isVisible()
        assert window.wedges_panel.list.item(0).data(Qt.ItemDataRole.UserRole) == 1


def test_in_spanish_and_in_the_dark_theme_the_panel_and_the_table_read_in_spanish():
    with program() as app:
        window = quick_start_window(app)
        app.change_theme("dark")
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        lines = texts(window)
        assert lines[0].startswith("Solera [1]") and "Factor de seguridad: Estable" in lines[0]
        assert "Presión de sostenimiento necesaria" in lines[3] and "menor FS" in lines[3]
        assert "Código 001" in window.wedges_panel.notes.text()
        assert window.status_slot("wedges").text().startswith("Menor FS: Techo [8]")
        window.do_wedge_info()
        info = window.wedge_info_window
        assert info.windowTitle() == "Información de cuñas"
        assert info.table.horizontalHeaderItem(4).text() == "Frente cercano [9]"
        app.change_theme("light")


def test_decision11_the_notes_under_the_list_are_read_whole_from_their_first_line_and_take_no_room_when_none():
    """Decision 11 (2026-12-13): in a low panel the notes were cut at the top and at the bottom (63 px of the 89
    two long notes need at 1500×950); they scroll on their own, aligned at the top."""

    with program() as app:
        window = quick_start_window(app)
        window.resize(1500, 950)
        for _ in range(10):
            qapp().processEvents()
        notes = window.wedges_panel.notes
        assert notes.text().count("\n") >= 1  # two codes form no wedge: two long notes
        assert notes.height() >= notes.heightForWidth(notes.width()), "the notes are cut"
        assert notes.alignment() & Qt.AlignmentFlag.AlignTop  # what does not fit scrolls from the first line
        area = window.wedges_panel.notes_area
        assert area.isVisible() and area.verticalScrollBar().maximum() >= 0
        assert notes.width() <= area.viewport().width()  # nothing cut at the side either
        window.wedges_panel.show_wedges(None, "metric_kpa", (), True)
        qapp().processEvents()
        assert not area.isVisible()  # no notes, no room taken from the list
