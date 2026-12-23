# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008: the field stress in the window, off screen.

T7: RF-1, RF-3 to RF-6, RF-9, RF-16, RF-22 — the warning and the dialog «Field Stress». T8: RF-17, RF-18 — the marks
of the panel, of «Wedge Information» and of the status bar."""

from __future__ import annotations

from dataclasses import replace

from _gui import program, qapp
from _reference import STRESS_TUTORIAL_JOINTS, STRESS_TUTORIAL_SECTION
from PySide6.QtWidgets import QDialogButtonBox

from ogr_ui import themes

from ogr_infrablock.core.section.boundaries import Surface
from ogr_infrablock.core.section.model import section_of


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _open(window):
    """The action: the warning when it is shown, OK, and the dialog."""

    window.actions_by_key["field_stress"].trigger()
    qapp().processEvents()
    if not window.app.field_stress_warning_hidden():
        window.stress_warning.accept()
        qapp().processEvents()
    return window.stress_dialog


def _ok(dialog):
    return dialog.buttons.button(QDialogButtonBox.StandardButton.Ok)


def _tutorial(window):
    """The tutorial of field stress in the window's project, its field not yet used."""

    from ogr_infrablock.core.joints.model import Joint

    project = window.document.project
    joints = project.section("joints")
    prop = replace(joints.properties[0], parameters={**joints.properties[0].parameters,
                                                     "mohr_coulomb": (0.0, 30.0, 0.0)})
    joints = replace(joints, joints=tuple(Joint(dip, direction, prop.key) for dip, direction in STRESS_TUTORIAL_JOINTS),
                     properties=(prop,))
    project = (project.with_section("section", section_of(STRESS_TUTORIAL_SECTION)).with_section("joints", joints)
               .with_section("excavation", replace(project.section("excavation"), trend=120.0)))
    window.document.edit("Input data", project)
    window.changed()


def _shaft(window):
    project = window.document.project
    window.document.edit("Project settings", project.with_section("analysis", replace(project.section("analysis"),
                                                                                     mode="shaft")))
    window.changed()


# ------------------------------------------------------------ T7: the action and the warning (RF-1)


def test_rf1_the_action_is_in_the_analysis_menu_and_the_warning_comes_first_until_it_is_hidden():
    with program() as app:
        window = _window(app)
        action = window.actions_by_key["field_stress"]
        assert window.menus["analysis"].actions().count(action) == 1 and action.isEnabled()
        assert action.text() == "Field Stress..."
        action.trigger()
        qapp().processEvents()
        warning = window.stress_warning
        assert warning.isVisible() and getattr(window, "stress_dialog", None) is None
        warning.again.setChecked(True)
        warning.accept()
        qapp().processEvents()
        assert window.stress_dialog.isVisible() and app.field_stress_warning_hidden()
        window.stress_dialog.reject()
        # hidden: the dialog at once
        window.stress_warning = None
        action.trigger()
        qapp().processEvents()
        assert window.stress_warning is None and window.stress_dialog.isVisible()
        window.stress_dialog.reject()


def test_rf1_the_warning_says_what_the_stresses_do_and_stays_until_it_is_hidden():
    from PySide6.QtWidgets import QLabel

    with program() as app:
        window = _window(app)
        window.actions_by_key["field_stress"].trigger()
        qapp().processEvents()
        text = window.stress_warning.findChild(QLabel, "stress_warning_text").text()
        assert "can only raise its factor of safety" in text and "long-term" in text
        window.stress_warning.accept()  # without ticking it
        qapp().processEvents()
        window.stress_dialog.reject()
        assert not app.field_stress_warning_hidden()
        window.actions_by_key["field_stress"].trigger()
        qapp().processEvents()
        assert window.stress_warning.isVisible()
        window.stress_warning.reject()


# ------------------------------------------------------------ T7: the dialog (RF-3 to RF-6, RF-9, RF-16)
# (``setValue`` is an edit of the user, in the units of the project; ``set_internal`` a load, which does not gate)


def test_rf4_the_dialog_puts_the_field_in_the_project_in_one_step_and_the_wedges_take_it():
    with program() as app:
        window = _window(app)
        _tutorial(window)
        dialog = _open(window)
        assert not dialog.use.isChecked() and dialog.type.currentData() == "constant"
        assert dialog.boxes["sigma1"].internal_value() == 1000.0
        dialog.use.setChecked(True)
        dialog.boxes["sigma2"].set_internal(850.0)
        dialog.boxes["sigma3"].set_internal(750.0)
        dialog.elements.setValue(100)
        dialog.points.setValue(100)
        assert _ok(dialog).isEnabled()
        dialog.accept()
        qapp().processEvents()
        value = window.document.project.section("stress")
        assert value.use and value.constant.sigma2 == 850.0 and (value.elements, value.sample_points) == (100, 100)
        assert window.document.history.steps()[-1] == "Field stress"
        data, current = window.wedges_result()
        roof = next(w for w in data["wedges"] if w["number"] == 8)
        assert current and abs(roof["fs"] - 1.165) < 0.005 and roof["stress_governs"]
        # opened again it shows what the project has; Undo takes it back
        dialog = _open(window)
        assert dialog.use.isChecked() and dialog.boxes["sigma3"].internal_value() == 750.0
        dialog.reject()
        window.actions_by_key["undo"].trigger()
        assert not window.document.project.section("stress").use


def test_rf5_a_field_that_is_not_one_leaves_ok_grey_saying_why():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        dialog.boxes["sigma2"].setValue(2000.0)
        qapp().processEvents()
        assert not _ok(dialog).isEnabled() and _ok(dialog).toolTip() == "σ2 cannot be greater than σ1"
        dialog.boxes["sigma1"].setValue(3000.0)
        dialog.boxes["sigma3_plunge"].setValue(10.0)
        qapp().processEvents()
        assert not _ok(dialog).isEnabled()
        assert _ok(dialog).toolTip() == "the lines of σ1 and σ3 must be perpendicular: they make 80.0°"
        dialog.boxes["sigma3_plunge"].setValue(0.0)
        dialog.boxes["minor_ratio"].setValue(2.0)
        qapp().processEvents()
        assert _ok(dialog).toolTip() == "the minor horizontal stress ratio cannot be greater than the major one"
        dialog.boxes["minor_ratio"].setValue(1.0)
        qapp().processEvents()
        assert _ok(dialog).isEnabled()
        dialog.reject()


def test_rf6_the_group_of_the_type_not_chosen_is_grey_with_its_reason():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert dialog.constant_group.isEnabled() and not dialog.gravity_group.isEnabled()
        assert dialog.gravity_group.toolTip() == "Used only with the gravitational field"
        dialog.type.setCurrentIndex(dialog.type.findData("gravitational"))
        assert dialog.gravity_group.isEnabled() and not dialog.constant_group.isEnabled()
        assert dialog.constant_group.toolTip() == "Used only with the constant field"
        dialog.boxes["ground_elevation"].set_internal(250.0)
        dialog.boxes["major_ratio"].set_internal(1.5)
        dialog.only.setChecked(True)
        dialog.boxes["poisson"].set_internal(0.3)
        dialog.accept()
        value = window.document.project.section("stress")
        assert value.type == "gravitational" and value.gravitational.ground_elevation == 250.0
        assert value.gravitational.major_ratio == 1.5 and value.stressed_only and value.poisson == 0.3


def test_rf6_with_a_ground_surface_the_elevation_is_grey_with_its_reason():
    with program() as app:
        window = _window(app)
        project = window.document.project
        boundaries = replace(project.section("boundaries"), ground=Surface(((-20.0, 30.0), (20.0, 30.0))))
        window.document.edit("Ground surface", project.with_section("boundaries", boundaries))
        dialog = _open(window)
        box = dialog.boxes["ground_elevation"]
        assert not box.isEnabled() and box.toolTip() == "The ground surface is the ground: its height at each X is taken"
        dialog.reject()


def test_rf22_in_a_vertical_shaft_the_gravitational_field_is_grey_with_its_reason():
    with program() as app:
        window = _window(app)
        _shaft(window)
        dialog = _open(window)
        item = dialog.type.model().item(dialog.type.findData("gravitational"))
        assert not item.isEnabled()
        assert item.toolTip() == "Not in a vertical shaft: its section is horizontal and gives no depth"
        dialog.reject()


def test_rf9_poissons_ratio_and_the_counts_are_bounded_in_the_dialog():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert (dialog.elements.minimum(), dialog.elements.maximum()) == (20, 1000)
        assert (dialog.points.minimum(), dialog.points.maximum()) == (10, 5000)
        dialog.boxes["poisson"].setValue(0.5)
        qapp().processEvents()
        assert not _ok(dialog).isEnabled()
        dialog.reject()


def test_the_warning_and_the_dialog_in_spanish_and_dark_in_kn_and_mpa():
    from PySide6.QtWidgets import QLabel

    from ogr_ui.i18n import set_language

    with program() as app:
        app.qapp.setStyleSheet("")
        themes.apply_theme(app.qapp, "dark")
        set_language("es")
        window = _window(app)
        project = window.document.project
        window.document.edit("Project settings", project.with_units("metric_mpa"))
        window.actions_by_key["field_stress"].trigger()
        qapp().processEvents()
        assert window.stress_warning.windowTitle() == "Tensiones in situ"
        assert window.stress_warning.again.text() == "No volver a mostrar este aviso"
        assert "solo pueden aumentar" in window.stress_warning.findChild(QLabel, "stress_warning_text").text()
        window.stress_warning.accept()
        qapp().processEvents()
        dialog = window.stress_dialog
        assert dialog.use.text() == "Usar tensiones en el análisis"
        assert dialog.constant_group.title() == "Campo constante (compresión +)"
        # 1000 kPa are 1 MPa in the box
        assert dialog.boxes["sigma1"].text() == "1 MPa"
        dialog.reject()


# ------------------------------------------------------------ T8: the marks (RF-17, RF-18)


def _stressed(window):
    _tutorial(window)
    window.run("stress_set", use=True, constant={"sigma1": 1000.0, "sigma2": 850.0, "sigma3": 750.0}, elements=100,
               sample_points=100)
    window.changed()


def test_rf18_the_panel_says_the_factors_of_safety_with_and_without_the_field_stress():
    with program() as app:
        window = _window(app)
        _stressed(window)
        texts = {n: window.wedges_panel.row_text(i) for i, n in enumerate(window.wedges_panel.numbers())}
        assert "Field stress: FS 1.166 with it, 0.000 without it" in texts[8]
        assert "Field stress: FS 0.744 with it, 0.964 without it" in texts[5]
        # RF-17: the end wedges have none, and say so
        assert "No field stress: end wedge" in texts[9]
        notes = window.wedges_panel.notes.text()
        assert "The field stress does not act on the end wedges" in notes
        assert "The required support pressure is computed without the field stress" in notes
        # whatever the fields chosen (B11)
        app.set_wedge_fields(["volume"])
        texts = {n: window.wedges_panel.row_text(i) for i, n in enumerate(window.wedges_panel.numbers())}
        assert "Field stress: FS 1.166" in texts[8]


def test_rf18_the_status_bar_says_while_the_factors_of_safety_include_the_field_stress():
    with program() as app:
        window = _window(app)
        _tutorial(window)
        label = window.status_slot("stress")
        assert not label.isVisible() and label.text() == ""
        _stressed(window)
        window.show()
        qapp().processEvents()
        assert label.isVisible() and label.text() == "FS with field stress"
        assert "not for the long term" in label.toolTip()
        window.run("stress_set", use=False)
        window.changed()
        assert label.text() == "" and not label.isVisible()


def test_rf18_wedge_information_has_a_row_of_the_field_stress():
    with program() as app:
        window = _window(app)
        _tutorial(window)
        window.actions_by_key["wedge_info"].trigger()
        info = window.wedge_info_window
        table = info.table
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        assert "Field Stress" not in labels
        _stressed(window)
        info.refresh()
        # after the fields, and before the area of the joints that opens (decision 31)
        last = table.rowCount() - 2
        assert [table.verticalHeaderItem(r).text() for r in (last, last + 1)] == ["Field Stress", "Open Joint Area"]
        columns = {table.horizontalHeaderItem(c).text(): c for c in range(table.columnCount())}
        roof = next(c for title, c in columns.items() if title.endswith("[8]"))
        near = next(c for title, c in columns.items() if title.endswith("[9]"))
        assert table.item(last, roof).text() == "FS 1.166 with it, 0.000 without it"
        assert table.item(last, near).text() == "Not applied: end wedge"
        assert table.item(last + 1, roof).text() == "0 %" and table.item(last + 1, near).text() == "—"
        # the factor of safety given is the one with stresses
        window.app.set_wedge_fields(["fs"])
        info.refresh()
        assert table.item(0, roof).text() == "1.166"


def test_the_marks_in_spanish():
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app)
        _stressed(window)
        window.show()
        qapp().processEvents()
        texts = {n: window.wedges_panel.row_text(i) for i, n in enumerate(window.wedges_panel.numbers())}
        assert "Tensiones in situ: FS 1.166 con ellas, 0.000 sin ellas" in texts[8]
        assert "Sin tensiones in situ: cuña de frente" in texts[9]
        assert window.status_slot("stress").text() == "FS con tensiones in situ"
