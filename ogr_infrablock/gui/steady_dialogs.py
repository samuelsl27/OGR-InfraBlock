# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Dialogs that keep their size and their buttons while their content changes (spec 001, decision 53; Revision 01,
R01-27, RF-3).

A dialog of Qt takes the minimum size of its content as its own, and grows as soon as that minimum passes its size:
the red reason of a bad number under a form (+18 px), the worst combination of the analyzer, the page «Joint
Properties» of «Input Data» measured only once shown (+172 px of width) moved OK under the pointer. Here the content
goes into a scroll area and the minimum size of the dialog is fixed when it is first shown, at what its whole content
asks for then: it opens whole and cannot be made smaller than that; afterwards what appears takes room inside, and
what no longer fits scrolls. The reason of a bad datum and the buttons stay outside, always in view.

A local copy of the piece of OGR SupraBlock (its R01-39, same author and licence) until OGR-GUI gives the scroll area
and the sizing at first show (``ogr_ui.dialog_size``) and OGR-CoreBlock's ``EditorDialog`` uses them (request of
2026-12-19 in ``Promps/``, copied to this program): then this module goes and the dialogs call the common piece in the
same places. Two additions of this program: every page of the tabs of the dialog is shown once before measuring (a
page of the core's editor of joint properties asks for 449 px more once shown), and a dialog may keep the room of one
line for its reason while there is none (``reserve``), so that a first reason of one line brings no scroll bar.
"""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QSize
from PySide6.QtWidgets import QFrame, QScrollArea, QSizePolicy, QTabWidget, QWidget

#: the least an editor of OGR-CoreBlock opens with (its ``EditorDialog``, spec 016)
EDITOR_AT_LEAST = QSize(480, 320)


class SteadyScrollArea(QScrollArea):
    """The content of a dialog, which scrolls instead of growing the dialog.

    Until :meth:`freeze` it asks for its whole content: as wide as its minimum plus the vertical bar, as high as its
    text wrapped at that width, and its full ``sizeHint`` (a plain ``QScrollArea`` caps that at 36 × 24 lines, and
    the dialogs would open smaller and with a bar). After it, it keeps that width as its least, so a wider row scrolls
    sideways instead of moving the buttons to the right, and asks for only a few lines of height.
    """

    #: the least height after :meth:`freeze`, in lines of text
    FLOOR_LINES = 4

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("steady_scroll")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self._frozen: QSize | None = None

    def hold(self, body: QWidget) -> None:
        """Take ``body`` in, with the background of the dialog (``setWidget`` makes it paint its own)."""

        self.setWidget(body)
        body.setAutoFillBackground(False)
        self.viewport().setAutoFillBackground(False)

    def _bar(self) -> int:
        return self.verticalScrollBar().sizeHint().width()

    def need(self) -> QSize:
        """What the content needs to be seen whole: its minimum width, and its height at that width."""

        body = self.widget()
        frame = 2 * self.frameWidth()
        if body is None:
            return QSize(frame, frame)
        # as the scroll area lays its widget out (Qt's qSmartMinSize): a content that cannot shrink takes its hint
        least = body.minimumSizeHint()
        hint, policy = body.sizeHint(), body.sizePolicy()
        shrink = QSizePolicy.PolicyFlag.ShrinkFlag.value
        if not policy.horizontalPolicy().value & shrink:
            least.setWidth(max(least.width(), hint.width()))
        if not policy.verticalPolicy().value & shrink:
            least.setHeight(max(least.height(), hint.height()))
        least = least.expandedTo(body.minimumSize())
        height = least.height()
        layout = body.layout()
        if layout is not None and layout.hasHeightForWidth():
            # a wrapped label asks for more lines the narrower it is: measured at the least width
            height = max(height, layout.totalHeightForWidth(least.width()))
        elif body.hasHeightForWidth():
            height = max(height, body.heightForWidth(least.width()))
        return QSize(least.width() + self._bar() + frame, height + frame)

    def freeze(self) -> None:
        """Keep the least width the content has now and ask for only a few lines of height from now on."""

        floor = self.FLOOR_LINES * self.fontMetrics().lineSpacing() + 2 * self.frameWidth()
        need = self.need()
        self._frozen = QSize(need.width(), min(need.height(), floor))
        self.updateGeometry()

    def frozen(self) -> bool:
        return self._frozen is not None

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        return QSize(self._frozen) if self._frozen is not None else self.need()

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        body = self.widget()
        need = self.need()
        if body is None:
            return need
        hint = body.sizeHint()
        frame = 2 * self.frameWidth()
        return QSize(max(hint.width() + self._bar() + frame, need.width()),
                     max(hint.height() + frame, need.height()))


def _flush() -> None:
    """The layouts pending, done now (a page just shown lays itself out in a posted event)."""

    for _ in range(2):
        QCoreApplication.sendPostedEvents(None, QEvent.Type.LayoutRequest)


def _outer_tabs(root: QWidget) -> list[QTabWidget]:
    """The tab widgets inside ``root`` that are not inside another tab widget of ``root``; ``root`` itself, when it is
    one (the body of «Input Data» is its tab widget)."""

    if isinstance(root, QTabWidget):
        return [root]
    found = []
    for tabs in root.findChildren(QTabWidget):
        parent = tabs.parentWidget()
        while parent is not None and parent is not root and not isinstance(parent, QTabWidget):
            parent = parent.parentWidget()
        if parent is root or parent is None:
            found.append(tabs)
    return found


def show_every_page(root: QWidget) -> None:
    """Show once each page of the tabs inside ``root`` (nested ones too) and put back the current ones, without going
    back to the event loop, so nothing is painted: a page that measures itself only once shown (the chart of the
    core's editor of joint properties) then asks for its true minimum before the dialog is measured. The signals of
    the tab widgets are blocked: their programs do not hear these visits."""

    for tabs in _outer_tabs(root):
        current = tabs.currentIndex()
        blocked = tabs.blockSignals(True)
        try:
            for index in range(tabs.count()):
                tabs.setCurrentIndex(index)
                _flush()
                show_every_page(tabs.widget(index))
            tabs.setCurrentIndex(current)
            _flush()
        finally:
            tabs.blockSignals(blocked)


class _FirstShow(QObject):
    """Sizes its dialog when it is first shown, once its content is polished (before, a hidden row or a chart asks
    for less). A child of the dialog found by name, without a Python reference back to it (as ``ogr_ui``'s
    ``_WrappedHeight``)."""

    NAME = "ogr_infrablock_steady"

    def __init__(self, dialog: QWidget, scroll: SteadyScrollArea, at_least: QSize, reserve: tuple) -> None:
        super().__init__(dialog)
        self.setObjectName(self.NAME)
        self.scroll, self.at_least, self.reserve = scroll, QSize(at_least), tuple(reserve)
        self.done = False
        dialog.installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        if not self.done and event.type() == QEvent.Type.Show and obj is self.parent():
            self.done = True
            # the content lays itself out again once shown (the tabs of «Bolt properties» asked for 120 px more
            # after this event than during it), and so does each page of its tabs: those first, then it is measured
            _flush()
            spacing = max(obj.layout().spacing(), 0)
            extra = sum(label.fontMetrics().lineSpacing() + spacing for label in self.reserve
                        if label.isHidden() or not label.text())
            body = self.scroll.widget()
            if body is not None and _outer_tabs(body):
                # a page measures itself at the width it is shown at (the chart of the core's editor of joint
                # properties): shown at the size the dialog would open with, and again until nothing grows
                for _ in range(3):
                    before = body.minimumSizeHint()
                    obj.resize(_opening(obj, self.at_least, extra)[1])
                    obj.layout().activate()  # the pages get the width they will have, now
                    _flush()
                    show_every_page(body)
                    if body.minimumSizeHint() == before:
                        break
            size_steadily(obj, self.scroll, self.at_least, extra)
        return False


def _opening(dialog: QWidget, at_least: QSize, extra_height: int) -> tuple[QSize, QSize]:
    """(the least size of ``dialog`` with its content whole, the size it opens with), no higher than its screen."""

    layout = dialog.layout()
    # what the content asks for now: a scroll area does not hear its content change, and the layout keeps its sizes
    layout.invalidate()
    layout.activate()
    least = layout.totalMinimumSize()
    if layout.hasHeightForWidth():
        least.setHeight(max(least.height(), layout.totalHeightForWidth(least.width())))
    size = dialog.sizeHint().expandedTo(at_least).expandedTo(least)
    if layout.hasHeightForWidth():
        size.setHeight(max(size.height(), layout.totalHeightForWidth(size.width())))
    size.setHeight(size.height() + extra_height)
    screen = dialog.screen()
    if screen is not None:
        # a content taller than the screen scrolls inside it; the width stays that of the content, as before
        room = screen.availableGeometry().height()
        least.setHeight(min(least.height(), room))
        size = QSize(max(min(size.width(), screen.availableGeometry().width()), least.width()),
                     min(size.height(), room))
    return least, size


def size_steadily(dialog: QWidget, scroll: SteadyScrollArea, at_least: QSize, extra_height: int = 0) -> None:
    """Fix the minimum size of ``dialog`` at what its layout needs with ``scroll`` asking for its whole content, open
    it at the size its content asks for (at least ``at_least``; ``extra_height`` more), both no higher than its
    screen, then freeze ``scroll``."""

    least, size = _opening(dialog, at_least, extra_height)
    scroll.freeze()
    # set by hand, so that the layout no longer changes it when the content does; Qt marks a minimum as set by hand
    # only when its value changes, and the layout has just set this same value: through 0 first
    dialog.setMinimumSize(0, 0)
    dialog.setMinimumSize(least)
    dialog.resize(size)


def hold_buttons(dialog: QWidget, body: QWidget, at_least: QSize = EDITOR_AT_LEAST,
                 reserve=()) -> SteadyScrollArea:
    """Put ``body``, already in the layout of ``dialog``, into a :class:`SteadyScrollArea` in its place (same
    position and stretch), and size ``dialog`` steadily when it is first shown. ``reserve``: a label, or several,
    that may appear later (the reason of a bad datum, a note); the room of one line of each one hidden or empty when
    the dialog opens is added to its opening height (not to its minimum), so its first line takes that room and
    brings no scroll bar."""

    if isinstance(reserve, QWidget):
        reserve = (reserve,)

    scroll = SteadyScrollArea(dialog)
    replaced = dialog.layout().replaceWidget(body, scroll)
    if replaced is None:
        raise ValueError("the body is not in the layout of the dialog")
    del replaced  # the layout item of the body: Qt gives its ownership to the caller
    scroll.hold(body)
    _FirstShow(dialog, scroll, at_least, reserve)
    return scroll


def hold_editor(dialog, at_least: QSize = EDITOR_AT_LEAST):
    """An ``EditorDialog`` of OGR-CoreBlock with its editor held (its reason and its buttons outside); ``dialog.editor``
    is still the editor. Its own sizing by ``open_at_content_size`` is skipped (``_sized``), as OGR SupraBlock's
    subclass does until the core does it (point 2 of the request of 2026-12-19)."""

    reason = getattr(dialog, "reason_label", None)
    dialog.scroll = hold_buttons(dialog, dialog.editor, at_least, () if reason is None else (reason,))
    dialog._sized = True
    return dialog
