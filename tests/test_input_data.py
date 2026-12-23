# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-12, RF-17–RF-20, RF-25: «Analysis → Input Data...», off screen.

Ctrl+D opens it; accepting puts everything changed in the project in one step «Input data»; each
group ticked enables its fields; the direction of the seismic force shows its own; OK is grey with the
reason while a value is bad; the units are those of the project; in a shaft the plunge is grey."""

from __future__ import annotations

from _gui import program, qapp


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _open(window):
    window.actions_by_key["input_data"].trigger()
    qapp().processEvents()
    return window.input_dialog


def test_ctrl_d_opens_it_in_the_analysis_menu_and_accepting_is_one_step():
    with program() as app:
        window = _window(app)
        action = window.actions_by_key["input_data"]
        assert action.shortcut().toString() == "Ctrl+D" and window.menus["analysis"].actions().count(action) == 1
        dialog = _open(window)
        assert dialog.tabs.tabText(0) == "General"
        assert not dialog.length.isEnabled() and not dialog.seismic_coefficient.isEnabled()
        dialog.trend.set_internal(30.0)
        dialog.length_group.setChecked(True)
        dialog.length.set_internal(30.0)
        dialog.rock.set_internal(26.0)
        dialog.seismic_group.setChecked(True)
        dialog.direction.setCurrentIndex(dialog.direction.findData("north_east_down"))
        dialog.ned[2].set_internal(0.15)
        dialog.size_group.setChecked(True)
        dialog.size_weight.set_internal(2.0)
        dialog.size_angle.set_internal(5.0)
        dialog.accept()
        excavation = window.document.project.section("excavation")
        assert excavation.trend == 30.0 and excavation.length_on and excavation.length == 30.0
        assert excavation.rock_unit_weight == 26.0 and excavation.water_unit_weight == 9.81
        assert excavation.seismic.on and excavation.seismic.direction == "north_east_down"
        assert excavation.seismic.north_east_down == (0.0, 0.0, 0.15)
        assert excavation.minimum_size.on and excavation.minimum_size.weight == 2.0
        assert excavation.minimum_size.apex_angle == 5.0
        assert window.document.history.steps() == ["Input data"]


def test_each_direction_of_the_seismic_force_shows_its_own_fields():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        dialog.seismic_group.setChecked(True)
        shown = {}
        for key in ("sliding", "local", "north_east_down", "trend_plunge"):
            dialog.direction.setCurrentIndex(dialog.direction.findData(key))
            shown[key] = (dialog.seismic_coefficient.isVisibleTo(dialog), dialog.local[0].isVisibleTo(dialog),
                          dialog.ned[0].isVisibleTo(dialog), dialog.seismic_trend.isVisibleTo(dialog))
        assert shown == {"sliding": (True, False, False, False), "local": (False, True, False, False),
                         "north_east_down": (False, False, True, False),
                         "trend_plunge": (True, False, False, True)}
        assert [dialog.direction.itemText(i) for i in range(4)] == \
            ["Sliding direction", "Local X, Y, Z", "North, East, Down", "Trend and plunge"]
        dialog.reject()


def test_a_bad_value_greys_ok_with_its_reason_and_nothing_changes():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        dialog.show()
        dialog.rock.lineEdit().setText("0")
        assert not dialog.ok_button().isEnabled() and dialog.reason_label.text() == "Must be greater than 0 kN/m³"
        dialog.accept()
        assert dialog.isVisible() and window.document.history.steps() == []
        dialog.rock.lineEdit().setText("25")
        assert dialog.ok_button().isEnabled()
        dialog.reject()


def test_the_units_are_those_of_the_project_and_in_a_shaft_the_plunge_is_grey():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf", "mode": "shaft"})
        dialog = _open(window)
        assert dialog.length.suffix() == " ft" and dialog.rock.suffix() == " lbs/ft³"
        assert not dialog.plunge.isEnabled() and dialog.plunge.internal_value() == 90.0
        assert dialog.shaft_note.text() == "Vertical shaft: the plunge is 90°; the trend orients the Y axis of the section"
        dialog.trend.set_internal(15.0)
        dialog.accept()
        assert window.document.project.section("excavation").plunge == 0.0
        assert window.document.project.section("excavation").trend == 15.0


def test_decision20_the_volume_of_a_negligible_wedge_always_acts_in_its_unit_and_in_spanish():
    # R01-04: its own group, enabled with the minimum size unticked; in the unit of the system; one step
    from ogr_infrablock.i18n import words

    with program() as app:
        window = _window(app)
        dialog = _open(window)
        box = dialog.negligible_volume
        assert not dialog.size_group.isChecked() and box.isEnabled() and box.internal_value() == 1e-4
        assert box.suffix() == " m³" and box.parent().title() == "Negligible Wedges"
        assert box.toolTip().startswith("A wedge of less volume is not valid, ticked or not the minimum wedge size")
        box.lineEdit().setText("-1")
        assert not dialog.ok_button().isEnabled() and dialog.reason_label.text()
        box.set_internal(2e-6)
        dialog.accept()
        assert window.document.project.section("excavation").negligible_volume == 2e-6
        assert window.document.history.steps() == ["Input data"]
        window.apply_settings({"units": "imperial_tons"})
        dialog = _open(window)
        assert dialog.negligible_volume.suffix() == " ft³"
        assert abs(dialog.negligible_volume.internal_value() - 2e-6) < 1e-15
        dialog.reject()
    es = words("es")
    assert es("Negligible Wedges") == "Cuñas despreciables" and es("Smaller than") == "Menores que"


def test_decision24_the_data_tips_of_general_stay_while_a_value_is_typed():
    """R01-23: the box wrote an empty reason over them with the first key."""

    with program() as app:
        dialog = _open(_window(app))
        dialog.size_group.setChecked(True)
        for box, said in ((dialog.design_fs, "The factor of safety the required support pressure is computed for"),
                          (dialog.size_angle, "A wedge with a smaller «Apex Angle» is not valid"),
                          (dialog.negligible_volume, "A wedge of less volume is not valid")):
            for value in ("2", "3"):
                box.lineEdit().setText(value)
                assert box.toolTip().startswith(said), box.toolTip()
            box.set_internal(0.5)
            assert box.toolTip().startswith(said)
            box.lineEdit().setText("-1")  # its reason first
            assert box.invalid_reason() and box.toolTip().startswith(box.invalid_reason() + "\n\n" + said)
            box.lineEdit().setText("1")
            assert not box.invalid_reason() and box.toolTip().startswith(said)
        dialog.reject()


# ------------------------------------------------------------ spec 004, T9: the tabs of the joints (RF-7, RF-8, RF-33)


def test_the_tabs_of_the_joints_follow_general_and_accepting_everything_is_one_step():
    from ogr_coreblock.ui.editors import JointRow

    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert [dialog.tabs.tabText(i) for i in range(3)] == ["General", "Joint Orientations", "Joint Properties"]
        dialog.trend.set_internal(30.0)
        editor, tab = dialog.properties_editor, dialog.joints_tab
        new = editor.add()
        editor.name.setText("Smooth")
        rows = list(tab.rows()) + [JointRow(60.0, 10.0, new.key)]
        tab.table.set_rows(rows)
        tab.set_combination((4, 1, 2))
        assert dialog.ok_button().isEnabled(), dialog.reason_label.text()
        dialog.accept()
        project = window.document.project
        joints = project.section("joints")
        assert project.section("excavation").trend == 30.0
        assert joints.count == 4 and joints.combination == (4, 1, 2)
        assert [p.name for p in joints.properties] == ["Joint Property 1", "Smooth"]
        assert joints.property_of(joints.joint(4)).name == "Smooth"
        assert window.document.history.steps() == ["Input data"]


def test_a_property_the_joints_use_cannot_be_deleted_and_says_why():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        editor = dialog.properties_editor
        delete = editor.actions()["delete"]
        assert not delete.isEnabled() and delete.statusTip() == "A joint property is always needed"
        new = editor.add()
        editor.list.setCurrentRow(0)
        assert not delete.isEnabled() and delete.statusTip() == "Joints use this property: give them another one first"
        tab = dialog.joints_tab
        tab.table.view.selectAll()
        tab.table.assign_property(new.key)
        editor.list.setCurrentRow(0)
        assert delete.isEnabled()
        dialog.reject()


def test_ok_is_grey_with_the_reason_while_the_joints_are_not_valid():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        dialog.show()
        tab = dialog.joints_tab
        tab.table.view.selectRow(0)
        tab.table.delete_rows()
        assert not dialog.ok_button().isEnabled()
        assert dialog.reason_label.text() == "At least three joints are needed: there are 2"
        tab.table.add_row()
        assert dialog.ok_button().isEnabled()
        dialog.properties_editor.name.setText("")
        assert not dialog.ok_button().isEnabled() and dialog.reason_label.text() == "Give the property a name"
        dialog.reject()
        assert window.document.history.steps() == []


def test_the_stereonet_of_the_dialog_draws_the_axis_as_it_is_typed():
    with program() as app:
        window = _window(app)
        window.apply_axis(trend=20.0, plunge=10.0)
        dialog = _open(window)
        (axis,) = dialog.joints_tab.stereonet.data().lines
        assert (axis.trend, axis.plunge) == (20.0, 10.0)
        dialog.trend.set_internal(370.0)
        dialog.trend.valueChanged.emit(dialog.trend.value())
        assert dialog.joints_tab.stereonet.data().lines[0].trend == 10.0
        dialog.reject()
