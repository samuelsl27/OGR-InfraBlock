# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-13 to RF-23, UX (decisions 21, 33): the batch calculation and the automation from the window."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from _gui import answers, folder, program
from _reference import QUICK_START_SECTION
from _wedge_projects import quick_start
from _xlsx_reader import read as read_xlsx

from ogr_infrablock.api.ops import call
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import versions
from ogr_infrablock.core.report import xlsx


def _window(app):
    """A window with the quick-start tutorial."""

    window = app.new_project()
    workspace, pid = app.workspace, window.project_id
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
    call(workspace, "input_data_set", project_id=pid, compute=False, excavation={"trend": 45.0},
         joints={"joints": [{"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30.0, 150.0, 270.0)]})
    window.changed()
    return window


def _menus(window) -> dict[str, list[str]]:
    return {key: [a.data() for a in window.menus[key].actions() if a.data()] for key in window.menus}


def _save(path: Path, project) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fileformat.write_file(path, fileformat.to_bytes(project, {}, *versions()))
    return path


def test_rf13_to_rf16_the_batch_from_the_window_its_queue_its_log_and_what_is_grey_says_why():
    with program() as app, folder() as where:
        window = _window(app)
        assert "batch_compute" in _menus(window)["file"]  # rule 3 (and so in the command search)
        window.do_batch_compute()
        dialog = window.batch_dialog
        assert not dialog.compute_button.isEnabled()
        assert dialog.compute_button.toolTip() == "Add projects or a folder to the queue"
        assert not dialog.remove_button.isEnabled() and not dialog.open_button.isEnabled()
        first = _save(where / "one.ogrib", quick_start())
        turned = quick_start()
        turned = turned.with_section("excavation", replace(turned.section("excavation"), trend=80.0))
        _save(where / "more" / "two.ogrib", turned)
        (where / "more" / "bad.ogrib").write_text("{", encoding="utf-8")
        with answers(open_project_paths=lambda window, parent=None: [str(first)],
                     open_folder_path=lambda window, parent=None: str(where / "more")):
            dialog.add_files_button.click()
            dialog.add_folder_button.click()
            dialog.add_files_button.click()  # once in the queue
        assert dialog.paths() == [str(first), str(where / "more")] and dialog.compute_button.isEnabled()
        result = dialog.compute()
        log = [dialog.log.item(i).text() for i in range(dialog.log.count())]
        assert log[0] == "one: Computed" and log[1].startswith("bad: Not opened — ")
        assert log[2] == "two: Computed" and log[3] == f"Summary: {where / 'batch summary.xlsx'}"
        assert (where / "one" / "one.xlsx").is_file() and (where / "more" / "two" / "two.xlsx").is_file()
        rows = read_xlsx(where / "batch summary.xlsx")["Batch Compute"]["rows"]
        assert [r[0] for r in rows[1:]] == ["one", "bad", "two"] and result["projects"][1]["state"] == "not_opened"
        shown = []
        with answers(reveal=lambda path: shown.append(Path(path))):
            assert dialog.open_button.isEnabled()
            dialog.open_button.click()
        assert shown == [where]
        dialog.queue.setCurrentRow(0)
        dialog.remove_button.click()
        assert dialog.paths() == [str(where / "more")]
        # in Spanish, the words of the log and of the summary are the window's
        app.change_language("es")
        window = app.windows()[0]
        window.do_batch_compute()
        dialog = window.batch_dialog
        dialog.add_files([str(first)])
        dialog.summary.setText(str(where / "es.csv"))
        dialog.compute()
        assert dialog.log.item(0).text() == "one: Calculado"
        assert (where / "es.csv").read_text(encoding="utf-8").startswith("Proyecto,Fichero del proyecto,Estado")
        dialog.close()


def test_rf17_to_rf19_the_automation_from_the_window_the_template_the_run_and_what_is_grey_says_why():
    with program() as app, folder() as where:
        window = _window(app)
        assert "automate" in _menus(window)["analysis"]
        window.do_automate()
        dialog = window.automation_dialog
        top = [dialog.tree.topLevelItem(i).text(0) for i in range(dialog.tree.topLevelItemCount())]
        assert top[:3] == ["Tunnel", "Seismic Force", "Minimum Wedge Size"] and "Joint 1" in top
        assert not dialog.template_button.isEnabled()
        assert dialog.template_button.toolTip() == "Choose at least one datum that varies"
        assert not dialog.compute_button.isEnabled() and dialog.compute_button.toolTip() == "Choose the sheet to compute"
        assert not dialog.all_combinations.isEnabled()
        assert dialog.all_combinations.toolTip() == "With three joints there is one combination only"
        tunnel = dialog.tree.topLevelItem(0)
        length = next(tunnel.child(i) for i in range(tunnel.childCount()) if tunnel.child(i).text(0) == "Length")
        assert length.font(0).italic() and length.toolTip(0) == ("The tunnel length is not ticked\nTo use it, tick "
                                                                 "«Tunnel Length» in «Input Data»")  # R01-29
        dialog.choose(["excavation.trend"])
        assert dialog.template_button.isEnabled()
        sheet = where / "cases.xlsx"
        with answers(save_sheet_path=lambda window, title, name, parent=None: str(sheet)):
            dialog.template_button.click()
        assert dialog.sheet.text() == str(sheet) and dialog.compute_button.isEnabled()
        rows = read_xlsx(sheet)["Cases"]["rows"] + [["A", 60.0], ["B", 90.0]]
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        steps = window.document.history.steps()
        result = dialog.compute()
        assert result["computed"] == 3 and dialog.log.item(0).text() == "No errors found"
        assert window.document.history.steps() == steps  # the project does not change
        out = read_xlsx(Path(result["output"]))["Cases"]["rows"]
        assert [r[0] for r in out[2:]] == ["Project", "A", "B"] and out[0][2] == "Floor [1] — Factor of Safety"
        dialog.sheet.setText(str(where / "cases.csv"))
        assert not dialog.compute_button.isEnabled() and dialog.compute_button.toolTip() == "The sheet is not there"
        assert not dialog.other_sheet.isEnabled()
        dialog.close()
        # without a section there is nothing to automate (B6)
        call(app.workspace, "section_delete", project_id=window.project_id)
        window.changed()
        action = window.actions_by_key["automate"]
        assert not action.isEnabled() and action.statusTip() == "There is no section: draw one or use a template"


def test_rf17_ux_the_automation_reads_in_spanish():
    with program() as app:
        _window(app)
        app.change_language("es")
        window = app.windows()[0]
        window.do_automate()
        dialog = window.automation_dialog
        assert dialog.windowTitle() == "Automatizar desde hoja de cálculo"
        top = [dialog.tree.topLevelItem(i).text(0) for i in range(dialog.tree.topLevelItemCount())]
        assert top[0] == "Túnel" and "Junta 1" in top and "Propiedad de junta «Joint Property 1»" in top
        first = dialog.tree.topLevelItem(0).child(0)
        assert first.text(0) == "Dirección (trend)" and first.text(2) == "°"
        _fits(dialog)
        dialog.close()
        window.do_batch_compute()
        assert window.batch_dialog.windowTitle() == "Cálculo por lotes"
        _fits(window.batch_dialog)
        window.batch_dialog.close()


#: the screen of the guide (1366×768) less the task bar
SCREEN = (1366, 728)


def _fits(dialog) -> None:
    """UX: the dialog can be read whole at 1366×768."""

    least = dialog.minimumSizeHint()
    assert least.width() <= SCREEN[0] and least.height() <= SCREEN[1], (least.width(), least.height())


# ------------------------------------------------------------ Revision 01, R01-29: the italics explained (RF-3)


def _tip(item) -> list[str]:
    return [item.toolTip(column) for column in range(3)]


def _item(dialog, key):
    return dialog.items[key]


def test_r01_29_rf3_the_italics_are_explained_and_a_row_that_changes_one_is_not_computed():
    with program() as app, folder() as where:
        window = _window(app)
        window.do_automate()
        dialog = window.automation_dialog
        assert dialog.italics_note.text() == (
            "In italics: data the project does not use now (their tip says why and what to change). A row of the "
            "sheet that gives one of them a value other than the project's is not computed.")
        assert dialog.italics_note.isVisible() or not dialog.isVisible()
        length = _item(dialog, "excavation.length.value")
        assert length.font(0).italic() and length.font(2).italic()
        assert _tip(length) == ["The tunnel length is not ticked\nTo use it, tick «Tunnel Length» in «Input Data»"] * 3
        trend = _item(dialog, "excavation.trend")
        assert not trend.font(0).italic() and _tip(trend) == ["", "", ""]
        dialog.choose(["excavation.trend", "excavation.length.value"])
        sheet = where / "cases.xlsx"
        with answers(save_sheet_path=lambda window, title, name, parent=None: str(sheet)):
            dialog.template_button.click()
        log = [dialog.log.item(i).text() for i in range(dialog.log.count())]
        assert log[-1] == ("Data chosen that the project does not use now: Tunnel — Length. A row that gives one of "
                           "them a value other than the project's is not computed.")
        rows = read_xlsx(sheet)["Cases"]["rows"]
        length_now = rows[2][2]
        rows += [["same", 60.0, length_now], ["longer", 60.0, length_now + 10.0]]
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        result = dialog.compute()
        log = [dialog.log.item(i).text() for i in range(dialog.log.count())]
        assert log[0] == "Errors found: 1"
        assert log[1] == ("C5: Tunnel — Length: the project does not use this datum (The tunnel length is not ticked): "
                          "the row is not computed; to use it, tick «Tunnel Length» in «Input Data»")
        assert result["computed"] == 2
        dialog.close()
        # in Spanish
        app.change_language("es")
        window = app.windows()[0]
        window.do_automate()
        dialog = window.automation_dialog
        assert dialog.italics_note.text().startswith("En cursiva: datos que el proyecto no usa ahora")
        assert _tip(_item(dialog, "excavation.length.value"))[1] == (
            "La longitud del túnel no está marcada\nPara usarlo, marca «Longitud del túnel» en «Datos de entrada»")
        dialog.sheet.setText(str(sheet))
        dialog.compute()
        assert dialog.log.item(1).text().startswith("C5: Túnel — Longitud: el proyecto no usa este dato")
        _fits(dialog)
        dialog.close()


def test_r01_29_decision56_all_joint_combinations_takes_the_italics_of_every_combination():
    with program() as app:
        window = _window(app)
        call(app.workspace, "input_data_set", project_id=window.project_id, compute=False,
             joints={"joints": [{"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30.0, 150.0, 270.0,
                                                                                              90.0, 210.0)]})
        window.changed()
        window.do_automate()
        dialog = window.automation_dialog
        fourth = _item(dialog, "joints.joints[3].dip")
        assert dialog.all_combinations.isEnabled() and fourth.font(0).italic()
        assert "or tick «All joint combinations»" in fourth.toolTip(0)
        dialog.all_combinations.setChecked(True)
        assert not fourth.font(0).italic() and fourth.toolTip(0) == ""
        dialog.all_combinations.setChecked(False)
        assert fourth.font(0).italic()
        dialog.close()
