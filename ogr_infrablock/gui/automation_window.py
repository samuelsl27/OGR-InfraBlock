# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The window's part of the batch calculation and of the automation from a spreadsheet (spec 015, RF-13 to RF-23;
decisions 21, 33).

«File → Batch Compute...» and «Analysis → Automate from Spreadsheet...» open their dialogs (not modal); the run goes
in the background with the window's dialog of progress, whose Cancel stops it at the next project or row: what was
done is written (decisions 20, 28).
"""

from __future__ import annotations

from ogr_ui.background import TaskCancelled, run_task
from ogr_ui.i18n import tr

from ogr_infrablock.api.ops import call
from ogr_infrablock.gui.actions import gate


def run_cancellable(window, name: str, **arguments):
    """``batch_run`` or ``automation_run`` with the dialog of progress of ``window``: its Cancel stops the run, which
    writes what it did and says it was cancelled."""

    def task(progress):
        worker = getattr(window, "task_worker", None)

        def gentle(done: int, total: int) -> None:
            if progress is None:
                return
            try:
                progress(done, total)
            except TaskCancelled:
                pass  # the run sees the stop by «cancelled» and writes what it did

        cancelled = (lambda: worker.stop.is_set()) if worker is not None else (lambda: False)
        return call(window.app.workspace, name, cancelled=cancelled, progress=gentle, **arguments)

    return run_task(window, task, tr("Computing"))


class AutomationWindow:
    """The batch and the automation of the main window."""

    def _show_automation(self) -> None:
        has_section = self.document.project.section("section") is not None
        gate(self.actions_by_key["automate"], has_section, tr("There is no section: draw one or use a template"))

    def do_batch_compute(self) -> None:
        from ogr_infrablock.gui.batch_dialog import BatchDialog

        dialog = BatchDialog(self)
        self.batch_dialog = dialog
        dialog.show()

    def do_automate(self) -> None:
        from ogr_infrablock.gui.automation_dialog import AutomationDialog

        data = self.run("automation_variables")
        if data is None:
            return
        joints = len(self.document.project.section("joints").joints)
        dialog = AutomationDialog(self, data, joints)
        self.automation_dialog = dialog
        dialog.show()
