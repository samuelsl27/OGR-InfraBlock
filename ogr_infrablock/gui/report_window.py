# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the report and the exports (spec 014, RF-1 to RF-16; decisions 4, 5, 9, 12 to 14,
19 to 22, 24, 28, 29; plan, «Salidas desde la ventana»).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others. The report is the API's
(``report_generate``) with the translator of the window (RF-8), the colours of the wedges of the views (decision 2) and
the sample picked (spec 012). On the screen it follows the theme and is written again only when what it says changes
(``report_screen``); saved, printed, copied or opened in the browser it is always light (decision 13) and takes the
images of the views chosen, drawn here (decision 12). The questions that wait (where to save, the print preview, the
browser) go through ``gui.questions``, which a test answers.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QMarginsF, QMimeData
from PySide6.QtGui import QGuiApplication, QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtWidgets import QApplication

from ogr_ui.i18n import current_language, tr
from ogr_ui.themes import current_theme

from ogr_infrablock.core.messages import say
from ogr_infrablock.core.project.document import State
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.report_print import PDF_MARGIN_MM, print_pages
from ogr_infrablock.gui.said import text_of

#: decision 12: the widest an image of a view is laid out in the report, in pixels
IMAGE_WIDTH = 680


class ReportWindow:
    """The report's part of the main window."""

    def _build_report(self) -> None:
        self._report_cache: tuple | None = None
        self.report_dialog = None

    # -------------------------------------------------------- the report (RF-1, RF-8)

    def _report_options(self, images=()) -> dict:
        from ogr_infrablock.gui.wedge_colours import wedge_colour

        picked = self.picked_wedges() if hasattr(self, "picked_wedges") else None
        return {"tr": tr, "colours": {n: wedge_colour(n) for n in range(1, 11)}, "picked": picked,
                "images": list(images)}

    def report_text(self, format: str = "html", images=(), dark: bool = False) -> str | None:
        """The report in ``format`` («html», «text») in the language of the window, or None (said)."""

        done = self.run("report_generate", format=format, dark=dark, **self._report_options(images))
        return None if done is None else done["text"]

    def report_screen(self) -> tuple:
        """RF-1: (key, HTML) of the report on the screen: written again only when the project, its results, the sample
        picked, the language or the theme change."""

        document = self.document
        dark = current_theme() == "dark"
        picked = self.picked_wedges() if hasattr(self, "picked_wedges") else None
        key = (document.project, tuple((k, id(r)) for k, r in sorted(document.results.items())), id(picked),
               current_language(), dark, str(document.path))
        if self._report_cache is None or self._report_cache[0] != key:
            html = self.report_text("html", dark=dark) or ""
            self._report_cache = (key, html)
        return self._report_cache

    def report_status(self) -> str:
        """Decision 29: what the report is now: its results and the images it will take."""

        from ogr_infrablock.core.wedges.analysis import KEY

        state = self.document.state_of(KEY)
        lines = [tr("The results are current") if state is State.CURRENT else
                 tr("The results are out of date: compute the project again") if state is State.STALE else
                 tr("The results have not been computed")]
        images = self.document.project.section("report").images
        if images:
            lines.append(tr("{count} images of views will be added when the report is saved, printed or "
                            "copied").format(count=len(images)))
        return "\n".join(lines)

    def report_images(self) -> list:
        """Decision 12: an image of each view chosen that can be shown, drawn at its size in the window; a view that
        cannot is left out and the status bar says why. The window comes back to the view it showed."""

        from ogr_infrablock.api.report.document import Image
        from ogr_infrablock.gui.export import front_widget, view_image
        from ogr_infrablock.gui.views_window import VIEWS

        chosen = self.document.project.section("report").images
        if not chosen:
            return []
        names = {key: text for key, text, _action in VIEWS}
        reasons = self.view_reasons()
        before = self.current_view
        out, left = [], []
        try:
            for key in chosen:
                if reasons.get(key):
                    left.append(text_of(say("report.image_left_out", view=tr(names[key]), reason=reasons[key])))
                    continue
                self.set_view(key)
                QApplication.processEvents()
                if key in ("axis_plot", "probability"):
                    image = front_widget(self).grab().toImage()
                else:
                    image = view_image(self, 1.0)
                data = QByteArray()
                buffer = QBuffer(data)
                buffer.open(QIODevice.OpenModeFlag.WriteOnly)
                image.save(buffer, "PNG")
                width, height = image.width(), image.height()
                if width > IMAGE_WIDTH:
                    width, height = IMAGE_WIDTH, max(1, round(height * IMAGE_WIDTH / width))
                out.append(Image(tr(names[key]), bytes(data), width, height))
        finally:
            self.set_view(before)
        if left:
            self.statusBar().showMessage("; ".join(left), 10000)
        return out

    def report_document(self, images=()) -> QTextDocument | None:
        """The report, light, in a text document of Qt (for the PDF and the printer)."""

        html = self.report_text("html", images)
        if html is None:
            return None
        document = QTextDocument()
        document.setHtml(html)
        return document

    def do_info_viewer(self) -> None:
        self.set_view("report")

    # -------------------------------------------------------- the outputs (RF-9)

    def save_report(self, path: str | None = None) -> bool:
        """RF-9: the report to ``path`` (asked unless given): HTML (with its images inside), PDF or text."""

        if path is None:
            path = questions.save_report_path(self, Path(self.project_name()).stem + " — " + tr("Report"))
            if not path:
                return False
        suffix = Path(path).suffix.lower()
        images = self.report_images() if suffix in (".html", ".pdf") else []
        if suffix == ".pdf":
            document = self.report_document(images)
            if document is None:
                return False
            data = QByteArray()
            buffer = QBuffer(data)
            buffer.open(QIODevice.OpenModeFlag.WriteOnly)
            writer = QPdfWriter(buffer)
            writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            writer.setPageMargins(QMarginsF(*(PDF_MARGIN_MM,) * 4), QPageLayout.Unit.Millimeter)
            writer.setTitle(tr("Analysis Information"))
            writer.setCreator("OGR InfraBlock")
            print_pages(document, writer)
            del writer
            buffer.close()
            from ogr_infrablock.api.ops.exports import write_out
            from ogr_infrablock.core.messages import ProjectError

            try:
                write_out(Path(path), bytes(data))
            except ProjectError as error:
                self.statusBar().showMessage(text_of(error.said), 10000)
                return False
        else:
            done = self.run("report_generate", format="text" if suffix == ".txt" else "html", path=str(path),
                            **self._report_options(images))
            if done is None:
                return False
        self.statusBar().showMessage(tr("Report saved to {path}").format(path=path), 5000)
        return True

    def do_save_report(self) -> None:
        self.save_report()

    def do_print_report(self) -> None:
        """RF-9: the print preview of the report (light, with its images)."""

        document = self.report_document(self.report_images())
        if document is not None:
            questions.print_preview(self, document)

    def do_copy_report(self) -> None:
        """RF-9: the report to the clipboard as HTML (a word processor keeps its tables) and as text."""

        html = self.report_text("html", self.report_images())
        text = self.report_text("text")
        if html is None or text is None:
            return
        mime = QMimeData()
        mime.setHtml(html)
        mime.setText(text)
        QGuiApplication.clipboard().setMimeData(mime)
        self.statusBar().showMessage(tr("The report is on the clipboard"), 5000)

    def report_browser_path(self) -> Path:
        """Where the report opened in the browser is written: a file of this project in the temporary folder."""

        return Path(tempfile.gettempdir()) / f"ogr-infrablock-report-{os.getpid()}-{self.project_id}.html"

    def do_open_report_browser(self) -> None:
        """RF-9: the report written to a temporary file and opened in the browser of the system (no network)."""

        path = self.report_browser_path()
        done = self.run("report_generate", format="html", path=str(path), **self._report_options(self.report_images()))
        if done is not None:
            questions.open_in_browser(path)

    # -------------------------------------------------------- what the report shows (RF-4, RF-7)

    def _report_set(self, **arguments) -> None:
        if self.run("report_set", **arguments) is not None:
            self.refresh()

    def do_report_headings(self) -> None:
        from ogr_infrablock.gui.report_dialogs import HeadingsDialog

        got = self.run("report_get")
        if got is None:
            return
        dialog = HeadingsDialog(self, got["headings"], got["report"]["headings"], got["unused"])
        dialog.accepted.connect(lambda: self._report_set(headings=dialog.chosen()))
        self.report_dialog = dialog
        dialog.open()

    def do_report_wedge_data(self) -> None:
        from ogr_infrablock.gui.wedge_info import FieldFilterDialog

        got = self.run("report_get")
        if got is None:
            return
        dialog = FieldFilterDialog(self, got["report"]["fields"] or got["default_fields"], report=True,
                                   panel_keys=[f.key for f in self.wedge_fields()])
        dialog.accepted.connect(lambda: self._report_set(fields=dialog.chosen()))
        self.report_dialog = dialog
        dialog.open()

    def do_report_images(self) -> None:
        from ogr_infrablock.gui.report_dialogs import ImagesDialog
        from ogr_infrablock.gui.views_window import VIEWS

        got = self.run("report_get")
        if got is None:
            return
        views = [(key, text) for key, text, _action in VIEWS if key in got["images"]]
        dialog = ImagesDialog(self, views, got["report"]["images"], self.view_reasons())
        dialog.accepted.connect(lambda: self._report_set(images=dialog.chosen()))
        self.report_dialog = dialog
        dialog.open()

    # -------------------------------------------------------- the exports (RF-10 to RF-14)

    def _exported(self, done) -> bool:
        if done is not None:
            self.statusBar().showMessage(tr("Exported to {path}").format(path=done["path"]), 5000)
        return done is not None

    def export_wedge_table(self, path: str | None = None) -> bool:
        path = path or questions.save_table_path(self, tr("Wedges"))
        return bool(path) and self._exported(self.run("wedges_export", path=str(path), tr=tr))

    def do_export_wedge_table(self) -> None:
        self.export_wedge_table()

    def export_workbook(self, path: str | None = None) -> bool:
        path = path or questions.save_workbook_path(self, Path(self.project_name()).stem)
        return bool(path) and self._exported(self.run("workbook_export", path=str(path), tr=tr))

    def do_export_workbook(self) -> None:
        self.export_workbook()

    def dxf3d_arguments(self) -> dict:
        """RF-12, decision 19: what the 3D views show: the wedges of their visibility and the bolts of the designers."""

        from ogr_infrablock.gui.wedge_colours import wedge_colour

        state = self.view_state
        wedges = sorted(state.chosen) if state.wedges == "chosen" else state.wedges
        return {"wedges": wedges, "bolts": self.app.bolt_visibility(), "failure": state.bolt_failure,
                "colours": {n: wedge_colour(n) for n in range(1, 11)}}

    def export_dxf_3d(self, path: str | None = None, coordinates: str = "local") -> bool:
        path = path or questions.save_dxf3d_path(self, Path(self.project_name()).stem)
        return bool(path) and self._exported(self.run("dxf3d_export", path=str(path), coordinates=coordinates,
                                                      **self.dxf3d_arguments()))

    def do_export_dxf_3d(self) -> None:
        from ogr_infrablock.gui.report_dialogs import Dxf3dDialog
        from ogr_infrablock.gui.view3d_pages import WEDGE_VISIBILITY_TEXTS

        what = tr("Exported as the 3D views show them: {wedges}; bolts: {bolts}").format(
            wedges=tr(WEDGE_VISIBILITY_TEXTS[self.view_state.wedges]),
            bolts={"crossing": tr("Bolts Crossing Wedges"), "all": tr("All Bolts"),
                   "none": tr("No Bolts")}[self.app.bolt_visibility()])
        dialog = Dxf3dDialog(self, what)
        dialog.accepted.connect(lambda: self.export_dxf_3d(coordinates=dialog.coordinates()))
        self.report_dialog = dialog
        dialog.open()

    def export_exchange(self, path: str | None = None) -> bool:
        path = path or questions.save_json_path(self, Path(self.project_name()).stem)
        return bool(path) and self._exported(self.run("exchange_export", path=str(path)))

    def do_export_exchange(self) -> None:
        self.export_exchange()

    # -------------------------------------------------------- what can be done (B6)

    def _show_report(self) -> None:
        no_section = self.document.project.section("section") is None
        why = text_of(say("section.none"))
        for key in ("export_wedge_table", "export_dxf_3d", "export_exchange"):
            gate(self.actions_by_key[key], not no_section, why)
        if getattr(self, "current_view", None) == "report":
            page = self.pages.get("report") if hasattr(self, "pages") else None
            if page is not None:
                page.refresh()
