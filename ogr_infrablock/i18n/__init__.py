# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of OGR InfraBlock (spec 001, RF-3, RF-33; rule 2).

The key of every text is its English (``ogr_ui.i18n``: English is the reference). The dictionaries
are split by where the texts are used: the messages of the core (``es_messages``), the window
(``es_window``), the project and its settings (``es_project``) and the section of the excavation
(``es_section``, spec 002), the axis and the mode of analysis (``es_excavation``, spec 003), the joints
(``es_joints``, spec 004), the wedges (``es_wedges``, spec 005), the surfaces and planes that bound
them (``es_boundaries``, spec 006), the water in the joints (``es_water``, spec 007), the field stress
(``es_stress``, spec 008), the support (``es_support``, spec 009), the scaling and the filters (``es_scaling``,
spec 010), the views (``es_views``, spec 011), the probabilistic analysis (``es_probabilistic``,
spec 012), the orientation of the tunnel (``es_orientation``, spec 013) and the report and the exports
(``es_report``, spec 014), and the API, the batch calculation and the automation (``es_automation``, spec 015).
:func:`install` gives them to
``ogr_ui.i18n`` at start; a key OGR-GUI already translates keeps OGR-GUI's translation (the list of
keys it would change must be empty: a test says so).
"""

from __future__ import annotations

from typing import Callable

from ogr_infrablock.i18n.es_automation import ES as _AUTOMATION
from ogr_infrablock.i18n.es_boundaries import ES as _BOUNDARIES
from ogr_infrablock.i18n.es_excavation import ES as _EXCAVATION
from ogr_infrablock.i18n.es_joints import ES as _JOINTS
from ogr_infrablock.i18n.es_messages import ES as _MESSAGES
from ogr_infrablock.i18n.es_orientation import ES as _ORIENTATION
from ogr_infrablock.i18n.es_probabilistic import ES as _PROBABILISTIC
from ogr_infrablock.i18n.es_project import ES as _PROJECT
from ogr_infrablock.i18n.es_report import ES as _REPORT
from ogr_infrablock.i18n.es_scaling import ES as _SCALING
from ogr_infrablock.i18n.es_section import ES as _SECTION
from ogr_infrablock.i18n.es_stress import ES as _STRESS
from ogr_infrablock.i18n.es_support import ES as _SUPPORT
from ogr_infrablock.i18n.es_views import ES as _VIEWS
from ogr_infrablock.i18n.es_water import ES as _WATER
from ogr_infrablock.i18n.es_wedges import ES as _WEDGES
from ogr_infrablock.i18n.es_window import ES as _WINDOW


def spanish() -> dict[str, str]:
    """Every Spanish text of the program, by its English key."""

    return {**_MESSAGES, **_WINDOW, **_PROJECT, **_SECTION, **_EXCAVATION, **_JOINTS, **_WEDGES, **_BOUNDARIES,
            **_WATER, **_STRESS, **_SUPPORT, **_SCALING, **_VIEWS, **_PROBABILISTIC, **_ORIENTATION, **_REPORT,
            **_AUTOMATION}


#: spec 015, decision 8: the languages the API can answer in
LANGUAGES = ("en", "es")


def words(language: str = "en") -> Callable[[str], str]:
    """Spec 015, RF-7 (decision 8): a translator of the texts of the program to ``language`` without Qt, for the API's
    fronts (the Python client and the MCP server): English as it is; Spanish by these dictionaries (a text without
    its Spanish stays English)."""

    if language == "en":
        return _english
    if language == "es":
        table = spanish()
        return lambda text: table.get(text, text)
    raise ValueError(f"no language «{language}»: {', '.join(LANGUAGES)}")


def _english(text: str) -> str:
    return text


def install() -> list[str]:
    """Register the Spanish with ``ogr_ui.i18n``; the keys of OGR-GUI it would change (none)."""

    from ogr_ui.i18n import add_translations, package_translations

    package = package_translations("es")
    changed = sorted(k for k, v in spanish().items() if k in package and package[k] != v)
    add_translations("es", {k: v for k, v in spanish().items() if k not in package})
    return changed
