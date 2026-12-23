# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The few questions the window asks and waits for (spec 001, RF-10, RF-11, RF-15, RF-16).

They are modal: a test cannot answer them (AGENTS.md, no modal dialogs in tested code; the suite's
runner makes them fail). So the window asks through these functions only, and a test puts its
answer in their place and gives the originals back after (rule 5). B9: only what cannot be undone
is asked — losing unsaved changes, overwriting a file changed by someone else.
"""

from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QMessageBox, QWidget

from ogr_ui import file_folders
from ogr_ui.i18n import tr

SAVE, DISCARD, CANCEL, OVERWRITE, SAVE_AS = "save", "discard", "cancel", "overwrite", "save_as"


def _filters() -> str:
    return tr("OGR InfraBlock projects (*.ogrib)")


def ask_unsaved(parent: QWidget, name: str) -> str:
    """RF-15: SAVE, DISCARD or CANCEL for a project with unsaved changes."""

    box = QMessageBox(QMessageBox.Icon.Warning, tr("Unsaved changes"),
                      tr("«{name}» has changes that are not saved.").format(name=name),
                      QMessageBox.StandardButton.NoButton, parent)
    save = box.addButton(tr("Save"), QMessageBox.ButtonRole.AcceptRole)
    discard = box.addButton(tr("Don't Save"), QMessageBox.ButtonRole.DestructiveRole)
    box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(save)
    box.exec()
    clicked = box.clickedButton()
    return SAVE if clicked is save else DISCARD if clicked is discard else CANCEL


def ask_changed_on_disk(parent: QWidget, name: str) -> str:
    """RF-11: OVERWRITE, SAVE_AS or CANCEL when the file changed on disk since it was read."""

    box = QMessageBox(QMessageBox.Icon.Warning, tr("File changed on disk"),
                      tr("«{name}» has changed on disk since it was opened or saved. Saving now would "
                         "replace those changes.").format(name=name),
                      QMessageBox.StandardButton.NoButton, parent)
    save_as = box.addButton(tr("Save As..."), QMessageBox.ButtonRole.AcceptRole)
    overwrite = box.addButton(tr("Overwrite"), QMessageBox.ButtonRole.DestructiveRole)
    box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(save_as)
    box.exec()
    clicked = box.clickedButton()
    return OVERWRITE if clicked is overwrite else SAVE_AS if clicked is save_as else CANCEL


def tell_error(parent: QWidget, title: str, text: str) -> None:
    """A file that cannot be read or written: what and why (RF-9, RF-10)."""

    QMessageBox.warning(parent, title, text)


def open_path(window) -> str:
    """The file chosen to open, or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Open Project"), _filters())
    return path


def open_properties_path(window) -> str:
    """The project file to import properties from (spec 001, RF-38), or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Import Properties"), _filters())
    return path


def ask_replace(parent: QWidget, name: str) -> bool:
    """Spec 001, decision 66 (R01-11, RF-7): whether to replace ``name``, a project file that is there, when the dialog
    of the system asked about another name (the one chosen, without ``.ogrib``)."""

    box = QMessageBox(QMessageBox.Icon.Warning, tr("Save Project As"),
                      tr("«{name}» is already there. Replace it?").format(name=name),
                      QMessageBox.StandardButton.NoButton, parent)
    replace = box.addButton(tr("Replace"), QMessageBox.ButtonRole.DestructiveRole)
    box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
    box.exec()
    return box.clickedButton() is replace


def save_path(window, name: str) -> str:
    """The file chosen to save in, or ''; with the extension when the user left it out. Spec 001, decision 66 (R01-11,
    RF-7): the name chosen with another extension («plan.dxf») is written with ``.ogrib`` («plan.dxf.ogrib»: the file
    chosen is not touched), and when that one is there the program asks before replacing it, since the dialog of the
    system asked about the other; '' when the answer is no."""

    from pathlib import Path

    path, _ = file_folders.get_save_file_name(window, tr("Save Project As"), _filters(), name)
    if path and not path.lower().endswith(".ogrib"):
        path += ".ogrib"
        if Path(path).exists() and not ask_replace(window, Path(path).name):
            return ""
    return path


def reveal(folder) -> None:
    """«Open File Location»: the folder in the system's file explorer (RF-17)."""

    QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))


# ------------------------------------------------------------ spec 002: tables of coordinates and DXF


def open_text_path(window) -> str:
    """A text file of coordinates to import into the table (spec 002, RF-6), or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Import Coordinates"),
                                              tr("Text files (*.txt *.csv *.dat);;All files (*)"))
    return path


def save_text_path(window) -> str:
    """Where to export the table of coordinates (spec 002, RF-6), or ''; ``.csv`` when left out."""

    path, _ = file_folders.get_save_file_name(window, tr("Export Coordinates"), tr("Comma-separated text (*.csv)"),
                                              "coordinates.csv")
    if path and "." not in path.replace("\\", "/").rsplit("/", 1)[-1]:
        path += ".csv"
    return path


def open_dxf_path(window) -> str:
    """A DXF to import the section from (spec 002, RF-26), or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Import DXF"), tr("DXF drawings (*.dxf)"))
    return path


def save_dxf_path(window, name: str) -> str:
    """Where to export the section as DXF (spec 002, RF-30), or ''; ``.dxf`` when left out."""

    path, _ = file_folders.get_save_file_name(window, tr("Export DXF"), tr("DXF drawings (*.dxf)"), name)
    if path and not path.lower().endswith(".dxf"):
        path += ".dxf"
    return path


# ------------------------------------------------------------ spec 004: importing joints


def open_joints_path(window) -> str:
    """A file of joints to import (spec 004, RF-27), or ''. Every file: OGR-CoreBlock recognises a file of
    the stereonet program by its content, whatever its name (decision 14 of the spec)."""

    path, _ = file_folders.get_open_file_name(window, tr("Import Joints"),
                                              tr("All files (*)") + ";;" + tr("CSV tables (*.csv)"))
    return path


def save_csv_path(window, name: str) -> str:
    """Spec 005, RF-32: the CSV file to export the list of the combination analyzer to, or ''; with the
    extension when the user left it out."""

    path, _ = file_folders.get_save_file_name(window, tr("Export CSV"), tr("CSV files (*.csv)"), name)
    if path and not path.lower().endswith(".csv"):
        path += ".csv"
    return path


# ------------------------------------------------------------ spec 011: images and exported views


def open_image_path(window) -> str:
    """An image to put on a view as an annotation (spec 011, RF-20), or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Image"),
                                              tr("Images (*.png *.jpg *.jpeg *.bmp *.gif)"))
    return path


def save_image_path(window, name: str, svg: bool) -> str:
    """Where to export the view (spec 011, RF-22), or ''; with the extension of its format when left out."""

    filters = tr("PNG images (*.png)") + (";;" + tr("SVG drawings (*.svg)") if svg else "")
    path, chosen = file_folders.get_save_file_name(window, tr("Export Image"), filters, name)
    if path and not path.lower().endswith((".png", ".svg")):
        path += ".svg" if "svg" in (chosen or "").lower() else ".png"
    return path


# ------------------------------------------------------------ spec 014: the report and the exports


def _with_suffix(path: str, chosen: str, suffixes: tuple[str, ...]) -> str:
    """``path`` with the suffix of the filter ``chosen`` (the first of ``suffixes`` it names) when it has none of
    them."""

    if not path or path.lower().endswith(suffixes):
        return path
    for suffix in suffixes:
        if suffix[1:] in (chosen or "").lower():
            return path + suffix
    return path + suffixes[0]


def save_report_path(window, name: str) -> str:
    """Spec 014, RF-9: where to save the report (HTML, PDF or text), or ''."""

    filters = ";;".join((tr("HTML pages (*.html)"), tr("PDF documents (*.pdf)"), tr("Text files (*.txt)")))
    path, chosen = file_folders.get_save_file_name(window, tr("Save Report"), filters, name)
    return _with_suffix(path, chosen, (".html", ".pdf", ".txt"))


def save_table_path(window, name: str) -> str:
    """Spec 014, RF-10, RF-16: where to export a table (CSV or spreadsheet), or ''."""

    filters = tr("CSV files (*.csv)") + ";;" + tr("Spreadsheets (*.xlsx)")
    path, chosen = file_folders.get_save_file_name(window, tr("Export Table"), filters, name)
    return _with_suffix(path, chosen, (".csv", ".xlsx"))


def save_workbook_path(window, name: str) -> str:
    """Spec 014, RF-11: where to export the workbook of the project, or ''."""

    path, chosen = file_folders.get_save_file_name(window, tr("Export Project Workbook"), tr("Spreadsheets (*.xlsx)"),
                                                   name)
    return _with_suffix(path, chosen, (".xlsx",))


def save_dxf3d_path(window, name: str) -> str:
    """Spec 014, RF-12: where to export the 3D DXF, or ''."""

    path, chosen = file_folders.get_save_file_name(window, tr("Export 3D DXF"), tr("DXF drawings (*.dxf)"), name)
    return _with_suffix(path, chosen, (".dxf",))


def save_json_path(window, name: str) -> str:
    """Spec 014, RF-14: where to export the data of exchange, or ''."""

    path, chosen = file_folders.get_save_file_name(window, tr("Export Exchange Data"), tr("JSON files (*.json)"), name)
    return _with_suffix(path, chosen, (".json",))


def open_in_browser(path) -> bool:
    """Spec 014, RF-9: a file in the web browser of the system (a local file: no network)."""

    return QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


def print_preview(window, document) -> bool:
    """Spec 014, RF-9: the print preview of a ``QTextDocument``; True when it was printed."""

    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout
    from PySide6.QtPrintSupport import QPrintPreviewDialog, QPrinter

    from ogr_infrablock.gui.report_print import PDF_MARGIN_MM, print_pages

    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setPageMargins(QMarginsF(*(PDF_MARGIN_MM,) * 4), QPageLayout.Unit.Millimeter)
    dialog = QPrintPreviewDialog(printer, window)
    dialog.setWindowTitle(tr("Print Report"))
    # decision 39: the pages of the PDF, not Qt's own printing (2 cm more a side, the views cut)
    dialog.paintRequested.connect(lambda device: print_pages(document, device))
    return dialog.exec() == QPrintPreviewDialog.DialogCode.Accepted


# ------------------------------------------------------------ spec 015: the batch calculation and the automation


def open_project_paths(window, parent=None) -> list[str]:
    """Spec 015, RF-13: the projects chosen for the queue of the batch, or none."""

    from PySide6.QtWidgets import QFileDialog

    paths, _ = QFileDialog.getOpenFileNames(parent or window, tr("Add Projects"), file_folders.start_folder(window),
                                            _filters())
    if paths:
        file_folders.remember_folder(window, paths[0])
    return list(paths)


def open_folder_path(window, parent=None) -> str:
    """Spec 015, RF-13: a folder whose projects go to the queue of the batch, or ''."""

    from PySide6.QtWidgets import QFileDialog

    return QFileDialog.getExistingDirectory(parent or window, tr("Add Folder"), file_folders.start_folder(window))


def save_sheet_path(window, title: str, name: str, parent=None) -> str:
    """Spec 015, RF-15, RF-18: where to write a spreadsheet or a CSV (a summary, a template), or ''."""

    filters = tr("Spreadsheets (*.xlsx)") + ";;" + tr("CSV files (*.csv)")
    path, chosen = file_folders.get_save_file_name(window, title, filters, name, parent)
    return _with_suffix(path, chosen, (".xlsx", ".csv"))


def open_sheet_path(window, parent=None) -> str:
    """Spec 015, RF-19: the filled sheet to compute, or ''."""

    path, _ = file_folders.get_open_file_name(window, tr("Open Sheet"),
                                              tr("Spreadsheets and CSV files (*.xlsx *.csv)"), parent)
    return path
