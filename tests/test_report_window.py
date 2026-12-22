# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, T18 to T22: the report and the exports in the window — the view «Info Viewer» (Ctrl+I) and its panel, the
dialogs of headings, wedge data and images, saving (HTML, PDF, text), printing, copying and the browser (the questions
answered by the test), the exports and the summary in «Project Settings». On the quick-start tutorial."""

from __future__ import annotations

import csv
import json

from _gui import answers, folder, menu_tree, program, qapp
from _reference import QUICK_START_SECTION
from _xlsx_reader import read

from ogr_infrablock.api.ops import call

ROUGH = {"key": "rough", "name": "rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}}
SMOOTH = {"key": "smooth", "name": "smooth", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}


def _window(app):
    """A window with the quick-start tutorial: trend 45, J1 60/030 rough, J2 60/150 and J3 60/270 smooth."""

    window = app.new_project()
    workspace, pid = app.workspace, window.project_id
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
    call(workspace, "excavation_set", project_id=pid, trend=45.0, compute=False)
    call(workspace, "joints_set", project_id=pid, compute=False,
         joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                 {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                 {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}], properties=[ROUGH, SMOOTH])
    window.changed()
    return window


def _report(window):
    window.do_info_viewer()
    return window.page("report")


# ------------------------------------------------------------ T18: the view (RF-1)


def test_rf1_the_info_viewer_is_a_view_of_the_selector_with_ctrl_i_and_its_actions_are_in_menus():
    with program() as app:
        window = _window(app)
        actions = window.actions_by_key
        assert actions["info_viewer"].shortcut().toString() == "Ctrl+I"
        assert actions["wedge_info"].shortcut().toString() == ""  # decision 5
        # spec 001, decision 64 (R01-11): «View» has submenus
        menus = {key: [a.data() for a in menu_tree(window.menus[key]) if a.data()] for key in window.menus}
        for key, menu in (("info_viewer", "view"), ("open_report_browser", "view"), ("save_report", "file"),
                          ("print_report", "file"), ("export_wedge_table", "file"), ("export_workbook", "file"),
                          ("export_dxf_3d", "file"), ("export_exchange", "file"), ("copy_report", "edit"),
                          ("report_headings", "analysis"), ("report_wedge_data", "analysis"),
                          ("report_images", "analysis")):
            assert key in menus[menu], key
        selector = window.view_selector
        index = selector.findData("report")
        assert selector.itemText(index) == "Info Viewer" and selector.model().item(index).isEnabled()
        page = _report(window)
        assert window.current_view == "report" and actions["info_viewer"].isChecked()
        text = page.browser.toPlainText()
        assert "Analysis Information" in text and "Project Summary" in text and "Roof [8]" in text
        assert "Minimum factor of safety: 0.000 — Roof [8]" in text


def test_rf1_the_view_follows_the_project_and_the_language_and_greys_what_needs_a_section():
    with program() as app:
        window = _window(app)
        page = _report(window)
        assert "45.00°" in page.browser.toPlainText()
        call(app.workspace, "excavation_set", project_id=window.project_id, trend=50.0, compute=False)
        window.changed()
        assert "50.00°" in page.browser.toPlainText()
        app.change_language("es")
        (window,) = app.windows()
        page = _report(window)
        text = page.browser.toPlainText()
        assert "Resumen del proyecto" in text and "Información de cuñas" in text and "Techo [8]" in text
        app.change_language("en")
        (window,) = app.windows()
        call(app.workspace, "section_delete", project_id=window.project_id)
        window.changed()
        action = window.actions_by_key["export_wedge_table"]
        assert not action.isEnabled() and action.statusTip().startswith("There is no section")


# ------------------------------------------------------------ T19: the panel and the dialogs (RF-4, RF-7)


def test_rf4_rf7_the_panel_and_the_dialogs_change_what_the_report_shows_in_one_step():
    with program() as app:
        window = _window(app)
        page = _report(window)
        panel = window.view_panel
        assert panel.pages.currentWidget() is panel.report
        assert [b.objectName() for b in panel.report_buttons][:3] == ["report_headings_button",
                                                                      "report_wedge_data_button",
                                                                      "report_images_button"]
        assert panel.report_summary.text() == "The results are current"
        # headings: those not used say so; OK grey with none
        window.do_report_headings()
        dialog = window.report_dialog
        assert dialog.boxes["seismic"].text() == "Seismic Force (not used by this project)"
        for box in dialog.boxes.values():
            box.setChecked(False)
        assert not dialog.ok.isEnabled() and dialog.ok.toolTip() == "Choose one heading at least"
        dialog.boxes["summary"].setChecked(True)
        dialog.boxes["wedges"].setChecked(True)
        dialog.accept()
        assert call(app.workspace, "report_get", project_id=window.project_id)["report"]["headings"] == [
            "summary", "wedges"]
        assert window.document.history.steps()[-1] == "Report settings"
        text = page.browser.toPlainText()
        assert "Joint Orientations" not in text and "Wedge Information" in text
        # wedge data: «As in the Panel» takes those of the panel
        app.set_wedge_fields(["fs", "volume"])
        window.do_report_wedge_data()
        dialog = window.report_dialog
        assert dialog.windowTitle() == "Report Wedge Data"
        dialog.as_panel.click()
        assert dialog.chosen() == ["fs", "volume"]
        dialog.accept()
        assert "Wedge Volume (m³)" in page.browser.toPlainText()
        # images: a view that cannot be shown says why
        window.do_report_images()
        dialog = window.report_dialog
        assert "probability" in dialog.boxes and dialog.boxes["probability"].toolTip()
        dialog.boxes["section"].setChecked(True)
        dialog.accept()
        assert call(app.workspace, "report_get", project_id=window.project_id)["report"]["images"] == ["section"]
        window.refresh()
        assert "1 images of views will be added" in panel.report_summary.text()
        window.do_undo()
        assert call(app.workspace, "report_get", project_id=window.project_id)["report"]["images"] == []


# ------------------------------------------------------------ T20: the outputs (RF-7, RF-9)


def test_rf7_rf9_saved_as_html_pdf_and_text_with_the_images_and_light():
    with program() as app:
        window = _window(app)
        call(app.workspace, "report_set", project_id=window.project_id, images=["section", "wedges3d"])
        window.changed()
        with folder() as where:
            assert window.save_report(str(where / "r.html"))
            html = (where / "r.html").read_text(encoding="utf-8")
            assert html.count('src="data:image/png;base64,') == 2 and "#ffffff" in html
            assert "Opening Section" in html and "3D Wedge View" in html
            assert window.current_view == "section"  # back to the view it showed
            assert window.save_report(str(where / "r.pdf"))
            pdf = (where / "r.pdf").read_bytes()
            assert pdf.startswith(b"%PDF") and len(pdf) > 5000
            with answers(save_report_path=lambda w, name: str(where / "r.txt")):
                window.do_save_report()
            text = (where / "r.txt").read_text(encoding="utf-8")
            assert text.startswith("Analysis Information") and "Roof [8]" in text
            from _rule9_files import problems

            assert problems(where) == []


def test_rf9_print_copy_and_browser_go_through_the_questions_and_the_clipboard():
    with program() as app:
        window = _window(app)
        printed, opened = [], []
        with answers(print_preview=lambda w, document: printed.append(document.toPlainText()) or True,
                     open_in_browser=lambda path: opened.append(path) or True):
            window.do_print_report()
            window.do_open_report_browser()
        assert printed and "Wedge Information" in printed[0]
        path = opened[0]
        try:
            assert path.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
        finally:
            path.unlink()
        window.do_copy_report()
        clipboard = qapp().clipboard()
        try:
            mime = clipboard.mimeData()
            assert mime.hasHtml() and "Roof [8]" in mime.html()
            assert mime.text().startswith("Analysis Information")
        finally:
            clipboard.clear()  # rule 5: nothing left behind (and no data of ours on the clipboard when Qt ends)


# ------------------------------------------------------------ T21: the exports (RF-10 to RF-14, RF-16)


def test_rf10_to_rf14_the_exports_from_the_window():
    with program() as app:
        window = _window(app)
        with folder() as where:
            with answers(save_table_path=lambda w, name: str(where / "w.csv"),
                         save_workbook_path=lambda w, name: str(where / "p.xlsx"),
                         save_dxf3d_path=lambda w, name: str(where / "d.dxf"),
                         save_json_path=lambda w, name: str(where / "e.json")):
                window.do_export_wedge_table()
                window.do_export_workbook()
                window.do_export_dxf_3d()
                dialog = window.report_dialog
                from PySide6.QtWidgets import QLabel

                assert dialog.findChild(QLabel, "dxf_what").text() == (
                    "Exported as the 3D views show them: All Wedges; bolts: Bolts Crossing Wedges")
                dialog.world.setChecked(True)
                dialog.accept()
                window.do_export_exchange()
            rows = list(csv.reader(open(where / "w.csv", encoding="utf-8")))
            assert rows[0] == ["Wedge", "Factor of Safety", "Wedge Weight (kN)", "Required Support Pressure (kPa)",
                               "Failure Mode"]
            assert "Roof (8)" in read(where / "p.xlsx")
            assert "WEDGE_8_ROOF" in (where / "d.dxf").read_text(encoding="ascii")
            assert json.loads((where / "e.json").read_text(encoding="utf-8"))["format"] == "ogr-block-exchange"
        # the 3D DXF follows the visibility of the views
        window.set_wedge_visibility("perimeter")
        assert window.dxf3d_arguments()["wedges"] == "perimeter"


def test_rf16_the_exports_of_the_probabilistic_analysis_and_of_the_plot_offer_a_spreadsheet():
    from ogr_infrablock.gui import questions

    with program() as app:
        window = _window(app)
        filters = []

        def save(w, title, filters_text, name, parent=None):
            filters.append(filters_text)
            return "", ""

        from ogr_ui import file_folders

        before = file_folders.get_save_file_name
        file_folders.get_save_file_name = save
        try:
            assert questions.save_table_path(window, "x") == ""
        finally:
            file_folders.get_save_file_name = before
        assert "*.xlsx" in filters[0] and "*.csv" in filters[0]


# ------------------------------------------------------------ T22: the summary in «Project Settings» (RF-15)


def test_rf15_the_summary_page_of_the_project_settings_heads_the_report():
    with program() as app:
        window = _window(app)
        window.do_project_settings()
        dialog = window.settings_dialog
        page = dialog.page("Project Summary")
        assert page is not None
        page.fields["title"].setText("Cavern 3")
        page.fields["author"].setText("S. S.")
        page.today.click()
        assert len(page.date.text()) == 10
        page.comments.setPlainText("Line one\nLine two")
        dialog.accept()
        summary = call(app.workspace, "settings_get", project_id=window.project_id)["summary"]
        assert summary["title"] == "Cavern 3" and summary["comments"] == "Line one\nLine two"
        assert window.document.history.steps()[-1] == "Project settings"
        text = _report(window).browser.toPlainText()
        assert "Cavern 3" in text and "S. S." in text
        # restoring the factory settings leaves the summary
        window.do_project_settings()
        dialog = window.settings_dialog
        dialog.restore_factory()
        assert dialog.page("Project Summary").fields["title"].text() == "Cavern 3"
        dialog.reject()
