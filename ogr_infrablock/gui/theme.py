# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The theme of the program in one place (spec 001, decision 55; Revision 01, R01-28).

OGR-GUI gives the themes (``ogr_ui.themes``: palette, sheet, the colours by role). Four things of the look are
missing there and are asked of it (blanda, ``Promps/2026_12_21_infrablock_pide_ogr_gui_flechas_pestana_y_fila_elegida.md``);
until they come, this module is a local copy, to be removed then:

- **the arrows of a numeric field** (RF-1). The sheet of OGR-GUI gives a box and a fill to ``QSpinBox`` and
  ``QDoubleSpinBox`` and says nothing of their buttons, so Qt draws the box by the sheet and asks the style beneath
  for the arrows (``PE_IndicatorSpinUp``/``Down``): ``windows11``, the style of a usual Windows 11, does not draw them
  that way and ``Fusion`` leaves a dot (0 and 3 pixels at 3:1 in the button, R01-28). :class:`ProgramStyle`, a proxy
  of the platform's style, draws them: a triangle in the colour of the text, grey when the field cannot go that way;
- **the chosen row of a list** (RF-3). With ``windows11`` the background of a chosen row is the style's, a grey almost
  as the list's (1.03 in dark, 1.09 in light; its accent pill, 2.50 in dark with the scheme of a light system), not the
  selection colour of the sheet. :class:`ProgramStyle` fills it with the selection colour of the theme and marks it
  with a bar of 3 px at its left (6.77 and 5.06 against the list), whether the style beneath asks for the panel of the
  row (``PE_PanelItemViewItem``) or paints the whole row itself (``CE_ItemViewItem``, «windows11» on Windows);
- **the active tab** (RF-3): only its background changed (1.24 and 1.27 against the next tab). :func:`window_sheet`
  gives it a line of 2 px at its top, of 4.70 and 3.98 against the next tab, without changing its height. It is the
  sheet of each window of the program, not of the application: ``ogr_ui.themes.current_theme`` tells the theme by
  comparing the sheet of the application with its own;
- **the colour scheme of the theme** (RF-3: the box of an unchecked check box, 1.34 in dark). OGR-GUI 0.2.6 does it
  (its spec 013); it reaches this program with OGR-CoreBlock ``v0.1.22`` or later, not pinned yet. :func:`apply` tells
  the scheme only while ``ogr_ui.themes`` does not (it has no ``forget_color_scheme``), so the copy turns itself off
  when the pin goes up.

The labels of the status bar that are off are in ``gui/status_bar.py``; the colour a datum of colour is drawn with,
in ``gui/wedge_colours.shown_colour``.
"""

from __future__ import annotations

from ogr_ui import themes
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter, QPalette, QPolygonF
from PySide6.QtWidgets import QProxyStyle, QStyle, QStyleOptionViewItem

#: the mark of the active tab and of the chosen row, by theme: 3:1 or more against the next tab and the list
MARK = {"light": "#2f6fbf", "dark": "#8aa8d8"}
ROW_MARK = {"light": "#2f6fbf", "dark": "#9ab6d6"}
#: the width of the bar of a chosen row, px
ROW_BAR = 3

_SPIN = (QStyle.PrimitiveElement.PE_IndicatorSpinUp, QStyle.PrimitiveElement.PE_IndicatorSpinDown,
         QStyle.PrimitiveElement.PE_IndicatorSpinPlus, QStyle.PrimitiveElement.PE_IndicatorSpinMinus)
_FIRST = (QStyleOptionViewItem.ViewItemPosition.Invalid, QStyleOptionViewItem.ViewItemPosition.Beginning,
          QStyleOptionViewItem.ViewItemPosition.OnlyOne)


class ProgramStyle(QProxyStyle):
    """The platform's style with the arrows of the numeric fields and the chosen row of a list drawn here (RF-1,
    RF-3); everything else, as the style beneath."""

    def drawPrimitive(self, element, option, painter, widget=None) -> None:  # noqa: N802 (Qt API)
        if element in _SPIN:
            self._arrow(element, option, painter)
            return
        if (element == QStyle.PrimitiveElement.PE_PanelItemViewItem
                and option.state & QStyle.StateFlag.State_Selected):
            self._chosen_row(option, painter)
            return
        super().drawPrimitive(element, option, painter, widget)

    def drawControl(self, element, option, painter, widget=None) -> None:  # noqa: N802 (Qt API)
        # «windows11» on Windows paints the chosen row of a view itself, inside this control, without asking for
        # ``PE_PanelItemViewItem``: the row is painted here and the style paints the rest as for a row not chosen,
        # with the text in the colour of a chosen one
        if (element == QStyle.ControlElement.CE_ItemViewItem
                and option.state & QStyle.StateFlag.State_Selected):
            self._chosen_row(option, painter)
            plain = QStyleOptionViewItem(option)
            plain.state &= ~QStyle.StateFlag.State_Selected
            for group in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive):
                plain.palette.setColor(group, QPalette.ColorRole.Text,
                                       option.palette.color(group, QPalette.ColorRole.HighlightedText))
            super().drawControl(element, plain, painter, widget)
            return
        super().drawControl(element, option, painter, widget)

    @staticmethod
    def _arrow(element, option, painter) -> None:
        # as large as the button lets: «windows11» puts its two buttons side by side (12 × 20 px), the others one
        # over the other (20 × 13, 14 × 11)
        rect = option.rect
        half = max(3.0, min(rect.width() * 0.36, rect.height() * 0.32))
        height = 1.1 * half
        cx, cy = rect.x() + rect.width() / 2.0, rect.y() + rect.height() / 2.0
        up = element in (QStyle.PrimitiveElement.PE_IndicatorSpinUp, QStyle.PrimitiveElement.PE_IndicatorSpinPlus)
        tip, base = (cy - height / 2.0, cy + height / 2.0) if up else (cy + height / 2.0, cy - height / 2.0)
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        group = QPalette.ColorGroup.Normal if enabled else QPalette.ColorGroup.Disabled
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(option.palette.color(group, QPalette.ColorRole.Text))
        painter.drawPolygon(QPolygonF([QPointF(cx - half, base), QPointF(cx + half, base), QPointF(cx, tip)]))
        painter.restore()

    @staticmethod
    def _chosen_row(option, painter) -> None:
        painter.save()
        painter.fillRect(option.rect, option.palette.color(QPalette.ColorRole.Highlight))
        if option.viewItemPosition in _FIRST:  # one bar per row of a table, in its first cell
            rect = option.rect
            painter.fillRect(rect.x(), rect.y(), ROW_BAR, rect.height(),
                             _colour(ROW_MARK[themes.current_theme()]))
        painter.restore()


def _colour(hexa: str):
    from PySide6.QtGui import QColor

    return QColor(hexa)


def install_style(qapp) -> None:
    """Put :class:`ProgramStyle` over the style the application has, once (at start: ``apply_saved_look``)."""

    # with a sheet, ``qapp.style()`` is the sheet's style over this one: a property says it is there
    if installed(qapp):
        return
    qapp.setStyle(ProgramStyle(platform_style(qapp)))
    qapp.setProperty(_INSTALLED, True)


_INSTALLED = "ogr_infrablock_program_style"


def installed(qapp) -> bool:
    return bool(qapp.property(_INSTALLED))


def remove_style(qapp) -> None:
    """The platform's style again, without :class:`ProgramStyle` (the tests, rule 5)."""

    if installed(qapp):
        qapp.setStyle(platform_style(qapp))
        qapp.setProperty(_INSTALLED, False)


def platform_style(qapp):
    """A new instance of the style the application has, or of the platform's when a sheet hides it (the style of a
    sheet has no name)."""

    from PySide6.QtWidgets import QStyleFactory

    name = qapp.style().name()
    if not name:
        keys = [key.lower() for key in QStyleFactory.keys()]
        name = next((k for k in ("windows11", "windowsvista") if k in keys), "fusion")
    return QStyleFactory.create(name)


def window_sheet(name: str | None = None) -> str:
    """The sheet of a window of the program: the mark of the active tab (a line of 2 px at its top; the padding of
    OGR-GUI's tab, 5 px, loses 1 so that its height does not change)."""

    name = name if name in MARK else themes.current_theme()
    return ("QTabBar::tab:selected { border-top: 2px solid %s; padding-top: 4px; }" % MARK[name])


def _scheme_is_ours() -> bool:
    """Whether this copy still has to tell the colour scheme: OGR-GUI 0.2.6 does it in ``apply_theme``."""

    return not hasattr(themes, "forget_color_scheme")


def _tell_scheme(qapp, name: str) -> None:
    # copy of OGR-GUI 0.2.6 (spec 013, ``_tell_scheme``): before the palette, so that the palette kept the first time
    # as the light one is the light one also on a dark system
    tell = getattr(qapp.styleHints(), "setColorScheme", None)
    if tell is not None:
        tell(Qt.ColorScheme.Dark if name == "dark" else Qt.ColorScheme.Light)


def forget_scheme(qapp) -> None:
    """Give the colour scheme back to the system (the tests, rule 5)."""

    forget = getattr(themes, "forget_color_scheme", None)
    if forget is not None:
        forget(qapp)
        return
    unset = getattr(qapp.styleHints(), "unsetColorScheme", None)
    if unset is not None:
        unset()


def apply(qapp, name: str) -> None:
    """Apply the theme ``name`` to the application: the scheme (while OGR-GUI does not), then OGR-GUI's theme."""

    if _scheme_is_ours():
        _tell_scheme(qapp, name if name in themes.THEMES else "light")
    themes.apply_theme(qapp, name)


__all__ = ["ProgramStyle", "install_style", "window_sheet", "apply", "forget_scheme", "MARK", "ROW_MARK"]
