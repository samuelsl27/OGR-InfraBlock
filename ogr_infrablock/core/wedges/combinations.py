# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The combination analyzer (spec 005, RF-26 to RF-32, from the old RF-16 to RF-26 of spec 004; plan, «Analizador
en el núcleo»).

With more than three joints, the wedges of every combination of three (spec 004, ``all_combinations``), each
computed by the same function as the combination of the model (``compute_wedges`` of a project whose
combination is that one, the rest of the model the same), so a row is exactly what choosing that combination
would give. Sorting, filtering and the worst combination are pure functions of the rows. The list is not kept
with the project (decision 3): the window keeps it while the project is open, with the fingerprint of the
model it was computed for.

Units: forces in kN, pressures in kPa, lengths in m, volumes in m³.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable, Iterable

from ogr_coreblock.mechanics import FailureMode

from ogr_infrablock.core.joints.combinations import all_combinations
from ogr_infrablock.core.project.compute import CalculationCancelled
from ogr_infrablock.core.wedges.compute import MODE_KEYS, compute_wedges

#: RF-29: what the list can be sorted by, in the order of the dialog
SORT_KEYS = ("required_pressure", "fs", "weight", "volume", "apex_height")
#: RF-29: the filters that are not a wedge name
FILTERS = ("all", "perimeter", "end")


@dataclass(frozen=True)
class Row:
    """A wedge of a combination (RF-28): the combination (joint numbers in the order of their roles), the
    wedge's number, name and kind, its factor of safety (``math.inf`` when stable), required pressure (NaN
    when no pressure reaches the design), weight, volume, apex height, mode (a key of ``MODE_KEYS``) and the
    joints it slides on; ``valid`` False for a wedge below the minimum size."""

    combination: tuple[int, int, int]
    number: int
    name: str
    kind: str
    fs: float
    required_pressure: float
    weight: float
    volume: float
    apex_height: float
    mode: str
    sliding_joints: tuple[int, ...]
    valid: bool

    def data(self) -> dict:
        return {"combination": list(self.combination), "number": self.number, "name": self.name, "kind": self.kind,
                "fs": self.fs, "required_pressure": self.required_pressure, "weight": self.weight,
                "volume": self.volume, "apex_height": self.apex_height, "mode": self.mode,
                "sliding_joints": list(self.sliding_joints), "valid": self.valid}


def analyze(project, cancelled: Callable[[], bool] = lambda: False,
            progress: Callable[[int, int], None] | None = None) -> list[Row]:
    """RF-27: one row per combination and wedge, combinations in lexicographic order and wedges by number.
    ``cancelled()`` true stops it with :class:`CalculationCancelled`; ``progress(done, total)`` after each."""

    joints = project.section("joints")
    combinations = all_combinations(joints.count)
    rows: list[Row] = []
    for done, combination in enumerate(combinations, start=1):
        if cancelled():
            raise CalculationCancelled()
        wedges = compute_wedges(project.with_section("joints", replace(joints, combination=combination)))
        for wedge in wedges.wedges:
            rows.append(Row(tuple(combination), wedge.number, wedge.name, wedge.kind, wedge.fs,
                            wedge.required_pressure, wedge.weight, wedge.volume, wedge.apex_height,
                            MODE_KEYS.get(FailureMode(wedge.mode), "none"), wedge.sliding_joints, wedge.valid))
        if progress is not None:
            progress(done, len(combinations))
    return rows


def _key(row: Row, key: str) -> float:
    """The value a row is sorted by: a pressure that no support reaches is the worst (largest); an
    infinitely stable FS is the largest (RF-16); a wedge that is not valid goes last either way."""

    value = getattr(row, key)
    if math.isnan(value):
        return math.inf
    return value


def sort_rows(rows: Iterable[Row], by: str = "required_pressure", descending: bool = True,
              then_by: str | None = "fs", then_descending: bool = False) -> list[Row]:
    """RF-29: the rows sorted by ``by`` and then by ``then_by``, each ascending or descending; the rows that
    are not valid at the end; ties keep the order of the combinations."""

    if by not in SORT_KEYS or (then_by is not None and then_by not in SORT_KEYS):
        raise ValueError(f"sort by one of {SORT_KEYS}")
    ordered = list(rows)
    if then_by is not None:
        ordered.sort(key=lambda r: _key(r, then_by), reverse=then_descending)
    ordered.sort(key=lambda r: _key(r, by), reverse=descending)
    ordered.sort(key=lambda r: not r.valid)
    return ordered


def filter_rows(rows: Iterable[Row], which: str = "all") -> list[Row]:
    """RF-29: every row, those of the perimeter or of the ends, or those of the wedge named ``which``."""

    if which == "all":
        return list(rows)
    if which in ("perimeter", "end"):
        return [r for r in rows if r.kind == which]
    return [r for r in rows if r.name == which]


#: decision 23: whether the most critical value of each criterion is the largest (RF-29, RF-31)
CRITICAL_LARGEST = {"required_pressure": True, "fs": False, "weight": True, "volume": True, "apex_height": True}


def most_critical(rows: Iterable[Row], by: str = "required_pressure", then_by: str | None = "fs") -> list[Row]:
    """Decision 23: one row per combination, its most critical wedge by ``by`` and, between equal ones, by ``then_by``
    (the largest pressure, weight, volume and height; the least factor of safety), whatever the order the list is
    shown in; one that is not valid only when no wedge of its combination is. Most
    critical combination first."""

    ordered = sort_rows(rows, by, CRITICAL_LARGEST.get(by, True), then_by, CRITICAL_LARGEST.get(then_by, True))
    chosen: dict[tuple[int, int, int], Row] = {}
    for row in ordered:
        chosen.setdefault(row.combination, row)
    return list(chosen.values())


def worst(rows: Iterable[Row]) -> dict[str, Row | None]:
    """RF-31: the valid row of the largest required pressure (one no support reaches first) and that of the
    smallest factor of safety (never an infinitely stable one)."""

    valid = [r for r in rows if r.valid]
    pressing = [r for r in valid if math.isnan(r.required_pressure) or r.required_pressure > 0.0]
    finite = [r for r in valid if math.isfinite(r.fs)]
    return {"max_pressure": max(pressing, key=lambda r: _key(r, "required_pressure"), default=None),
            "min_fs": min(finite, key=lambda r: r.fs, default=None)}
