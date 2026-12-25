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
    """Spec 005, decision 18: each wedge as the panel shows it, its cells after their headers and its line."""

    panel = window.wedges_panel
    return [panel.row_text(i) for i in range(len(panel.numbers()))]


def test_the_panel_lists_every_wedge_with_its_colour_and_number_and_stable_in_words():
    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        assert panel.isVisible() and window.actions_by_key["show_wedges_panel"].isChecked()
        assert panel.numbers() == [1, 3, 6, 8, 9, 10]
        assert panel.cell(0, "name") == "Floor [1]" and panel.cell(0, "fs") == "Stable"
        assert panel.cell(3, "name") == "Roof [8]" and panel.cell(3, "fs") == "0.000"
        # the units of the project with each value (B12): in the header of its column (decision 18)
        assert panel.headers() == ["Wedge", "FS", "Weight\n(kN)", "Pressure\n(kPa)"]
        assert panel.line(3).endswith("Falling")  # the mode, in words under its row
        # RF-24: a colour per number, the same everywhere; ten different ones
        assert len(set(WEDGE_COLOURS)) == 10 and wedge_colour(8) == WEDGE_COLOURS[7]
        icon = panel.row(3).icon(0).pixmap(4, 4).toImage().pixelColor(1, 1).name()
        assert icon == wedge_colour(8)
        # the codes that form no wedge say why, and RF-3: the prismatic ones (folded in one line: decision 18)
        panel.fold.setChecked(True)
        assert "Code 001" in panel.notes.text() and "prismatic" in panel.notes.text()


def test_the_critical_wedges_are_marked_in_the_list_and_in_the_status_bar():
    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        roof = panel.row(3)
        assert roof.font(0).bold() and roof.font(1).bold() and roof.child(0).font(0).bold()
        assert panel.line(3).startswith("◀ lowest FS, most pressure")
        assert not panel.row(1).font(0).bold() and "◀" not in panel.line(1)
        status = window.status_slot("wedges").text()
        assert status.startswith("Lowest FS: Roof [8] 0.000") and "Most pressure: Roof [8] 31.8" in status


def test_a_wedge_below_the_minimum_size_is_grey_with_its_reason():
    with program() as app:
        window = quick_start_window(app)
        window.run("excavation_set", minimum_size={"on": True, "weight": 1000.0}, compute=False)
        window.recompute()
        panel = window.wedges_panel
        item = panel.row(1)  # wedge 3, 998 kN
        assert "Not valid: Lighter than the minimum wedge size" in panel.line(1)
        assert item.toolTip(0) == "Lighter than the minimum wedge size"
        assert item.foreground(0).color().name() != panel.row(0).foreground(0).color().name()
        assert item.foreground(2).color() == item.foreground(0).color() == item.child(0).foreground(0).color()


def test_the_fields_chosen_are_those_of_the_panel_and_an_old_result_is_grey():
    with program() as app:
        window = quick_start_window(app)
        app.set_wedge_fields(["volume", "apex_height"])
        panel = window.wedges_panel
        assert panel.headers() == ["Wedge", "Volume\n(m³)", "Apex Height\n(m)"]
        assert panel.cell(0, "volume") in ("89.024", "89.02") and panel.cell(0, "fs") == ""
        assert panel.list.headerItem().toolTip(1) == "Wedge Volume (m³)"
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
        assert window.wedges_panel.row(0).data(0, Qt.ItemDataRole.UserRole) == 1


def test_in_spanish_and_in_the_dark_theme_the_panel_and_the_table_read_in_spanish():
    with program() as app:
        window = quick_start_window(app)
        app.change_theme("dark")
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        panel = window.wedges_panel
        assert panel.cell(0, "name") == "Solera [1]" and panel.cell(0, "fs") == "Estable"
        assert panel.headers() == ["Cuña", "FS", "Peso\n(kN)", "Presión\n(kPa)"]
        assert "menor FS" in panel.line(3) and panel.line(3).endswith("Cae")
        assert panel.list.headerItem().toolTip(3) == "Presión de sostenimiento necesaria (kPa)"
        assert panel.fold.text().endswith(" códigos sin cuña") and "Código 001" not in panel.notes.text()
        panel.fold.setChecked(True)
        assert "Código 001" in panel.notes.text()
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
        window.wedges_panel.fold.setChecked(True)  # decision 18: the codes are folded until opened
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


# ------------------------------------------------------------ change of 2026-12-20 (decision 18; R01-07 of the review)


def test_decision18_the_five_data_of_each_wedge_read_without_scrolling_sideways_in_both_languages():
    """RF-2 of R01-07: name, factor of safety, weight, pressure and mode at the width the panel opens with (a table of
    five columns would need some 600 px in Spanish: the numbers go in columns, the mode under them)."""

    from ogr_ui.i18n import set_language

    from ogr_infrablock.gui.wedges_panel import PANEL_WIDTH

    with program() as app:
        window = quick_start_window(app)
        for language in ("en", "es"):
            if language == "es":
                app.change_language("es")
                (window,) = app.windows()
                window.resize(1366, 768)
                window.show()
            for _ in range(10):
                qapp().processEvents()
            panel = window.wedges_panel
            # the column as narrow as it goes: the width the panel asks at first, or the least of the panels of the
            # column (off screen their letter is wider than that of Windows, where the column is 300 px)
            window.resizeDocks([panel], [PANEL_WIDTH], Qt.Orientation.Horizontal)
            for _ in range(10):
                qapp().processEvents()
            table = panel.list
            least = max(dock.minimumSizeHint().width() for dock in (window.axis_panel, window.view_panel, panel))
            assert panel.width() <= max(PANEL_WIDTH, least) + 2, (panel.width(), least)
            assert table.horizontalScrollBar().maximum() == 0, language
            assert table.header().length() <= table.viewport().width(), language
            for index in range(len(panel.numbers())):
                assert panel.cell(index, "fs") and panel.cell(index, "weight") and panel.cell(index, "required_pressure")
                assert panel.line(index), index  # the mode, always
            # a name that does not fit in its column wraps; nothing is cut: each row is as tall as its text
            row = panel.row(1)
            rect = table.visualItemRect(row)
            width = table.header().sectionSize(0) - table.iconSize().width() - 12
            need = table.fontMetrics().boundingRect(0, 0, width, 1000, Qt.TextFlag.TextWordWrap, row.text(0)).height()
            assert rect.height() >= need, (language, rect.height(), need)
            line = table.visualItemRect(row.child(0))
            assert line.width() >= table.viewport().width() - table.indentation() - 2  # the line takes the width
        set_language("en")


def test_decision18_the_codes_without_a_wedge_fold_in_one_line_that_opens_and_stays_open():
    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        data, _ = window.wedges_result()
        codes = len(data["not_formed"])
        assert codes >= 2
        assert panel.fold.isVisible() and not panel.fold.isChecked()
        assert panel.fold.text() == f"{codes} codes without a wedge"
        assert "Code " not in panel.notes.text()
        panel.fold.click()
        assert panel.notes.text().count("Code ") == codes
        # computed again, it stays as the user left it
        window.run("excavation_set", trend=46.0, compute=False)
        window.recompute()
        assert panel.fold.isChecked() and "Code " in panel.notes.text()
        panel.fold.click()
        assert "Code " not in panel.notes.text()


def test_decision18_the_ends_without_a_wedge_are_folded_and_the_other_notes_stay_in_view():
    from ogr_infrablock.core.messages import say

    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        data, _ = window.wedges_result()
        data = dict(data, not_formed=data["not_formed"][:1],
                    notes=[say("wedge.no_end", number=9).as_dict(), say("wedge.no_end", number=10).as_dict(),
                           say("wedge.thin_part", number=3).as_dict()],
                    seismic={"coefficient": 0.1, "direction": "sliding"})
        panel.show_wedges(data, "metric_kpa", window.wedge_fields(), True)
        assert panel.fold.text() == "1 code and 2 ends without a wedge"
        assert panel.fold.sizeHint().width() <= panel.fold.width()  # read whole, not cut
        shown = panel.notes.text()
        assert "No end wedge" not in shown and "Code " not in shown
        assert "Seismic force" in shown and len(shown.splitlines()) == 2  # the part left out and the earthquake
        panel.fold.setChecked(True)
        assert panel.notes.text().count("No end wedge") == 2


def test_decision18_the_notes_take_six_lines_at_most_and_scroll_from_the_first():
    from ogr_infrablock.core.messages import say

    with program() as app:
        window = quick_start_window(app)
        panel = window.wedges_panel
        data, _ = window.wedges_result()
        data = dict(data, notes=[say("wedge.thin_part", number=n).as_dict() for n in range(1, 13)])
        panel.show_wedges(data, "metric_kpa", window.wedge_fields(), True)
        for _ in range(5):
            qapp().processEvents()
        area, notes = panel.notes_area, panel.notes
        assert area.height() <= 6 * notes.fontMetrics().lineSpacing() + 4
        assert area.verticalScrollBar().maximum() > 0 and area.verticalScrollBar().value() == 0
        data = dict(data, notes=[say("wedge.thin_part", number=1).as_dict()])
        panel.show_wedges(data, "metric_kpa", window.wedge_fields(), True)
        qapp().processEvents()
        need = notes.heightForWidth(area.viewport().width())
        assert need <= area.height() <= need + 4 and area.verticalScrollBar().maximum() == 0  # one note, its height


def test_decision18_a_name_that_wraps_when_a_column_changes_width_gets_its_height():
    """R02-21: the columns of the numbers take the width of what they hold, so with other units (or other values) the
    column of the name changes width with the table as wide as before. Its rows kept the height of the old width: names
    cut («Lower Right …» without its number), or a gap. The heights are those of a layout made afresh."""

    def heights(table) -> list[int]:
        qapp().processEvents()
        rows = [table.topLevelItem(i) for i in range(table.topLevelItemCount())]
        return [table.visualItemRect(item).height() for row in rows for item in (row, row.child(0)) if item]

    with program() as app:
        window = quick_start_window(app)
        table = window.wedges_panel.list
        changed = 0
        for width in range(230, 331, 20):
            window.resizeDocks([window.wedges_panel], [width], Qt.Orientation.Horizontal)
            for units in ("metric_kpa", "metric_tonnes", "metric_kpa"):
                before = heights(table)
                window.run("settings_set", units=units)
                window.changed()
                shown = heights(table)
                table.doItemsLayout()
                assert shown == heights(table), (width, units)
                changed += shown != before
        assert changed, "no name wraps at these widths: the test checks nothing"
