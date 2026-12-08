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
