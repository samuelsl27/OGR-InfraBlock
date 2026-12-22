# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The theme of the program in one place (spec 001, decisions 55, 60 and 61; Revision 01, R01-28).

OGR-GUI gives the themes (``ogr_ui.themes``): palette, sheet, the colours by role, the colour scheme of the theme told
to Qt by ``apply_theme`` (0.2.6, with OGR-CoreBlock ``v0.1.24``: decision 60) and, since 0.2.7 (with ``v0.1.25``:
decision 61), what R01-28 asked of it and this module kept as a local copy until then: the style of the suite
(``install_style``), which draws the arrows of a numeric field and the chosen row of a list, and the mark of the active
tab in its sheets. The program puts that style at start (``gui/app.apply_saved_look``); :func:`apply` and
:func:`forget_scheme` are OGR-GUI's.

The colour a datum of colour is drawn with is in ``gui/wedge_colours.shown_colour``.
"""

from __future__ import annotations

from ogr_ui import themes


def forget_scheme(qapp) -> None:
    """Give the colour scheme back to the system (the tests, rule 5): OGR-GUI's ``forget_color_scheme``."""

    themes.forget_color_scheme(qapp)


def apply(qapp, name: str) -> None:
    """Apply the theme ``name`` to the application: OGR-GUI's ``apply_theme``, which tells Qt the colour scheme of the
    theme before its palette (OGR-GUI 0.2.6, its spec 013; spec 001, decision 60)."""

    themes.apply_theme(qapp, name)


__all__ = ["apply", "forget_scheme"]
