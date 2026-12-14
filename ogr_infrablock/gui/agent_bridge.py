# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The window's side of the channel with the MCP server (spec 015, RF-5, RF-9, RF-12, RF-26, RF-27; decisions 14, 15,
17, 48).

The side is OGR-CoreBlock's (C-017, ``ogr_coreblock.ui.agent_bridge.AgentBridge``): it runs the calls of the agent
in the window's thread, one at a time and in their order, with the same ``call`` of the window's actions — so an edit
is a step of the window's history, which Ctrl+Z undoes (RF-5, B9) —, shows what changed, computes the long ones with
the window's dialog of progress and its Cancel, makes the agent's calls wait while the user computes (RF-27) and, on
a «cancel» of the agent, stops only what the agent started (RF-26). Here is what this program gives it: the adapter
of the application (``_Host``), the picture of a view, drawn by the window as the report draws them (spec 014,
decision 12), and the batch and the automation, computed with their own Cancel (``run_cancellable``).
"""

from __future__ import annotations

from ogr_coreblock.ui.agent_bridge import AgentBridge
from PySide6.QtCore import QBuffer, QByteArray, QIODevice
from PySide6.QtWidgets import QApplication

from ogr_infrablock.api.program import PROGRAM
from ogr_infrablock.api.workspace import ApiError
from ogr_infrablock.core.messages import say

__all__ = ["AgentBridge", "agent_bridge"]


class _Host:
    """``gui.app.InfraBlockApp`` as the window's side of the core sees an application (decision 48)."""

    def __init__(self, app) -> None:
        self.app = app

    @property
    def workspace(self):
        return self.app.workspace

    def windows(self) -> list:
        return self.app.windows()

    def window(self, project_id):
        """The window of ``project_id``; the active one (or the first) without one."""

        windows = self.windows()
        if project_id is None:
            active = QApplication.activeWindow()
            return active if active in windows else (windows[0] if windows else None)
        return next((w for w in windows if w.project_id == project_id), None)

    def show_project(self, project_id: str) -> None:
        """A project made or opened by the agent, in its window: a new one, or its own brought to the front."""

        window = self.window(project_id)
        if window is None and project_id in self.app.workspace.documents:
            self.app._show(project_id).changed()
        elif window is not None:
            self.app.activate(window)

    def close_quietly(self, window) -> None:
        window.closing_quietly = True
        window.close()

    def changed(self, window) -> None:
        window.changed()

    def refresh(self, window) -> None:
        window.refresh()


def _view_image(host: _Host, view: str = "wedges3d", project_id: str | None = None) -> dict:
    """RF-12: a PNG of the view ``view`` of the window of ``project_id`` (the active one by default); the window comes
    back to its view."""

    from ogr_infrablock.gui.export import front_widget, view_image

    window = host.window(project_id)
    if window is None:
        raise ApiError(say("api.no_project", project_id=project_id or "—"))
    reason = window.view_reasons().get(view)
    if reason is None:
        raise ApiError(say("field.choice", path="view", found=view,
                           allowed=", ".join(k for k in window.view_reasons() if k != "report")))
    if reason:
        raise ApiError(say("bridge.view_not_shown", view=view, reason=reason))
    before = window.current_view
    try:
        window.set_view(view)
        QApplication.processEvents()
        image = front_widget(window).grab().toImage() if view in ("axis_plot", "probability") else \
            view_image(window, 1.0)
        data = QByteArray()
        buffer = QBuffer(data)
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        image.save(buffer, "PNG")
    finally:
        window.set_view(before)
    return {"png": bytes(data), "width": image.width(), "height": image.height(),
            "project_id": window.project_id, "view": view}


def _cancellable(window, name: str, kwargs: dict):
    """The batch and the automation with the dialog of progress of ``window``: its Cancel (or the agent's) stops the
    run, which writes what it did and says it was cancelled (decisions 20, 28)."""

    from ogr_infrablock.gui.automation_window import run_cancellable

    return run_cancellable(window, name, **kwargs)


def agent_bridge(app) -> AgentBridge:
    """The channel of the program ``app`` (``gui.app.InfraBlockApp``) with the MCP server; ``start()`` opens it."""

    host = _Host(app)
    return AgentBridge(host, PROGRAM, handlers={"view_image": lambda **kwargs: _view_image(host, **kwargs)},
                       runners={"batch_run": _cancellable, "automation_run": _cancellable})
