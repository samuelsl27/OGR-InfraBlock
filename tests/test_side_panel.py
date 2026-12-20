# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, change of 2026-12-20 (R01-07 of the review), decisions 56 to 58: the column of the panels gives the list
of the wedges the height the others do not use, the panel of the view offers the wedges and the bolts of the support
designers, and the window remembers how its panels are laid out. Off screen, with the quick-start tutorial."""

from __future__ import annotations

from _gui import program, qapp
from test_wedges_panel import quick_start_window

from PySide6.QtCore import QByteArray


def settle(times: int = 12) -> None:
    for _ in range(times):
        qapp().processEvents()


def sized(app, width: int = 1920, height: int = 1009):
    """The quick-start tutorial in a window of ``width``×``height`` (1009: maximized on a screen of 1080 with the bar
    of the system), computed and laid out."""

    window = quick_start_window(app)
    window.resize(width, height)
    settle()
    return window


def whole_wedges(window) -> int:
    """How many wedges of the list are read whole, their row and their line, without scrolling."""

    table = window.wedges_panel.list
    height = table.viewport().height()
    count = 0
    for index in range(table.topLevelItemCount()):
        row = table.topLevelItem(index)
        rect = table.visualItemRect(row)
        if row.childCount():
            rect = rect.united(table.visualItemRect(row.child(0)))
        count += rect.top() >= 0 and rect.bottom() <= height
    return count


def column(window) -> int:
    return sum(dock.height() for dock in (window.axis_panel, window.view_panel, window.wedges_panel))


# ------------------------------------------------------------ decision 56 (RF-1 of R01-07)


def test_decision56_in_the_section_the_panel_of_the_view_is_its_line_and_the_list_takes_the_rest():
    with program() as app:
        window = sized(app)
        panel = window.view_panel
        assert window.current_view == "section" and panel.pages.currentWidget() is panel.none
        assert panel.area.height() <= panel.none.heightForWidth(panel.area.viewport().width()) + 2
        assert window.wedges_panel.height() > column(window) // 2  # it was a quarter, under 567 px of nothing
        assert whole_wedges(window) == 6


def test_decision56_in_3d_the_panel_of_the_view_is_as_tall_as_its_page_and_gives_it_back():
    with program() as app:
        window = sized(app)
        panel = window.view_panel
        before = window.wedges_panel.height()
        window.set_view("wedges3d")
        settle()
        assert panel.pages.currentWidget() is panel.options
        assert panel.area.height() == panel._need() and panel.area.verticalScrollBar().maximum() == 0
        assert window.wedges_panel.height() < before
        assert whole_wedges(window) >= 4  # the validation of R01-07: four wedges of the tutorial at 1920×1080
        window.set_view("section")
        settle()
        assert window.wedges_panel.height() == before


def test_decision56_the_boxes_of_the_chosen_wedges_appear_only_with_chosen_wedges():
    with program() as app:
        window = sized(app)
        window.set_view("wedges3d")
        settle()
        panel = window.view_panel
        assert not panel.chosen.isVisibleTo(panel)
        need = panel._need()
        window.set_wedge_visibility("chosen")
        settle()
        assert panel.chosen.isVisibleTo(panel) and panel.chosen.count() == 6
        assert panel._need() > need and panel.area.height() == panel._need()


def test_decision56_the_triangles_and_the_options_of_the_contours_appear_only_with_a_contour():
    with program() as app:
        window = sized(app)
        window.set_view("wedges3d")
        settle()
        panel = window.view_panel
        assert panel.contour.isVisibleTo(panel)
        assert not panel.mesh.isVisibleTo(panel) and not panel.contour_options.isVisibleTo(panel)
        need = panel._need()
        window.set_contour("normal_stress")
        settle()
        assert panel.mesh.isVisibleTo(panel) and panel.contour_options.isVisibleTo(panel)
        assert panel._need() > need and panel.area.height() == panel._need()
        window.set_contour("none")
        settle()
        assert panel._need() == need


def test_decision56_in_a_short_window_the_list_keeps_its_least_and_the_panel_of_the_view_scrolls():
    with program() as app:
        window = sized(app, 1366, 697)
        window.set_view("wedges3d")
        settle()
        table = window.wedges_panel.list
        assert table.height() >= table.minimumSizeHint().height()
        assert whole_wedges(window) >= 2
        panel = window.view_panel
        assert panel.area.height() < panel._need() and panel.area.verticalScrollBar().maximum() > 0
        assert panel.area.horizontalScrollBar().maximum() == 0  # cut at the side, never


def test_decision56_the_panel_of_the_axis_is_as_tall_as_its_fields():
    with program() as app:
        window = sized(app)
        body = window.axis_panel.widget()
        assert body.height() <= body.sizeHint().height() + 1 and body.maximumHeight() == body.height()


def test_decision56_a_floating_panel_of_the_view_changes_view_without_failing():
    with program() as app:
        window = sized(app)
        window.view_panel.setFloating(True)
        window.set_view("wedges3d")
        settle()
        window.set_view("section")
        settle()
        assert whole_wedges(window) == 6
        window.view_panel.setFloating(False)


# ------------------------------------------------------------ decision 57 (RF-4 of R01-07)


def test_decision57_the_perimeter_designer_offers_and_draws_the_wedges_and_the_bolts_chosen():
    with program() as app:
        window = sized(app)
        window.actions_by_key["perimeter_designer"].trigger()
        settle()
        panel = window.view_panel
        assert panel.pages.currentWidget() is panel.options
        assert panel.wedges_group.isVisibleTo(panel) and panel.wedges.isVisibleTo(panel)
        assert panel.bolts_group.isVisibleTo(panel) and panel.bolts.isVisibleTo(panel)
        for part in (panel.failure, panel.translation_group, panel.contours_group, panel.ends, panel.linked):
            assert not part.isVisibleTo(panel)
        drawn = lambda: sorted(n for n, _, _, _ in window.view.scene.wedges)  # noqa: E731
        assert drawn() == [1, 3, 6, 8]
        # the same choice as the 3D views, in the panel and in «View» (rule 3)
        submenu, entries = window.view_submenus["wedges"]
        assert all(action.isEnabled() for action in entries.values())
        window.set_wedge_visibility("below_design")
        assert drawn() == [6, 8] and panel.wedges.currentData() == "below_design"
        assert window.actions_by_key["show_all_wedges"].isEnabled()
        window.set_wedge_visibility("all")
        window.set_wedge_visibility("chosen")  # it starts with those shown: all
        window.choose_wedge(6, False)
        window.choose_wedge(8, False)
        assert drawn() == [1, 3] and panel.chosen.isVisibleTo(panel)
        entries["none"].trigger()
        assert drawn() == [] and window.view.scene.numbers == {}
        window.actions_by_key["show_all_wedges"].trigger()
        assert drawn() == [1, 3, 6, 8]
        # the bolts: the preference of the designers, from the panel (their own since R01-08: decision 36 of spec 009,
        # every bolt by default; that of the 3D views stays as it was)
        assert panel.bolts.currentData() == "all" and window.actions_by_key["bolts_all"].isChecked()
        index = panel.bolts.findData("crossing")
        panel.bolts.setCurrentIndex(index)
        panel.bolts.activated.emit(index)
        assert app.designer_bolt_visibility() == "crossing" and window.actions_by_key["bolts_crossing"].isChecked()
        assert app.bolt_visibility() == "crossing"
        app.set_designer_bolt_visibility("all")


def test_decision57_the_end_designer_offers_its_end_wedges_and_the_bolts():
    with program() as app:
        window = sized(app)
        window.actions_by_key["end_designer"].trigger()
        settle()
        panel = window.view_panel
        assert panel.wedges_group.title() == "End Wedge Visibility"
        assert panel.ends.isVisibleTo(panel) and not panel.wedges.isVisibleTo(panel)
        assert not panel.chosen.isVisibleTo(panel) and not panel.failure.isVisibleTo(panel)
        assert panel.ends.currentData() == "near"
        index = panel.ends.findData("far")
        panel.ends.setCurrentIndex(index)
        panel.ends.activated.emit(index)
        assert window.end_shown == ("far",) and window.actions_by_key["end_far"].isChecked()
        assert [n for n, _, _, _ in window.view.scene.wedges] == [10]
        window.actions_by_key["end_both"].trigger()
        assert panel.ends.currentData() == "both"
        # the 3D views keep their own: their group is «Wedge Visibility» again, with all its parts
        window.set_view("wedges3d")
        settle()
        assert panel.wedges_group.title() == "Wedge Visibility" and panel.wedges.isVisibleTo(panel)
        assert panel.failure.isVisibleTo(panel) and panel.contours_group.isVisibleTo(panel)


def test_decision57_in_spanish_the_designers_read_in_spanish():
    from ogr_ui.i18n import set_language

    with program() as app:
        sized(app)
        app.change_language("es")
        (window,) = app.windows()
        window.resize(1920, 1009)
        window.show()
        window.actions_by_key["end_designer"].trigger()
        settle()
        panel = window.view_panel
        assert panel.wedges_group.title() == "Cuñas de frente visibles"
        assert panel.ends.itemText(0) == "Cuña del frente cercano"
        window.actions_by_key["opening_section_view"].trigger()
        settle()
        assert panel.none.text().startswith("Esta vista no tiene opciones aquí")
        set_language("en")


# ------------------------------------------------------------ decision 58 (RF-5 of R01-07)


def test_decision58_a_new_window_takes_the_panels_as_the_last_one_closed_left_them():
    from PySide6.QtCore import Qt

    with program() as app:
        window = sized(app)
        window.resizeDocks([window.wedges_panel], [430], Qt.Orientation.Horizontal)
        window.actions_by_key["show_axis_panel"].trigger()
        settle()
        assert window.wedges_panel.width() == 430 and window.axis_panel.isHidden()
        window.closing_quietly = True
        window.close()
        settle()
        new = app.new_project()
        new.resize(1920, 1009)
        settle()
        assert new.axis_panel.isHidden() and not new.actions_by_key["show_axis_panel"].isChecked()
        assert new.actions_by_key["show_wedges_panel"].isChecked() and not new.wedges_panel.isHidden()
        assert abs(new.wedges_panel.width() - 430) <= 2, new.wedges_panel.width()
        # and the axis comes back from «View», as always
        new.actions_by_key["show_axis_panel"].trigger()
        assert new.axis_panel.isVisible()


def test_decision58_a_new_language_keeps_the_panels_of_the_window():
    from PySide6.QtCore import Qt
    from ogr_ui.i18n import set_language

    with program() as app:
        window = sized(app)
        window.resizeDocks([window.wedges_panel], [410], Qt.Orientation.Horizontal)
        window.actions_by_key["show_view_panel"].trigger()
        settle()
        app.change_language("es")
        (window,) = app.windows()
        settle()
        assert window.view_panel.isHidden() and not window.actions_by_key["show_view_panel"].isChecked()
        assert abs(window.wedges_panel.width() - 410) <= 2, window.wedges_panel.width()
        set_language("en")


def test_decision58_a_state_that_does_not_read_leaves_the_panels_as_they_start():
    from ogr_infrablock.gui.app import PANELS_KEY

    with program() as app:
        app._set(PANELS_KEY, QByteArray(b"not the state of a window"))
        window = sized(app)
        for dock, key in ((window.axis_panel, "show_axis_panel"), (window.view_panel, "show_view_panel"),
                          (window.wedges_panel, "show_wedges_panel")):
            assert dock.isVisible() and window.actions_by_key[key].isChecked()
        assert not window.restore_panels("text") and not window.restore_panels(QByteArray())
