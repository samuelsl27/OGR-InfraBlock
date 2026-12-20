# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, change of 2026-12-19 (decision 50; OGR-CoreBlock v0.1.18, spec 016, RF-37): a number written out of the
range of its box stays written, with its reason, and the box gives it back. The editor of the joint properties keeps
in the property shown what its fields show while they are edited, the pages of this program included («Water
Pressure» and «Joint Structure»): a number out of range must not be kept there, or choosing another property (whose
boxes are valid) would leave OK enabled and send it unseen. The property keeps its last valid number."""

from __future__ import annotations

from _gui import program, qapp

from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.core.water.model import WaterPressure


def _type(box, text: str) -> None:
    """Write ``text`` in a number box as the user does: select all and type."""

    box.lineEdit().selectAll()
    box.lineEdit().insert(text)
    qapp().processEvents()


def test_decision50_a_number_out_of_range_in_a_page_of_a_property_is_not_kept_when_another_is_chosen():
    with program() as app:
        window = app.new_project()
        qapp().processEvents()
        window.actions_by_key["joint_properties"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        editor = dialog.properties_editor
        editor.add()
        editor.list.setCurrentRow(0)
        qapp().processEvents()
        water, continuity = dialog.water_page, dialog.continuity_page
        water.type_combo.setCurrentIndex(water.type_combo.findData("constant"))
        water.pressure.set_internal(30.0)
        continuity.kind.setCurrentIndex(continuity.kind.findData("trace_length"))
        continuity.value.set_internal(6.0)
        qapp().processEvents()
        _type(water.pressure, "-5")
        _type(continuity.value, "-2")
        # written and kept in the box, with its reason (OGR-CoreBlock v0.1.18)
        assert water.pressure.internal_value() == -5.0 and water.pressure.invalid_reason()
        assert continuity.value.internal_value() == -2.0 and continuity.value.invalid_reason()
        assert editor.invalid_reason()
        # another property: its boxes are valid, and the first keeps its last valid numbers
        editor.list.setCurrentRow(1)
        qapp().processEvents()
        assert editor.invalid_reason() == ""
        first = editor.items()[0].extra
        assert first["water"]["pressure"] == 30.0 and first["continuity"]["value"] == 6.0, first
        dialog.accept()
        qapp().processEvents()
        prop = window.document.project.section("joints").properties[0]
        assert prop.water == WaterPressure("constant", 30.0) and prop.continuity == Continuity("trace_length", 6.0)
