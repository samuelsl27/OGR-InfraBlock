# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The window's side of the channel with the MCP server (spec 015, RF-5, RF-9, RF-12; decisions 14, 15, 17).

The channel (``api.bridge.BridgeServer``) receives the calls in a thread of its own; here each one goes to a queue and
a signal wakes the window's thread, which runs them one at a time, in the order they came, with the same ``call`` of
its actions — so an edit is a step of the window's history, which Ctrl+Z undoes (RF-5, B9) — and then shows what
changed: a project made or opened in its window, one closed with its window, a change in the window of its project
(computed as after a change of the window's own). The long calculations run with the window's dialog of progress,
which has Cancel; a «cancel» from the server stops the one running, as that Cancel does. A picture of a view is drawn
by the window as the report draws them (spec 014, decision 12) and the window comes back to its view.
"""

from __future__ import annotations

import inspect
import queue
import threading

from ogr_ui.background import TaskCancelled, run_task
from ogr_ui.i18n import tr
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QObject, Qt, Signal
from PySide6.QtWidgets import QApplication

import ogr_infrablock
from ogr_infrablock.api.bridge import BridgeServer
from ogr_infrablock.api.catalog import KINDS, LONG
from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError
from ogr_infrablock.core.messages import say


class _Request:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.done = threading.Event()
        self.result = None
        self.error: BaseException | None = None


class AgentBridge(QObject):
    """The channel of the program ``app`` (``gui.app.InfraBlockApp``)."""

    _wake = Signal()

    def __init__(self, app) -> None:
        super().__init__()
        self.app = app
        self._queue: queue.Queue[_Request] = queue.Queue()
        self._busy = False
        self._wake.connect(self._drain, Qt.ConnectionType.QueuedConnection)
        self.server = BridgeServer(self._handle, version=ogr_infrablock.__version__)

    def start(self) -> None:
        self.server.start()

    def close(self) -> None:
        self.server.close()

    # -------------------------------------------------------- the channel's thread

    def _handle(self, data: dict):
        if "cancel" in data:
            # at once, not queued: it must stop the calculation that holds the queue (RF-11)
            for window in self.app.windows():
                if data["cancel"] in (None, window.project_id):
                    window.cancel_calculation()
            return {"cancelled": data["cancel"]}
        request = _Request(data)
        self._queue.put(request)
        self._wake.emit()
        request.done.wait()
        if request.error is not None:
            raise request.error
        return request.result

    # -------------------------------------------------------- the window's thread

    def _drain(self) -> None:
        """The requests waiting, one at a time (decision 15); one that comes while a calculation runs waits for it."""

        if self._busy:
            return
        self._busy = True
        try:
            while True:
                try:
                    request = self._queue.get_nowait()
                except queue.Empty:
                    return
                try:
                    request.result = self.dispatch(request.data["op"], dict(request.data.get("kwargs") or {}))
                except BaseException as error:  # noqa: BLE001  (every failure goes back to the server)
                    request.error = error
                finally:
                    request.done.set()
        finally:
            self._busy = False

    def _window(self, project_id):
        windows = self.app.windows()
        if project_id is None:
            active = QApplication.activeWindow()
            return active if active in windows else (windows[0] if windows else None)
        return next((w for w in windows if w.project_id == project_id), None)

    def dispatch(self, name: str, kwargs: dict):
        if name == "view_image":
            return self.view_image(**kwargs)
        if name in LONG:
            result = self._long(name, kwargs)
        else:
            result = call(self.app.workspace, name, **kwargs)
        self._show(name, kwargs, result)
        return result

    def _long(self, name: str, kwargs: dict):
        """A long calculation with the window's dialog of progress and its Cancel (decision 15)."""

        window = self._window(kwargs.get("project_id"))
        takes = inspect.signature(OPERATIONS[name]).parameters
        if window is None or "progress" not in takes:
            return call(self.app.workspace, name, **kwargs)
        if "tr" in takes:
            kwargs.setdefault("tr", tr)  # the files the window writes are in its language (decision 22)
        if "cancelled" in takes and name in ("batch_run", "automation_run"):
            from ogr_infrablock.gui.automation_window import run_cancellable

            try:
                return run_cancellable(window, name, **kwargs)
            except TaskCancelled:
                raise ApiError(say("compute.cancelled")) from None
        try:
            return run_task(window, lambda progress: call(self.app.workspace, name, progress=progress, **kwargs),
                            tr("Computing"))
        except TaskCancelled:
            raise ApiError(say("compute.cancelled")) from None

    def _show(self, name: str, kwargs: dict, result) -> None:
        """What changed, in its window."""

        if name in ("project_new", "project_open", "probabilistic_model") and isinstance(result, dict):
            project_id = result.get("project_id")
            window = self._window(project_id)
            if window is None and project_id in self.app.workspace.documents:
                window = self.app._show(project_id)
                window.changed()
            elif window is not None:
                self.app.activate(window)
            return
        if name == "project_close":
            window = self._window(kwargs.get("project_id"))
            if window is not None:
                window.closing_quietly = True
                window.close()
            return
        window = self._window(kwargs.get("project_id")) if "project_id" in kwargs else None
        if window is None:
            return
        kind = KINDS.get(name, "read")
        if kind in ("edit", "history"):
            window.changed()
        elif kind in ("compute", "project", "file") or name in LONG:
            window.refresh()

    def view_image(self, view: str = "wedges3d", project_id: str | None = None) -> dict:
        """RF-12: a PNG of the view ``view`` of the window of ``project_id`` (the active one by default)."""

        from ogr_infrablock.gui.export import front_widget, view_image

        window = self._window(project_id)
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
