# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A window of views of a project (spec 011, RF-23; decision 4).

«Window → New View Window» opens one: another window of the same project with its own drop-down of the views that
only show (the stereonet and the four 3D views), the controls of OGR-CoreBlock under each 3D view (separation,
opacity) and its menu, and a status bar. It follows every change of the model (the window of the project refreshes
it), is listed in «Window» under its project and closes with it. The section and the designers stay in the window of
the project, where their drawing commands live.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QMainWindow, QStackedWidget, QStatusBar

from ogr_ui.i18n import tr

from ogr_infrablock.gui.app_icon import app_icon

#: the views of a window of views (decision 4)
VIEWS = ("stereonet", "wedges3d", "multi", "ends", "front_perspective")


class ViewWindow(QMainWindow):
    """A window of views of the project of ``main`` (the main window, which it reads through)."""

    def __init__(self, main, key: str = "wedges3d") -> None:
        super().__init__(main)
        from ogr_infrablock.gui.view3d_pages import ViewState

        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowIcon(app_icon())  # spec 001, decision 73
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.main = main
        self.view_state = ViewState()
        self.contour_note = ""
        self.pages: dict = {}
        self.current_view = key
        self.setStatusBar(QStatusBar())
        self.selector = QComboBox()
        self.selector.setObjectName("view_window_selector")
        from ogr_infrablock.gui.views_window import VIEWS as ALL

        texts = {k: text for k, text, _action in ALL}
        for view in VIEWS:
            self.selector.addItem(tr(texts[view]), view)
        self.selector.activated.connect(lambda index: self.set_view(self.selector.itemData(index)))
        bar = self.addToolBar(tr("Views"))
        bar.setObjectName("view_window_toolbar")
        bar.setMovable(False)
        bar.addWidget(self.selector)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.resize(900, 640)
        self.set_view(key)

    # what the pages read: the project of the main window; the visibility, the separation and the contours are
    # this window's own
    @property
    def document(self):
        return self.main.document

    @property
    def app(self):
        return self.main.app

    @property
    def project_id(self):
        return self.main.project_id

    def scene(self):
        return self.main.scene()

    def display(self):
        return self.main.display()

    def units(self):
        return self.main.units()

    def wedge_fields(self):
        return self.main.wedge_fields()

    def wedges_result(self):
        return self.main.wedges_result()

    def wedge_tip(self, wedge) -> str:
        return self.main.wedge_tip(wedge)

    def contour_layers(self, scene) -> list:
        from ogr_infrablock.gui.contours import contour_layers

        return contour_layers(self, scene)

    def run(self, name: str, **arguments):
        return self.main.run(name, **arguments)

    def changed(self) -> None:
        self.main.changed()

    def watch_view(self, widget) -> None:
        """The controls of OGR-CoreBlock under the view move the separation and hide wedges: this window keeps them,
        so that a refresh does not take them back."""

        widget.options_changed.connect(lambda options: self._options(widget, options))

    def _options(self, widget, options) -> None:
        state = self.view_state
        state.separation = options.separation
        hidden = {k for k in options.hidden if k.startswith("w")}
        if hidden:
            from ogr_infrablock.gui.view3d_pages import number_of

            state.chosen = {w.number for w in self.scene().wedges if w.drawable} - {number_of(k) for k in hidden}
            state.wedges = "chosen"
        elif state.wedges == "chosen":
            state.wedges = "all"

    # -------------------------------------------------------- the views

    def set_view(self, key: str) -> bool:
        reason = self.main.view_reasons().get(key, "")
        if reason:
            self.statusBar().showMessage(reason, 8000)
            self._show_selector()
            return False
        if key not in self.pages:
            from ogr_infrablock.gui.views_window import make_page

            self.pages[key] = make_page(self, key, controls=True)
            self.stack.addWidget(self.pages[key])
        self.current_view = key
        self.stack.setCurrentWidget(self.pages[key])
        self.refresh()
        return True

    def _show_selector(self) -> None:
        reasons = self.main.view_reasons()
        model = self.selector.model()
        for index, key in enumerate(VIEWS):
            item = model.item(index)
            item.setEnabled(not reasons.get(key))
            item.setToolTip(reasons.get(key, ""))
        self.selector.blockSignals(True)
        self.selector.setCurrentIndex(VIEWS.index(self.current_view))
        self.selector.blockSignals(False)

    def title(self) -> str:
        from ogr_infrablock.gui.views_window import VIEWS as ALL

        texts = {k: text for k, text, _action in ALL}
        return tr("{project} — {view}").format(project=self.main.project_name(), view=tr(texts[self.current_view]))

    def refresh(self) -> None:
        """After every change of the model (the window of the project calls it)."""

        if self.main.view_reasons().get(self.current_view):
            self.set_view("wedges3d")
            return
        self.setWindowTitle(self.title())
        self._show_selector()
        page = self.pages.get(self.current_view)
        if page is not None:
            page.refresh()

    def current_page(self):
        return self.pages.get(self.current_view)
