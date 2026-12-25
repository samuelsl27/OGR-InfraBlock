# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-27: «Joints → Import Joints...», off screen, with synthetic files.

The file chosen is read and summarised (its sets with their poles and mean plane, its planes and user
planes, and what was left out or is not imported, with the reasons); what the file does not have cannot be
chosen; «Import» is grey with the reason until it can import; importing is one step «Import joints» with
each option, and a refusal stays said in the dialog."""

from __future__ import annotations

from _gui import answers, program, qapp
from _joint_files import archive, data_text, folder, pole, results, views_text, write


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


def test_decision17_in_spanish_a_results_file_says_its_poles_and_its_reasons_in_spanish():
    poles = [pole(40.0, 250.0, "A"), pole(42.0, 252.0, "A", weight=0.0), pole(70.0, 10.0, "Dos")]
    with program() as app:
        app.new_project()
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        with folder() as where:
            dialog = _open(window, write(where, "r.zzz", results(poles, sets=("A", "Dos", "Dos"), Traverses=[1])))
            text = dialog.summary.toPlainText()
            assert "Polo 2: el peso de Terzaghi no es un número mayor que 0" in text, text
            assert "Polo 3: varias familias se llaman como la suya" in text and "Líneas de muestreo" in text
            assert "nan" not in text.lower() and dialog.ok_button().isEnabled()
            dialog.load(str(write(where, "r2.zzz", results(poles, version=None))))
            assert dialog.reason_label.text().startswith("El fichero no dice de qué versión")
            dialog.load(str(write(where, "r3.zzz", results(poles)[:700])))
            assert dialog.reason_label.text().startswith("El fichero está cortado o dañado")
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


# ------------------------------------------------------------ the K of Fisher (spec 012, decision 47; R01-33)


def test_decision47_the_k_of_each_set_is_in_the_summary_and_imported_by_default():
    """RF-1, RF-2 of R01-33: the box is checked by default, the summary gives the K of each set, and «Import» with the
    defaults puts the K of each set as the dispersion of its joint and the table in Fisher with K, in one step."""

    with program() as app:
        window = app.new_project()
        with folder() as where:
            dialog = _open(window, _file(where))
            assert dialog.fisher.isChecked() and dialog.fisher.isEnabled()
            ks = [s["k"] for s in dialog.read["sets"]]
            text = dialog.summary.toPlainText()
            assert all(f"Fisher K {k:.2f}" in text for k in ks), text
            assert dialog.values()["fisher"] is True
            dialog.append.setChecked(True)  # two sets: after the three joints of a new project
            assert not dialog.note_label.isVisibleTo(dialog), "the joints there are have no statistics"
            dialog.accept()
        joints = window.document.project.section("joints")
        assert (joints.statistics, joints.fisher_option) == ("fisher", "k")
        assert [j.dispersion for j in joints.joints] == [None] * 3 + ks
        assert window.document.history.steps() == ["Import joints"]


def test_decision47_without_the_box_the_table_stays_as_it_was():
    with program() as app:
        window = app.new_project()
        with folder() as where:
            dialog = _open(window, _file(where))
            dialog.fisher.setChecked(False)
            assert dialog.values()["fisher"] is False
            dialog.kinds["planes"].setChecked(True)
            dialog.accept()
        joints = window.document.project.section("joints")
        assert joints.statistics == "none" and all(j.dispersion is None for j in joints.joints)


def test_decision47_the_box_is_grey_with_its_reason_without_sets_or_without_a_k():
    with program() as app:
        window = app.new_project()
        with folder() as where:
            dialog = _open(window, _file(where))
            dialog.kinds["sets"].setChecked(False)
            dialog.kinds["planes"].setChecked(True)
            assert not dialog.fisher.isEnabled() and dialog.values()["fisher"] is False
            assert dialog.fisher.toolTip() == "Only the sets bring it: choose Sets"
            dialog.kinds["sets"].setChecked(True)
            assert dialog.fisher.isEnabled()
            # sets of one pole and of equal poles: no K (Fisher 1953: (N − 1)/(N − R))
            rows = [["40.0", "250.0", "1"], ["20.0", "100.0", "2"], ["20.0", "100.0", "2"], ["70.0", "10.0", "3"]]
            dialog.load(str(write(where, "single.zzz", archive([
                ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))),
                ("b", views_text(sets=((1, "One"), (2, "Equal"), (3, "Lone"))))]))))
            assert "One: 1 poles, mean plane 40/250, no Fisher K" in dialog.summary.toPlainText()
            assert not dialog.fisher.isEnabled() and dialog.fisher.toolTip() == "No set of the file has a Fisher K"
            assert dialog.values()["fisher"] is False
            dialog.reject()


def test_decision47_appending_to_another_statistics_says_what_changes_before_importing():
    """Decision 47 (4): appending with the K to a table of dip and dip direction with distributions, the dialog says
    that they stop acting; replacing, or without the box, it says nothing."""

    normal = {"kind": "normal", "std": 2.0, "relative_minimum": 5.0, "relative_maximum": 5.0}
    with program() as app:
        window = app.new_project()
        window.run("joints_set", statistics={"method": "dip_dip_direction", "fisher_option": "std"},
                   joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", "dip_stats": normal}
                           for d in (180.0, 60.0, 300.0)])
        with folder() as where:
            dialog = _open(window, _file(where))
            assert not dialog.note_label.isVisibleTo(dialog), "replacing: nothing is left to change"
            dialog.append.setChecked(True)
            assert dialog.note_label.isVisibleTo(dialog)
            assert dialog.note_label.text() == ("The table goes to Fisher: the distributions of dip and dip direction "
                                                "of the joints already there are kept, but stop acting")
            dialog.fisher.setChecked(False)
            assert not dialog.note_label.isVisibleTo(dialog)
            dialog.fisher.setChecked(True)
            dialog.accept()
        joints = window.document.project.section("joints")
        assert joints.statistics == "fisher" and joints.joints[0].dip_stats.kind == "normal"


def test_decision47_in_spanish_the_k_and_the_box_too():
    with program() as app:
        app.new_project()
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        with folder() as where:
            dialog = _open(window, _file(where))
            assert dialog.fisher.text() == "K de Fisher de las familias"
            assert "K de Fisher " in dialog.summary.toPlainText()
            dialog.reject()


def test_decision47_rf3_in_a_deterministic_analysis_the_k_is_kept_for_the_probabilistic():
    """RF-3 of R01-33: the box is there in a deterministic analysis and the K is kept as the dispersion of its joint,
    without touching the fingerprint of the model (spec 012, decision 33: no deterministic result goes out of date);
    turned to probabilistic, each joint of a set is a variable of Fisher with that K."""

    from ogr_infrablock.core.project.compute import model_fingerprint
    from ogr_infrablock.core.probabilistic.variables import variables

    prints = {}
    for fisher in (True, False):
        with program() as app:
            window = app.new_project()
            assert window.run("probabilistic_get")["type"] == "deterministic"
            with folder() as where:
                dialog = _open(window, _file(where))
                assert dialog.fisher.isEnabled()
                dialog.fisher.setChecked(fisher)
                dialog.kinds["user_planes"].setChecked(True)  # two sets and a user plane: three joints
                ks = [s["k"] for s in dialog.read["sets"]]
                dialog.accept()
            project = window.document.project
            prints[fisher] = model_fingerprint(project)
            if fisher:
                assert [j.dispersion for j in project.section("joints").joints] == ks + [None]
                window.run("probabilistic_set", type="probabilistic")
                found, _ = variables(window.document.project)
                assert [(v.name, v.sampling.k) for v in found if v.fisher] == [("J1", ks[0]), ("J2", ks[1])]
    assert prints[True] == prints[False]


def test_decision47_the_tutorial_of_importing_from_the_window_gives_the_k_of_the_reference():
    """Validation of R01-33 (rule 1): the file of the stereonet program of the tutorial of importing joints of the
    reference program, imported from the window with the defaults, gives its three joints the K its model of the
    tutorial stores (four decimals: to 1e-4) and the table goes to Fisher with K, without typing anything."""

    from _reference import IMPORT_TUTORIAL_FISHER_K, private_examples

    from ogr_infrablock.core.messages import ProjectError

    files = []
    for path in private_examples("Tutorial 8.*"):  # the file of joints, not its view state
        try:
            from ogr_infrablock.core.joints.importing import read

            read(path)
            files.append(path)
        except ProjectError:
            pass
    if not files:
        return  # the private references are not here (the continuous integration): nothing to read
    with program() as app:
        window = app.new_project()
        dialog = _open(window, files[0])
        assert dialog.fisher.isChecked() and [round(s["k"], 2) for s in dialog.read["sets"]] == [78.06, 50.70, 68.33]
        dialog.accept()
        joints = window.document.project.section("joints")
        assert (joints.statistics, joints.fisher_option) == ("fisher", "k") and joints.count == 3
        for joint, k in zip(joints.joints, IMPORT_TUTORIAL_FISHER_K):
            assert abs(joint.dispersion - k) < 1e-4, (joint.dispersion, k)
