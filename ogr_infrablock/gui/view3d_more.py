# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Multi Perspective», «End Wedges» and «Front, Perspective» (spec 011, RF-10, RF-11; decisions 16 and 17).

«Multi Perspective»: one perspective of OGR-CoreBlock per wedge drawn (valid or excluded by a filter), in a grid of
up to four columns, with the name and the factor of safety of the wedge over it (a label: the title of the view of
OGR-CoreBlock is cut in a narrow view) and the fields of «Filter Wedge Info» under it; with the cameras linked (by default), turning one turns the others (the direction, not the framing).
«End Wedges»: the same for the two end wedges. «Front, Perspective»: the front and a perspective of every wedge side
by side.
"""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QSplitter, QVBoxLayout, QWidget

from ogr_ui.i18n import tr

from ogr_infrablock.gui.view3d_pages import View3DPage, ViewState, new_view, scene_title, set_camera
from ogr_infrablock.gui.wedge_fields import fs_text, value_text, wedge_title

#: the most columns of «Multi Perspective»
COLUMNS = 4


def wedge_heading(wedge: dict) -> str:
    """RF-10: «Roof [8] — FS 0.000»."""

    return f"{wedge_title(wedge)} — {tr('FS')} {fs_text(wedge['fs'])}"


def wedge_lines(host, wedge: dict) -> str:
    """RF-10: the fields of «Filter Wedge Info» of ``wedge`` (those of one joint each with the joint)."""

    units = host.document.project.units
    lines = []
    for item in host.wedge_fields():
        if item.key == "fs":
            continue
        if item.per_joint:
            values = ", ".join(value_text(wedge, item, units, k) for k in range(3))
            lines.append(f"{tr(item.text)}: {values}")
        else:
            lines.append(f"{tr(item.text)}: {value_text(wedge, item, units)}")
    if not wedge.get("valid"):
        from ogr_infrablock.gui.said import said_of, text_of

        reason = wedge.get("reason")
        if reason:
            lines.append(tr("Not valid: {reason}").format(reason=text_of(said_of(reason))))
    return "\n".join(lines)


class _TilesPage(View3DPage):
    """A page of one perspective per wedge, each with its data under it."""

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__(host, controls)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(2, 2, 2, 2)
        self.grid.setSpacing(4)
        self.numbers: list[int] = []
        self.labels: list[QLabel] = []
        self.tiles: list[QWidget] = []
        self.headings: list[QLabel] = []
        self.empty = QLabel()
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.grid.addWidget(self.empty, 0, 0)
        self._syncing = False

    def state(self) -> ViewState:
        # every wedge is shown in its own view: only the bolts, the separation and the contours of the window count
        state = self.host.view_state
        return replace(state, wedges="all")

    def wanted(self, scene) -> list[int]:
        return [w.number for w in scene.wedges if w.drawable]

    def numbers_of(self, index: int):
        return {self.numbers[index]}

    def title_of(self, index: int, scene) -> str:
        return ""  # the heading of each wedge is over its view, where a narrow view does not cut it

    def refresh(self, force: bool = False) -> None:
        scene = self.host.scene()
        wanted = self.wanted(scene)
        if wanted != self.numbers:
            self._rebuild(wanted)
            force = True
        self.empty.setText(scene_title(self.host, scene) or (tr("No wedge to show") if not wanted else ""))
        self.empty.setVisible(not wanted)
        super().refresh(force)
        for number, label, heading in zip(self.numbers, self.labels, self.headings):
            wedge = scene.wedge(number)
            label.setText(wedge_lines(self.host, wedge.data) if wedge is not None else "")
            heading.setText(wedge_heading(wedge.data) if wedge is not None else "")

    def _rebuild(self, numbers: list[int]) -> None:
        for tile in self.tiles:
            self.grid.removeWidget(tile)
            tile.setParent(None)
            tile.deleteLater()
        self.views, self.labels, self.tiles, self.headings = [], [], [], []
        self.numbers = list(numbers)
        columns = min(COLUMNS, max(1, len(numbers)))
        for k, _number in enumerate(numbers):
            tile = QWidget()
            box = QVBoxLayout(tile)
            box.setContentsMargins(0, 0, 0, 0)
            box.setSpacing(2)
            widget = new_view(self.host, "single", "perspective", controls=self.controls)
            heading = QLabel()
            heading.setObjectName("wedge_heading")
            font = heading.font()
            font.setBold(True)
            heading.setFont(font)
            heading.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            label = QLabel()
            label.setObjectName("wedge_data")
            label.setWordWrap(True)
            box.addWidget(heading, 0)
            box.addWidget(widget, 1)
            box.addWidget(label, 0)
            self.headings.append(heading)
            self.grid.addWidget(tile, k // columns, k % columns)
            widget.canvas.view_changed.connect(lambda w=widget: self._turned(w))
            self.views.append(widget)
            self.labels.append(label)
            self.tiles.append(tile)

    def _turned(self, source) -> None:
        """RF-10: with the cameras linked, the others look as ``source`` does (decision 16)."""

        if self._syncing or not self.host.view_state.linked:
            return
        camera = source.canvas.camera("single")
        if camera is None:
            return
        self._syncing = True
        try:
            for widget in self.views:
                if widget is source:
                    continue
                own = widget.canvas.camera("single")
                if own is None:
                    continue
                turned = own.copy()
                turned.direction, turned.up = camera.direction.copy(), camera.up.copy()
                turned.view = camera.view
                set_camera(widget.canvas, "single", turned, remember=False)
        finally:
            self._syncing = False


class MultiPage(_TilesPage):
    """RF-10: «Multi Perspective»."""

    key = "multi"


class EndsPage(_TilesPage):
    """RF-11: «End Wedges»: the two end wedges with the excavation."""

    key = "ends"

    def wanted(self, scene) -> list[int]:
        return [w.number for w in scene.wedges if w.drawable and w.kind == "end"]


class FrontPerspectivePage(View3DPage):
    """RF-11: «Front, Perspective»: the front of every wedge beside a perspective (decision 17)."""

    key = "front_perspective"

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__(host, controls)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        front = new_view(host, "single", "front", controls=controls)
        perspective = new_view(host, "single", "perspective", controls=controls)
        splitter.addWidget(front)
        splitter.addWidget(perspective)
        layout.addWidget(splitter)
        self.views = [front, perspective]

    def title_of(self, index: int, scene) -> str:
        return scene_title(self.host, scene) if index == 0 else ""
