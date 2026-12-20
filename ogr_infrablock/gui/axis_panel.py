# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The panel of the axis of the excavation (spec 003, RF-4–RF-6, RF-8; plan, «Panel del eje»).

A dock on the right with the trend and the plunge, always at hand (B3), until spec 011 brings the side
panel. Each arrow is 1°, with Shift 10°, and is applied at once as one step «Tunnel axis»; a value
written is applied when the box is left or with Enter. The trend goes round: it is shown normalised
after it is applied. A plunge out of 0–90° is said in line and not applied; in a vertical shaft the
plunge is grey at 90° with the reason (B6). The panel never edits the project: the window applies
through the API.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDockWidget, QFormLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

#: Shift multiplies the step of the arrows by this (RF-5)
SHIFT_STEP = 10
#: the trend goes round: ten turns either way are accepted, and shown normalised once applied (RF-5)
TURNS = 3600.0


class AngleBox(ValueBox):
    """An angle in degrees whose arrows step 1°, or 10° with Shift (RF-5); ``stepped`` says an arrow
    (of the box, of the keyboard or of the wheel) changed it."""

    stepped = Signal()

    def __init__(self, minimum: float, maximum: float) -> None:
        super().__init__(quantity=Quantity.ANGLE, units=Units(), minimum=minimum, maximum=maximum)
        self.setSingleStep(1.0)
        self._shift: bool | None = None

    # Shift is read from the event that steps (a key, a click on an arrow or the wheel): the modifiers
    # the application keeps can be stale, and a step made from code is always of 1°
    def _with_shift(self, event, handler) -> None:
        self._shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        try:
            handler(event)
        finally:
            self._shift = None

    def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        self._with_shift(event, super().keyPressEvent)

    def wheelEvent(self, event) -> None:  # noqa: N802 (Qt API)
        self._with_shift(event, super().wheelEvent)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        # held while the button is: an arrow held down repeats its step from a timer
        self._shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().mouseReleaseEvent(event)
        self._shift = None

    def stepBy(self, steps: int) -> None:  # noqa: N802 (Qt API)
        super().stepBy(steps * (SHIFT_STEP if self._shift else 1))
        self.stepped.emit()


class AxisPanel(QDockWidget):
    """``window.apply_axis(trend=…)`` or ``(plunge=…)`` puts a change in the project; :meth:`show_axis`
    shows the project's."""

    def __init__(self, window) -> None:
        super().__init__(tr("Tunnel Axis"), window)
        self.setObjectName("axis_panel")
        # shown and hidden from «View» only: a close button would leave the menu out of step
        self.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.window_ = window
        body = QWidget()
        layout = QVBoxLayout(body)
        form = QFormLayout()
        # the trend goes round: any value is accepted and shown normalised once applied
        self.trend = AngleBox(-TURNS, TURNS)
        self.trend.setObjectName("axis_trend")
        self.plunge = AngleBox(0.0, 90.0)
        self.plunge.setObjectName("axis_plunge")
        form.addRow(tr("Trend"), self.trend)
        form.addRow(tr("Plunge"), self.plunge)
        layout.addLayout(form)
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setVisible(False)
        layout.addWidget(self.note)
        self.setWidget(body)
        # decision 56 of spec 011 (R01-07): the panel is as tall as its fields and its note; the column's height
        # left goes to the list of the wedges
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self._shaft = False
        for key, box in (("trend", self.trend), ("plunge", self.plunge)):
            box.stepped.connect(lambda k=key, b=box: self._apply(k, b))
            box.editingFinished.connect(lambda k=key, b=box: self._apply(k, b))
            box.reason_changed.connect(self._show_note)

    def _apply(self, key: str, box: AngleBox) -> None:
        if not self.window_.has_document():
            return  # the window is closing: its project is gone, and the box loses the focus
        if box.invalid_reason():
            self._show_note()
            return
        excavation = self.window_.document.project.section("excavation")
        value = box.internal_value()
        if value != getattr(excavation, key):
            self.window_.apply_axis(**{key: value})

    def show_axis(self, trend: float, plunge: float, shaft: bool) -> None:
        """RF-8: the axis of the project; in a shaft the plunge shows 90° and is grey with its reason."""

        self._shaft = shaft
        self.trend.set_internal(trend)
        self.plunge.set_internal(90.0 if shaft else plunge)
        self.plunge.setEnabled(not shaft)
        self.plunge.setToolTip(self._shaft_text() if shaft else "")
        self._show_note()

    @staticmethod
    def _shaft_text() -> str:
        return tr("Vertical shaft: the plunge is 90°; the trend orients the Y axis of the section")

    def _show_note(self, *_args) -> None:
        reason = self.trend.invalid_reason() or (self.plunge.invalid_reason() if self.plunge.isEnabled() else "")
        if reason:
            self.note.setText(reason)
            self.note.setStyleSheet(f"color: {theme_color('error')};")
        elif self._shaft:
            self.note.setText(self._shaft_text())
            self.note.setStyleSheet("")
        else:
            self.note.setText("")
        self.note.setVisible(bool(self.note.text()))
        self._fit()

    def _fit(self) -> None:
        """Decision 56 of spec 011: the most height of the panel is that of its content at its width."""

        body = self.widget()
        layout = body.layout()
        need = layout.totalHeightForWidth(body.width()) if layout.hasHeightForWidth() else layout.sizeHint().height()
        body.setMaximumHeight(max(need, layout.minimumSize().height()))

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().resizeEvent(event)
        self._fit()
