# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The frontier of the units (spec 001, RF-25; OGR-CoreBlock 012).

The project keeps internal values (m, kN, kPa, kN/m³, degrees) and the key of a unit system. Here,
and only here and in the window, a value is written in that system with the symbol of its unit; the
calculation layer never converts (decision 41). The decimals are those of each unit (decision 54): the
defaults of OGR-CoreBlock 012 in kPa, more where a unit is larger than the internal one, so that every
system shows what kPa shows (spec 011, decision 37: there is no option of decimals).
"""

from __future__ import annotations

import dataclasses
import functools
import math

from ogr_coreblock.units import DEFAULT_DECIMALS, DEFAULT_SYSTEM, Decimals, Quantity, UnitSystem, to_internal
from ogr_coreblock.units.systems import QUANTITIES

#: the keys a project file may name, in the order of the dialog of the reference programs
UNIT_KEYS: tuple[str, ...] = tuple(system.key for system in UnitSystem)
DEFAULT_UNITS: str = DEFAULT_SYSTEM.key
#: the quantities the Units page lists, with their English names (texts of the interface); the
#: others have the unit of one of these or none
LISTED: dict[Quantity, str] = {
    Quantity.LENGTH: "Length",
    Quantity.FORCE: "Force",
    Quantity.FORCE_PER_LENGTH: "Force per length",
    Quantity.STRESS: "Stress",
    Quantity.UNIT_WEIGHT: "Unit weight",
    Quantity.AREA: "Area",
    Quantity.VOLUME: "Volume",
}


def system(key: str) -> UnitSystem:
    for candidate in UnitSystem:
        if candidate.key == key:
            return candidate
    raise KeyError(f"no unit system «{key}»")


def quantity(name: str | Quantity) -> Quantity:
    return name if isinstance(name, Quantity) else Quantity[name.upper()]


@functools.lru_cache(maxsize=None)
def decimals_of(units: str) -> Decimals:
    """Spec 001, decision 54 (Revisión 01, R01-05): the decimals each quantity is written with in the system ``units``.

    For each quantity, d = max(d0, ceil(d0 + log10 f)), with d0 the default of OGR-CoreBlock 012 and f one unit of the
    system in the internal unit (1000 kPa per MPa): one step of the last decimal shown is never larger than one of
    the internal unit with its default (0.01 kPa, 0.01 kN…), so a pressure of 1 kPa shows three significant figures in
    every system. MPa and MN get 5, tonnes 3, tons/ft² and ksf 4; kPa and the units smaller than the internal one
    (psf, lbs) keep the defaults. Fixed for a unit, not for a value: the columns of a table stay aligned. The factors
    are the exact ones of the core (NIST SP 811, appendix B)."""

    chosen = system(units)
    places = {}
    for item in Quantity:
        default = DEFAULT_DECIMALS.of(item)
        factor = float(to_internal(1.0, item, chosen))
        # the epsilon keeps an exact power of ten (1000 kPa per MPa) from rounding up once more
        places[QUANTITIES[item].key] = max(default, math.ceil(default + math.log10(factor) - 1e-9))
    return dataclasses.replace(DEFAULT_DECIMALS, **places)


def write(value: float, quantity_name: str | Quantity, units: str, decimals=None) -> str:
    """An internal ``value`` written in the system ``units`` with its unit («49.21 ft»), with the decimals of that unit
    (:func:`decimals_of`) unless ``decimals`` are given."""

    places = decimals_of(units) if decimals is None else decimals
    return system(units).format(value, quantity(quantity_name), places)


def label(units: str) -> str:
    """The English name of a system («Metric, stress as kPa»), which the window translates."""

    return system(units).label


def unit_list(units: str) -> list[tuple[str, str]]:
    """(English name of the quantity, symbol) of each listed quantity: what the Units page shows
    under the choice of system."""

    chosen = system(units)
    return [(name, chosen.symbol(q)) for q, name in LISTED.items()]


def symbol(quantity_name: str | Quantity, units: str) -> str:
    """The symbol of the unit of ``quantity_name`` in the system ``units`` («kN», «°», "" without unit)."""

    return system(units).symbol(quantity(quantity_name))


def number(value: float, quantity_name: str | Quantity, units: str, decimals=None) -> str:
    """An internal ``value`` written as :func:`write` writes it, without its unit (spec 014, decision 3: a cell of a
    CSV whose unit is in the header): «49.21», «∞», «—»."""

    text = write(value, quantity_name, units, decimals)
    unit = symbol(quantity_name, units)
    if unit and text.endswith(unit):
        text = text[: -len(unit)].rstrip()
    return text


def to_units(value: float, quantity_name: str | Quantity | None, units: str) -> float:
    """Spec 015, decision 25: an internal ``value`` in the system ``units`` (a value without quantity as it is)."""

    if quantity_name is None:
        return float(value)
    from ogr_coreblock.units import from_internal

    return float(from_internal(value, quantity(quantity_name), system(units)))


def from_units(value: float, quantity_name: str | Quantity | None, units: str) -> float:
    """Spec 015, decision 25: a ``value`` in the system ``units`` in internal units."""

    if quantity_name is None:
        return float(value)
    from ogr_coreblock.units import to_internal

    return float(to_internal(value, quantity(quantity_name), system(units)))
