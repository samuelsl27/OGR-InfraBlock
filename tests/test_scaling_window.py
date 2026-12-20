# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010: the scaling and the filters in the window, off screen, on the quick-start tutorial.

T7: RF-1, RF-8, RF-14 — the page «Joint Structure», the fields «Scaling Parameter» and «Scaled By», «[8s]» and the
wedges a filter excludes in grey. T8: RF-3 to RF-5, RF-9 to RF-11 — «Scale Wedges» and the menu of a wedge. T9:
RF-12 to RF-14 — «Failure Mode Filter» and its mark on the status bar."""

from __future__ import annotations

from _gui import program, qapp
from _reference import QUICK_START_SECTION

from ogr_ui import themes

from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.gui.support_drawing import wedge_at
from ogr_infrablock.gui.wedge_fields import chosen, value_text


def _window(app):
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
    window.recompute()
    qapp().processEvents()
    return window


def _wedges(window) -> dict:
    data, _ = window.wedges_result()
    return {w["number"]: w for w in data["wedges"]}


def _panel_texts(window) -> list[str]:
    # spec 005, decision 18: each wedge, its cells and the line under them
    return [window.wedges_panel.row_text(i) for i in range(len(window.wedges_panel.numbers()))]


# ------------------------------------------------------------ T7 (RF-1, RF-8, RF-14)


def test_rf1_the_page_joint_structure_puts_the_continuity_in_the_step_of_input_data():
    with program() as app:
        window = _window(app)
        window.actions_by_key["joint_properties"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        page = dialog.continuity_page
        dialog.properties_editor.tabs.setCurrentWidget(page)
        assert dialog.properties_editor.tabs.tabText(dialog.properties_editor.tabs.indexOf(page)) == "Joint Structure"
        assert page.kind.currentData() == "infinite" and not page.value.isVisibleTo(page)
        page.kind.setCurrentIndex(page.kind.findData("trace_length"))
        assert page.value.isVisibleTo(page) and page.value.internal_value() == 5.0
        page.value.set_internal(6.0)
        steps = len(window.document.history.steps())
        dialog.accept()
        qapp().processEvents()
        prop = window.document.project.section("joints").properties[0]
        assert prop.continuity == Continuity("trace_length", 6.0)
        assert window.document.history.steps()[steps:] == ["Input data"]
        # the wedges of J1 are scaled to it, and opened again the page shows it
        wedges = _wedges(window)
        assert wedges[1]["scaled_by"] == {"parameter": "trace_length", "joint": 1}, wedges[1]["scaled_by"]
        assert abs(wedges[1]["joints"][0]["trace"] - 6.0) < 1e-8
        window.actions_by_key["joint_properties"].trigger()
        qapp().processEvents()
        assert window.input_dialog.continuity_page.kind.currentData() == "trace_length"
        assert window.input_dialog.continuity_page.value.internal_value() == 6.0
        window.input_dialog.reject()


def test_rf8_a_scaled_wedge_is_marked_s_with_its_parameter_and_what_scaled_it():
    with program() as app:
        window = _window(app)
        window.run("scaling_set", target=8, limits={"volume": {"on": True, "value": 10.0}})
        window.changed()
        qapp().processEvents()
        roof = _wedges(window)[8]
        assert any(text.startswith("Roof [8s]") for text in _panel_texts(window))
        assert any(text.startswith("Floor [1]") for text in _panel_texts(window))
        fields = chosen(["scale_factor", "scaled_by"])
        assert value_text(roof, fields[1], "metric_kpa") == "Volume"
        assert value_text(_wedges(window)[1], fields[1], "metric_kpa") == "Not scaled"
        assert value_text(roof, fields[0], "metric_kpa") == f"{roof['scale_factor']:.4f}"
        # «Wedge Information» shows them too
        app.set_wedge_fields(["fs", "scale_factor", "scaled_by"])
        window.actions_by_key["wedge_info"].trigger()
        qapp().processEvents()
        assert "Roof [8s]" in window.wedge_info_window.text()
        assert "Scaled By" in window.wedge_info_window.text()
        # the designer writes 8s by the scaled wedge
        window.actions_by_key["perimeter_designer"].trigger()
        qapp().processEvents()
        assert window.view.scene.numbers[8] == "8s" and window.view.scene.numbers[1] == "1"
        window.view.grab()


def test_rf8_trace_of_a_joint_says_which_joint_and_its_orientation():
    with program() as app:
        window = _window(app)
        window.run("scaling_set", target="all", limits={"trace": [None, None, {"on": True, "value": 5.0}]})
        window.changed()
        field = chosen(["scaled_by"])[0]
        assert value_text(_wedges(window)[8], field, "metric_kpa") == "Trace length of J3 60/270"


def test_rf14_a_wedge_a_filter_excludes_is_grey_with_its_reason_and_dashed_in_the_designer():
    with program() as app:
        window = _window(app)
        window.run("filter_set", modes_on=True, modes={"falling": False})
        window.changed()
        qapp().processEvents()
        roof = next(t for t in _panel_texts(window) if t.startswith("Roof"))
        assert "Excluded by the failure mode filter: falling" in roof
        window.actions_by_key["perimeter_designer"].trigger()
        qapp().processEvents()
        assert [n for n, _, _ in window.view.scene.filtered] == [8]
        assert 8 not in [n for n, _, _, _ in window.view.scene.wedges]
        window.view.grab()


# ------------------------------------------------------------ T8 (RF-3 to RF-5, RF-9 to RF-11)


def test_rf3_scale_wedges_is_in_the_menu_analysis_and_needs_a_section():
    with program() as app:
        window = app.new_project()
        assert window.actions_by_key["scale_wedges"] in window.menus["analysis"].actions()
        assert window.actions_by_key["failure_mode_filter"] in window.menus["analysis"].actions()
        window.run("section_delete")
        window.refresh()
        action = window.actions_by_key["scale_wedges"]
        assert not action.isEnabled() and "no section" in action.statusTip()


def test_rf4_rf5_rf11_the_dialog_shows_the_current_values_and_applies_without_closing():
    with program() as app:
        window = _window(app)
        window.actions_by_key["scale_wedges"].trigger()
        qapp().processEvents()
        dialog = window.scale_dialog
        assert not dialog.isModal() and dialog.isVisible()
        # «All Wedges»: the largest and which wedge has it (RF-5)
        assert dialog.rows[("trace", 0)].current.text().endswith("[1]")
        assert dialog.rows["exposed_area"].current.text().startswith("70.39") and \
            dialog.rows["exposed_area"].current.text().endswith("[6]")
        # ticking a box with no value takes the current value; the value box follows the box
        volume = dialog.rows["volume"]
        assert not volume.value.isEnabled()
        volume.box.setChecked(True)
        assert volume.value.isEnabled() and abs(volume.value.internal_value() - 89.0237352) < 1e-4
        volume.value.set_internal(30.0)
        dialog.apply()
        qapp().processEvents()
        assert dialog.isVisible()  # RF-11
        assert window.document.history.steps()[-1] == "Scale wedges"
        assert abs(_wedges(window)[1]["volume"] - 30.0) < 1e-8
        # one wedge: its own values, its own limits, kept apart (RF-4)
        dialog.choose(8)
        assert dialog.rows["volume"].current.text().startswith("30.00 m")  # the roof, now scaled to 30 m³
        assert not dialog.rows["volume"].box.isChecked()
        dialog.rows["apex_height"].box.setChecked(True)
        dialog.rows["apex_height"].value.set_internal(1.5)
        dialog.choose("all")
        assert dialog.rows["volume"].box.isChecked() and not dialog.rows["apex_height"].box.isChecked()
        dialog.choose(8)
        assert dialog.rows["apex_height"].box.isChecked()  # what was edited, kept while the dialog is open
        dialog.ok_button.click()
        qapp().processEvents()
        assert window.scale_dialog is None  # closed (and deleted)
        assert _wedges(window)[8]["scaled_by"]["parameter"] in ("apex_height", "volume")
        scaling = window.document.project.section("scaling")
        assert scaling.all.volume.on and scaling.limits_of(8).apex_height.on


def test_rf3_a_bad_value_is_said_in_line_and_apply_waits():
    with program() as app:
        window = _window(app)
        window.actions_by_key["scale_wedges"].trigger()
        qapp().processEvents()
        dialog = window.scale_dialog
        row = dialog.rows[("persistence", 1)]
        row.box.setChecked(True)
        row.value.set_internal(0.0)
        dialog.gate()
        assert not dialog.apply_button.isEnabled() and dialog.reason.text()
        row.value.set_internal(4.0)
        dialog.gate()
        assert dialog.apply_button.isEnabled()
        dialog.reject()


def test_rf3_the_out_of_plane_length_of_an_end_wedge_is_grey_with_its_reason():
    with program() as app:
        window = _window(app)
        window.do_scale_wedges(9)
        qapp().processEvents()
        dialog = window.scale_dialog
        assert dialog.target.currentData() == 9
        z = dialog.rows["z_length"]
        assert not z.box.isEnabled() and "end wedge" in z.box.toolTip() and z.current.text() == "—"
        dialog.choose(8)
        assert dialog.rows["z_length"].box.isEnabled()
        dialog.reject()


def test_rf9_maximize_unticks_every_limit_in_one_step_that_undoes():
    with program() as app:
        window = _window(app)
        window.run("scaling_set", targets={"all": {"volume": {"on": True, "value": 20.0}},
                                           "8": {"weight": {"on": True, "value": 100.0}}})
        window.changed()
        window.actions_by_key["scale_wedges"].trigger()
        qapp().processEvents()
        dialog = window.scale_dialog
        assert dialog.rows["volume"].box.isChecked()
        dialog.maximize_button.click()
        qapp().processEvents()
        assert window.document.history.steps()[-1] == "Maximize wedges"
        assert not window.document.project.section("scaling").any_on()
        assert all(w["scale_factor"] == 1.0 for w in _wedges(window).values())
        assert not dialog.rows["volume"].box.isChecked()  # the dialog follows
        window.actions_by_key["undo"].trigger()
        qapp().processEvents()
        assert window.document.project.section("scaling").any_on()
        dialog.reject()


def test_rf10_the_menu_of_a_wedge_in_the_panel_and_in_the_designer_opens_the_dialog_on_it():
    with program() as app:
        window = _window(app)
        menu = window.wedge_menu(8, "Roof [8]")
        action = menu.actions()[0]
        assert action.text() == "Scale Wedge Roof [8]..."
        action.trigger()
        qapp().processEvents()
        assert window.scale_dialog.target.currentData() == 8
        window.scale_dialog.reject()
        qapp().processEvents()
        # in the designer, the wedge under the point
        window.actions_by_key["perimeter_designer"].trigger()
        qapp().processEvents()
        roof = _wedges(window)[8]
        apex = roof["apex"]
        inside = (apex[0], apex[1] - 0.5)
        assert wedge_at(window.view.scene, *inside) == 8
        assert wedge_at(window.view.scene, 10000.0, 10000.0) is None


# ------------------------------------------------------------ T9 (RF-12 to RF-14)


def test_rf12_rf13_the_filter_dialog_puts_the_filters_and_the_status_bar_says_how_many_it_excludes():
    with program() as app:
        window = _window(app)
        window.actions_by_key["failure_mode_filter"].trigger()
        qapp().processEvents()
        dialog = window.filter_dialog_window
        assert dialog.isModal() and not dialog.modes_group.isChecked() and not dialog.codes_group.isChecked()
        assert dialog.modes["sliding_12"].text() == "Allow: Sliding on joints 1 and 2"
        assert dialog.codes[7].text() == "Allow joint code 111 (wedge 8)"
        dialog.modes_group.setChecked(True)
        dialog.modes["falling"].setChecked(False)
        dialog.codes_group.setChecked(True)
        dialog.codes[5].setChecked(False)  # 101: the lower left wedge [6]
        dialog.accept()
        qapp().processEvents()
        assert window.document.history.steps()[-1] == "Failure mode filter"
        wedges = _wedges(window)
        assert not wedges[8]["valid"] and not wedges[6]["valid"] and wedges[1]["valid"]
        label = window.status_slot("filter")
        assert label.isVisibleTo(window) and label.text() == "Filter: 2 of 6 wedges excluded"
        assert "Roof [8]" in label.toolTip()
        # the critical wedge leaves them out
        data, _ = window.wedges_result()
        assert data["critical"]["min_fs"] not in (6, 8)
        # not applied, nothing is said
        window.run("filter_set", modes_on=False, codes_on=False)
        window.changed()
        assert not label.isVisibleTo(window)


def test_in_spanish_and_in_the_dark_theme_the_dialogs_read_in_spanish():
    from ogr_ui.i18n import set_language

    with program() as app:
        app.qapp.setStyleSheet("")
        themes.apply_theme(app.qapp, "dark")
        set_language("es")
        window = _window(app)
        window.run("scaling_set", target=8, limits={"volume": {"on": True, "value": 10.0}})
        window.changed()
        window.actions_by_key["scale_wedges"].trigger()
        qapp().processEvents()
        dialog = window.scale_dialog
        assert dialog.windowTitle() == "Escalar cuñas"
        assert dialog.maximize_button.text() == "Maximizar" and dialog.apply_button.text() == "Aplicar"
        assert dialog.target.itemText(0) == "Todas las cuñas"
        dialog.grab()
        dialog.reject()
        window.actions_by_key["failure_mode_filter"].trigger()
        qapp().processEvents()
        filter_dialog = window.filter_dialog_window
        assert filter_dialog.windowTitle() == "Filtro de modos de rotura"
        assert filter_dialog.modes["falling"].text() == "Permitir: Cae"
        filter_dialog.grab()
        filter_dialog.reject()
        assert any(t.startswith("Techo [8s]") for t in _panel_texts(window)), _panel_texts(window)
        window.run("filter_set", modes_on=True, modes={"falling": False})
        window.changed()
        roof = next(t for t in _panel_texts(window) if t.startswith("Techo"))
        assert "Excluida por el filtro de modos: cae" in roof
