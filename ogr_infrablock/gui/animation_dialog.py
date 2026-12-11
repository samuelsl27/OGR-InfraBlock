# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialog «Animation» (spec 011, RF-15; decision 22; the help of the reference program, «Wedge Animation»).

Not modal, over a 3D view: «Move Wedges» starts and stops the wedges going out of the excavation along their
direction of sliding and back (the separation from 0 to 100 % and back), «Rotate» starts and stops the perspective
turning about the vertical; each with its speed (1 to 10). A timer moves them; closed (Escape or «Close»), the wedges
go back to where they were.
"""

from __future__ import annotations

import math

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QPushButton, QSlider, QVBoxLayout

from ogr_ui.i18n import tr

#: the time between two pictures, in ms (about 30 a second)
TICK_MS = 33
#: at speed 1, a whole going out and back takes this many ticks; speed 10 is ten times faster
TICKS_PER_CYCLE = 300
#: at speed 1, the perspective turns this many pixels of the orbit of OGR-CoreBlock a tick
TURN_PER_TICK = 0.5


class AnimationDialog(QDialog):
    """``window`` is the main window (its ``view_state`` and the page in front)."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Animation"))
        self.setModal(False)
        self.separation_before = window.view_state.separation
        self.phase = 0.0
        self.move = QPushButton(tr("Move Wedges"))
        self.move.setCheckable(True)
        self.move.setObjectName("animate_wedges")
        self.rotate = QPushButton(tr("Rotate"))
        self.rotate.setCheckable(True)
        self.rotate.setObjectName("animate_rotation")
        self.move_speed = QSlider(Qt.Orientation.Horizontal)
        self.rotate_speed = QSlider(Qt.Orientation.Horizontal)
        for slider in (self.move_speed, self.rotate_speed):
            slider.setRange(1, 10)
            slider.setValue(3)
        form = QFormLayout()
        form.addRow(self.move, self.move_speed)
        form.addRow(self.rotate, self.rotate_speed)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.timer = QTimer(self)
        self.timer.setInterval(TICK_MS)
        self.timer.timeout.connect(self.tick)
        self.move.toggled.connect(self._running)
        self.rotate.toggled.connect(self._running)

    def _running(self, _on: bool = False) -> None:
        if self.move.isChecked() or self.rotate.isChecked():
            self.timer.start()
        else:
            self.timer.stop()

    def tick(self) -> None:
        """One picture: the wedges a step out or back, the perspective a step round."""

        window = self.window_
        if self.move.isChecked():
            self.phase = (self.phase + self.move_speed.value() / TICKS_PER_CYCLE) % 1.0
            # 0 → 1 → 0 over one cycle, slow at the ends
            window.set_separation(0.5 - 0.5 * math.cos(2.0 * math.pi * self.phase))
        if self.rotate.isChecked():
            from ogr_coreblock.ui.view3d.camera import orbit

            from ogr_infrablock.gui.view3d_pages import perspective_key, set_camera

            page = window.current_page()
            for widget in (page.views if page is not None else []):
                key = perspective_key(widget)
                camera = widget.canvas.camera(key)
                if camera is not None and not camera.parallel:
                    set_camera(widget.canvas, key, orbit(camera, TURN_PER_TICK * self.rotate_speed.value(), 0.0),
                               remember=False)

    def done(self, result: int) -> None:  # noqa: N802 (Qt API)
        """Closed: the timer stops and the wedges go back to where they were."""

        self.timer.stop()
        self.window_.set_separation(self.separation_before)
        super().done(result)
