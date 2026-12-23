# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data of a wedge the window can show, and how each is written (spec 005, RF-10, RF-11, RF-16, RF-22; plan,
«Panel acoplable … y ventana “Wedge Information”»).

The fields are the core's (``core/wedges/fields.py``) and how a value is written the API's (``api/report/fields.py``:
spec 014 writes the report and the exports with the same functions); here they take the language of the interface.
The panel of the wedges and the window «Wedge Information» show the same fields, those the user chose in «Filter
Wedge Info...», a preference of the user (decision 9 of the spec).
"""

from __future__ import annotations

from typing import Callable

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.report import fields as _written
from ogr_infrablock.api.report.fields import (  # noqa: F401 (the names the window has always imported from here)
    CUT_TEXTS,
    DEFAULT_FIELDS,
    DESIGN_TEXTS,
    FIELD_KEYS,
    FIELDS,
    LIMITED_TEXTS,
    OPEN_TEXTS,
    POSITION_TEXTS,
    SCALED_BY_TEXTS,
    STRESS_TEXTS,
    SUPPORT_TEXTS,
    Field,
    chosen,
    field,
    is_scaled,
    wedge_number,
)


def wedge_title(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """«Roof [8]»: its name, translated, and its number; «Roof [8s]» when it is scaled (spec 010, RF-8)."""

    return _written.wedge_title(wedge, words)


def scaled_by_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """Spec 010, RF-8: «Trace length of J3 47/264», «Volume»…, or «Not scaled»."""

    return _written.scaled_by_text(wedge, words)


def design_text(key: str, options, words: Callable[[str], str] = tr) -> str:
    """R01-24, RF-1: whether the field ``key`` is a characteristic or a design value, with a design standard."""

    return _written.design_text(key, options, words)


def field_tip(item: Field, units: str | None = None, options=None) -> str:
    """The tip of a field: its whole name, its unit in ``units`` and, under them, what its name does not say
    (decision 24) and, with a design standard in ``options`` (the part «analysis»), whether it is a characteristic or a
    design value (decision 27)."""

    unit = unit_systems.symbol(item.quantity, units) if item.quantity and units is not None else ""
    name = f"{tr(item.text)} ({unit})" if unit else tr(item.text)
    return "\n".join(t for t in (name, tr(item.tip) if item.tip else "", design_text(item.key, options)) if t)


def fs_text(value: float, words: Callable[[str], str] = tr) -> str:
    """RF-16: «Stable» for an infinitely stable wedge, never a large number; «—» for one that is not valid."""

    return _written.fs_text(value, words)


def value_text(wedge: dict, item: Field, units: str, joint: int | None = None,
               words: Callable[[str], str] = tr) -> str:
    """The value of ``item`` for ``wedge`` (of joint ``joint``, 0 to 2, for a field per joint), in ``units``
    with its unit; «—» where there is none."""

    return _written.value_text(wedge, item, units, joint, words)


def truncated_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """Spec 006, RF-21: what truncates ``wedge``, or "" when nothing does."""

    return _written.truncated_text(wedge, words)


def stress_text(wedge: dict, data: dict | None, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """Spec 008, RF-17, RF-18: the factors of safety of ``wedge`` with and without the field stress."""

    return _written.stress_text(wedge, data, words, cell)


def open_warning_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """Spec 008, RF-26 (B11): that the factor of safety of ``wedge`` with the field stress may be too high."""

    return _written.open_warning_text(wedge, words)


def open_area_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """Spec 008, RF-25: the part of the joints of ``wedge`` that opens in tension, and its warning."""

    return _written.open_area_text(wedge, words)


def support_text(wedge: dict, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """Spec 009, RF-26 (B11): the factors of safety of ``wedge`` with and without its support."""

    return _written.support_text(wedge, words, cell)


def angle_limited_text(wedge: dict, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """Spec 005, change of 2026-12-17 (decision 12, B11): the joints of ``wedge`` whose angle of Barton-Bandis was
    limited."""

    return _written.angle_limited_text(wedge, words, cell)


def position_text(wedge: dict, units: str, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """R01-06, RF-2 (spec 005, decision 20, B11): that the place of ``wedge`` is not unique, and its limits."""

    return _written.position_text(wedge, units, words, cell)


def position_bolts_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """R01-06, RF-3 (B11): that the factor of safety of ``wedge`` depends on where it is (a spot bolt reaches it)."""

    return _written.position_bolts_text(wedge, words)


def rows_of(fields: tuple[Field, ...], numbers=(1, 2, 3),
            words: Callable[[str], str] = tr) -> list[tuple[str, Field, int | None]]:
    """The rows of the table of the wedges: a field, or a field and each joint of the combination."""

    return _written.rows_of(fields, numbers, words)
