# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-27: «Joints → Import Joints...», off screen, with synthetic files.

The file chosen is read and summarised (its sets with their poles and mean plane, its planes and user
planes, and what was left out or is not imported, with the reasons); what the file does not have cannot be
chosen; «Import» is grey with the reason until it can import; importing is one step «Import joints» with
each option, and a refusal stays said in the dialog."""

from __future__ import annotations

from _gui import answers, program, qapp
from _joint_files import archive, data_text, folder, views_text, write


def _file(where):
    rows = [["40.0", "250.0", "1"], ["42.0", "252.0", "1"], ["70.0", "10.0", "2"], ["71.0", "12.0", "2"],
            ["20.0", "100.0", ""], ["x", "1", ""]]
    return write(where, "survey.zzz", archive([
        ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))),
        ("b", views_text(sets=((1, "Bedding"), (2, "Joint set B")), user_planes=((1, "pit slope", 315, 45),)))]))


def _open(window, path):
    with answers(open_joints_path=lambda parent: str(path) if path else ""):
        window.actions_by_key["import_joints"].trigger()
        qapp().processEvents()
    return window.import_dialog


def test_the_file_chosen_is_read_and_summarised():
    with program() as app:
        window = app.new_project()
        with folder() as where:
            dialog = _open(window, _file(where))
            text = dialog.summary.toPlainText()
            assert "Sets: 2" in text and "Bedding: 2 poles, mean plane 41/251" in text
            assert "Planes: 5" in text and "User planes: 1" in text and "pit slope: 45/135" in text
            assert "Rows left out:" in text and "the orientation is not a number" in text
            assert "Not imported:" in text
            assert dialog.ok_button().isEnabled() and dialog.ok_button().text() == "Import"
            dialog.reject()


def test_without_a_file_or_with_nothing_chosen_import_is_grey_with_the_reason():
    with program() as app:
        window = app.new_project()
        dialog = _open(window, None)
        assert not dialog.ok_button().isEnabled() and dialog.reason_label.text() == "Choose a file of joints"
        with folder() as where:
            dialog.load(str(write(where, "notes.txt", "nothing here\n")))
            assert not dialog.ok_button().isEnabled()
            assert dialog.reason_label.text().startswith("notes.txt is neither a file of joints")
            dialog.load(str(write(where, "planes.csv", "Dip,Dip Direction\n40,250\n")))
            assert not dialog.kinds["sets"].isEnabled() and dialog.kinds["sets"].toolTip() == "The file has none"
            assert dialog.reason_label.text() == "Choose what to import from what the file has"
            dialog.kinds["planes"].setChecked(True)
            assert dialog.ok_button().isEnabled()
        dialog.reject()


def test_importing_replaces_or_appends_in_one_step():
    with program() as app:
        window = app.new_project()
        with folder() as where:
            path = _file(where)
            dialog = _open(window, path)
            dialog.kinds["user_planes"].setChecked(True)
            dialog.append.setChecked(True)
            dialog.accept()
            joints = window.document.project.section("joints")
            assert joints.count == 6 and joints.combination == (1, 2, 3)
            assert window.document.history.steps() == ["Import joints"]
            assert window.statusBar().currentMessage() == "3 joints imported; 0 left out as repeated"
            dialog = _open(window, path)
            dialog.kinds["sets"].setChecked(False)
            dialog.kinds["planes"].setChecked(True)
            dialog.accept()
            assert window.document.project.section("joints").count == 5, "replaced by the five planes"
            assert window.document.history.steps() == ["Import joints"] * 2


def test_a_refused_import_stays_said_in_the_dialog():
    with program() as app:
        window = app.new_project()
        with folder() as where:
            dialog = _open(window, _file(where))
            dialog.kinds["sets"].setChecked(False)
            dialog.kinds["user_planes"].setChecked(True)
            dialog.accept()
            assert dialog.isVisible()
            assert dialog.reason_label.text() == "With what is imported there would be 1 joints: at least three are needed"
            assert window.document.history.steps() == []
            dialog.reject()


def test_in_spanish_the_reasons_of_the_rows_left_out_are_in_spanish_too():
    with program() as app:
        app.new_project()
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        with folder() as where:
            dialog = _open(window, _file(where))
            text = dialog.summary.toPlainText()
            assert "Filas omitidas:" in text and "la orientación no es un número" in text, text
            assert "orientation" not in text
            dialog.reject()


def test_the_weights_of_terzaghi_change_the_means_shown():
    traverses = ({"ID": "L1", "Type": "0", "Orientation": "0", "Coord1": "0", "Coord2": "0"},)
    rows = [["40.0", "0.0", "1", "L1"], ["60.0", "30.0", "1", "L1"]]
    with program() as app:
        window = app.new_project()
        with folder() as where:
            path = write(where, "lines.zzz", archive([
                ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set", "Traverse"), traverses=traverses))]))
            dialog = _open(window, path)
            plain = dialog.read["sets"][0]["dip_direction"]
            dialog.weighted.setChecked(True)
            assert dialog.read["sets"][0]["dip_direction"] != plain
            dialog.reject()
