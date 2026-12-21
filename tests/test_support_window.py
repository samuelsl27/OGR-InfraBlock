# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009: the support in the window, off screen (RF-1 to RF-5, RF-9, RF-11 to RF-13, RF-15 to RF-19, RF-25 to
RF-29, RF-31).

The quick-start tutorial of the reference program is put through the API; the commands take points as the view and
the X,Y entry give them (``test_section_commands.py``)."""

from __future__ import annotations

from _gui import program, qapp
from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL, SUPPORT_TUTORIAL_POINTS
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLabel, QPushButton


from ogr_coreblock.support import BoltType

from ogr_infrablock.gui.support_commands import PickItems, PickPoint, PickStretch

START, END = SUPPORT_TUTORIAL_POINTS


def _window(app, end_wedges: bool = True):
    window = app.new_project()
    window.resize(1366, 768)
    window.run("section_set", vertices=[list(v) for v in QUICK_START_SECTION])
    window.run("excavation_set", trend=45.0, plunge=0.0)
    window.run("joints_set", joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                                     {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                                     {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
               properties=[{"key": "rough", "name": "Rough", "model": "mohr_coulomb",
                            "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                           {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
                            "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    if not end_wedges:
        window.run("settings_set", end_wedges=False)
    window.recompute()
    qapp().processEvents()
    return window


def _click(window, x, y):
    window.view.picked.emit(float(x), float(y))


def _support(window):
    return window.document.project.section("support")


def _fs(window) -> dict[int, float]:
    data, _ = window.wedges_result()
    return {w["number"]: w["fs"] for w in data["wedges"]}


def _accept(dialog):
    dialog.accept()
    qapp().processEvents()


# ------------------------------------------------------------ T8: the designers (RF-1 to RF-3, RF-27)


def test_rf1_rf2_the_designers_are_modes_of_the_view_in_the_menu_view_with_their_shortcuts():
    with program() as app:
        window = _window(app)
        actions = window.actions_by_key
        assert actions["perimeter_designer"].shortcut().toString() == "Ctrl+7"
        assert actions["end_designer"].shortcut().toString() == "Ctrl+8"
        assert actions["opening_section_view"].isChecked() and window.view.scene is None
        actions["perimeter_designer"].trigger()
        assert window.view_mode == "perimeter" and actions["perimeter_designer"].isChecked()
        scene = window.view.scene
        # the valid perimeter wedges in their colours with their numbers (B4)
        assert sorted(n for n, _, _, _ in scene.wedges) == [1, 3, 6, 8]
        window.view.grab()
        actions["end_designer"].trigger()
        assert sorted(n for n, _, _, _ in window.view.scene.wedges) == [9]
        actions["end_both"].trigger()
        assert sorted(n for n, _, _, _ in window.view.scene.wedges) == [9, 10]
        window.view.grab()
        actions["opening_section_view"].trigger()
        assert window.view.scene is None


def test_rf3_without_a_section_or_end_wedges_the_designers_are_grey_with_their_reason():
    with program() as app:
        window = _window(app, end_wedges=False)
        actions = window.actions_by_key
        assert actions["perimeter_designer"].isEnabled()
        assert not actions["end_designer"].isEnabled() and "end wedges" in actions["end_designer"].statusTip()
        assert not actions["add_end_bolt_pattern"].isEnabled()
        window.run("section_delete")
        window.refresh()
        for key in ("perimeter_designer", "add_bolt_pattern", "add_pressure"):
            assert not actions[key].isEnabled() and "no section" in actions[key].statusTip().lower()


def test_rf27_the_bolts_drawn_follow_the_visibility_chosen():
    """Changed by decision 36 (R01-08, RF-7): the designers have their own visibility, every bolt by default."""

    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": list(START), "end": list(END)})
        window.recompute()
        window.actions_by_key["perimeter_designer"].trigger()
        assert len(window.view.scene.bolts) == 27 and app.designer_bolt_visibility() == "all"
        assert window.actions_by_key["bolts_all"].isChecked()
        window.actions_by_key["bolts_crossing"].trigger()
        crossing = len(window.view.scene.bolts)
        assert 0 < crossing < 27 and all(b[5] for b in window.view.scene.bolts)
        assert app.designer_bolt_visibility() == "crossing" and app.bolt_visibility() == "crossing"
        window.actions_by_key["bolts_none"].trigger()
        assert window.view.scene.bolts == []
        window.actions_by_key["bolts_all"].trigger()
        assert len(window.view.scene.bolts) == 27


# ------------------------------------------------------------ T9: adding (RF-4, RF-5, RF-9, RF-11–RF-13, RF-15–RF-18)


def test_rf5_rf11_a_pattern_is_added_with_its_dialog_and_two_points_with_its_preview_and_r():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_bolt_pattern"].trigger()
        assert window.view_mode == "perimeter"  # decision 2: the command takes the window to its designer
        dialog = window.support_dialog
        # RF-9: the largest apex height of the perimeter wedges at its foot (5.00 m in the reference, capture 059)
        note = dialog.findChild(type(dialog.reason_label), "apex_note")
        assert note is not None and "5" in note.text()
        dialog.length.set_internal(5.0)
        _accept(dialog)
        command = window.command
        assert isinstance(command, PickStretch)
        _click(window, *START)
        command.moved(*END)
        assert "27" in window.status_slot("command").text() and len(window.view.scene.preview["bolts"]) == 27
        # «r» turns it round: the other way, the floor
        window.actions_by_key["reverse_direction"].trigger()
        assert command.count() != 27
        window.actions_by_key["reverse_direction"].trigger()
        _click(window, *END)
        assert window.command is None and len(_support(window).patterns) == 1
        assert window.document.history.undo_name() == "Add bolt pattern"
        fs = _fs(window)
        for number, expected in SUPPORT_TUTORIAL["mechanical 1.5 x 2.5"].items():
            assert abs(fs[number] - expected) < 5e-4


def test_rf12_rf17_rf18_a_spot_bolt_a_layer_and_a_pressure_are_added():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_spot_bolt"].trigger()
        _accept(window.support_dialog)
        assert isinstance(window.command, PickPoint)
        _click(window, 271.0, 321.0)  # off the boundary: taken at its nearest point
        assert _support(window).spot_bolts[0].point == (271.0, 320.0)
        window.actions_by_key["add_shotcrete_layer"].trigger()
        _accept(window.support_dialog)
        _click(window, *START)
        _click(window, *END)
        assert len(_support(window).shotcrete_layers) == 1
        window.actions_by_key["add_pressure"].trigger()
        dialog = window.support_dialog
        dialog.whole.setChecked(True)
        _accept(dialog)
        assert _support(window).pressures[0].whole and window.command is None
        # RF-19: another pressure would overlap: refused, said and marked
        window.actions_by_key["add_pressure"].trigger()
        _accept(window.support_dialog)
        _click(window, *START)
        _click(window, *END)
        assert len(_support(window).pressures) == 1 and window.view.scene.marks
        window.view.grab()


def test_rf13_rf15_rf16_the_support_of_the_ends():
    with program() as app:
        window = _window(app)
        before = _fs(window)
        window.actions_by_key["add_end_bolt_pattern"].trigger()
        assert window.view_mode == "end"
        dialog = window.support_dialog
        dialog.length.set_internal(6.0)
        dialog.ends.setCurrentIndex(dialog.ends.findData("near"))
        _accept(dialog)
        _click(window, 400.0, 400.0)  # outside the section: not taken
        assert isinstance(window.command, PickPoint)
        _click(window, 270.0, 310.0)
        assert len(_support(window).end_patterns) == 1 and _fs(window)[9] > before[9]
        assert window.view.scene.points
        window.actions_by_key["add_end_spot_bolt"].trigger()
        _accept(window.support_dialog)
        _click(window, 271.0, 312.0)
        assert len(_support(window).end_spot_bolts) == 1
        window.actions_by_key["end_shotcrete_pressure"].trigger()
        dialog = window.support_dialog
        dialog.available.setCurrentRow(0)
        dialog.findChild(QPushButton, "add_layer").click()
        dialog.applied.setChecked(True)
        _accept(dialog)
        support = _support(window)
        assert support.end_shotcrete == ("shotcrete1",) and support.end_pressure.applied
        assert window.view.scene.legend and window.document.history.undo_name() == "End support"
        window.view.grab()


# ------------------------------------------------------------ T10: properties, editing, information (RF-25–RF-31)


def test_rf28_editing_and_deleting_by_clicking_in_the_designer():
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": list(START), "end": list(END)})
        window.recompute()
        window.actions_by_key["perimeter_designer"].trigger()
        head, end = window.view.scene.bolts[0][2:4]
        on_bolt = ((head[0] + end[0]) / 2.0, (head[1] + end[1]) / 2.0)
        window.actions_by_key["edit_support"].trigger()
        assert isinstance(window.command, PickItems)
        _click(window, *on_bolt)
        dialog = window.support_dialog
        assert dialog.in_plane.internal_value() == 1.5
        dialog.hide_others.setChecked(True)
        assert window.only_pattern == 0
        dialog.in_plane.set_internal(2.0)
        dialog.out_spacing.set_internal(2.0)
        _accept(dialog)
        assert window.only_pattern is None and window.document.history.undo_name() == "Edit bolt pattern"
        fs = _fs(window)
        for number, expected in SUPPORT_TUTORIAL["mechanical 2 x 2"].items():
            assert abs(fs[number] - expected) < 5e-4
        window.actions_by_key["delete_support"].trigger()
        head, end = window.view.scene.bolts[0][2:4]
        _click(window, (head[0] + end[0]) / 2.0, (head[1] + end[1]) / 2.0)
        assert window.view.scene.selected == {("patterns", 0)}
        QTest.keyClick(window.view, Qt.Key.Key_Return)
        assert _support(window).patterns == () and window.document.history.undo_name() == "Delete support"
        window.actions_by_key["undo"].trigger()
        assert len(_support(window).patterns) == 1


def test_decision43_the_bolt_editor_is_the_tunnel_one_without_a_method_b_and_says_its_methods_in_spanish():
    # R01-28, RF-6: the note «Pasivo (método B): …» stayed when only the choice was hidden, and «Cosine Tension/Shear»
    # was English in Spanish
    from ogr_coreblock.support.properties import EfficiencyMethod
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app)
        window.actions_by_key["bolt_properties"].trigger()
        dialog = window.bolt_dialog
        editor = dialog.editor
        assert not editor.application_shown()
        assert not editor.application.isVisibleTo(dialog) and not editor.passive_note.isVisibleTo(dialog)
        texts = [editor.efficiency.itemText(k) for k in range(editor.efficiency.count())]
        assert texts[:2] == ["Coseno (tracción/corte)", "Lineal (tracción/corte)"]
        assert editor.efficiency.itemData(0) == EfficiencyMethod.COSINE
        assert all("método B" not in label.text() for label in dialog.findChildren(QLabel) if label.isVisibleTo(dialog))
        assert all(not item.active for item in editor.values())  # the core's: passive (its RF-25)
        dialog.accept()


def test_rf31_the_bolt_and_shotcrete_properties():
    with program() as app:
        window = _window(app)
        window.actions_by_key["bolt_properties"].trigger()
        dialog = window.bolt_dialog
        # decision 17: the choice of active or passive of the common editor is hidden
        assert not dialog.editor.application.isVisibleTo(dialog)
        dialog.editor.kind_combo.setCurrentIndex(dialog.editor.kind_combo.findData(BoltType.SWELLEX))
        dialog.accept()
        assert _support(window).bolt_properties[0].kind == 6
        window.actions_by_key["shotcrete_properties"].trigger()
        dialog = window.shotcrete_dialog
        dialog.findChild(QPushButton, "add_shotcrete").click()
        dialog.editor.strength.set_internal(500.0)
        _accept(dialog)
        props = _support(window).shotcrete_properties
        assert len(props) == 2 and props[1].strength == 500.0


def test_rf25_rf26_bolt_information_and_the_factor_of_safety_without_support():
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": list(START), "end": list(END)})
        window.recompute()
        window.actions_by_key["bolt_info"].trigger()
        table = window.bolt_info_window.table
        data, _ = window.wedges_result()
        assert table.rowCount() == len(data["bolts"]) > 0 and table.columnCount() == 10
        app.set_bolt_fields(["wedge", "failure", "efficiency"])
        assert window.bolt_info_window.table.columnCount() == 3
        # B11: the panel says the factor of safety without support beside the one with it
        texts = [window.wedges_panel.row_text(i) for i in range(len(window.wedges_panel.numbers()))]
        assert any("without it" in t and "0.791" in t for t in texts)


def test_rf29_the_box_of_the_pressures_as_boundary_conditions_in_field_stress():
    with program() as app:
        window = _window(app)
        app.hide_field_stress_warning()
        window.actions_by_key["field_stress"].trigger()
        dialog = window.stress_dialog
        assert dialog.pressures.isChecked()
        dialog.pressures.setChecked(False)
        assert dialog.values()["pressures_as_boundary"] is False


def test_the_designers_read_in_spanish_and_paint_in_the_dark_theme():
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="pressures", item={"whole": True})
        window.recompute()
        app.change_language("es")
        app.change_theme("dark")
        qapp().processEvents()
        try:
            (window,) = app.windows()
            window.actions_by_key["perimeter_designer"].trigger()
            assert window.menus["support"].title() == "Sostenimiento"
            assert window.actions_by_key["perimeter_designer"].text() == "Diseñador de sostenimiento de perímetro"
            assert window.view.scene.pressures and "pasiva" in window.view.scene.pressures[0][2]
            window.view.grab()
        finally:
            app.change_theme("light")
