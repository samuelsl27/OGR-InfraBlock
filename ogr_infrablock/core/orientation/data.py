# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data of the sweep of orientations (spec 013, RF-1, RF-2, RF-4, RF-6, RF-7, RF-15, RF-17; decisions 4 to 8, 11,
12, 15; plan, «Los datos»).

The result of the sweep keeps, for each orientation, combination and wedge number (1 to 10), the code of its mode and
its factor of safety, required pressure, volume, weight, exposed area and apex height (decision 17). Every datum is
computed from them over the wedges of the selection (decision 7):

- the counts: the valid wedges of each mode (sliding on joint 1, 2, 3 of the combination: the roles of spec 004,
  decision 6) and those of a factor of safety below the design one;
- the least factor of safety (infinite when every one is stable) and the largest volume, weight, exposed area, apex
  height and required pressure (decision 5); without a valid wedge they have no value (NaN), nor has the pressure of an
  orientation where some wedge cannot reach the design (decision 8).

With every combination, the plot takes in each orientation the worst value among them (the least for the factor of
safety, the largest for the others and for the data of the user), the best or the mean (decision 11); the analyzer
lists the combinations and orientations of the critical value and the following ones (decision 12).

Units: kPa, kN, m, m², m³; factors of safety without unit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from ogr_infrablock.core.orientation.model import END_NUMBERS, PERIMETER_NUMBERS, UserDatum

#: decision 17: the codes of the modes kept for each wedge
NO_WEDGE, STABLE, FALLING, LIFTING = -1, 0, 1, 2
SLIDING_ONE = {1: 3, 2: 4, 3: 5}  # by the role of the joint in the combination
SLIDING_TWO = {(1, 2): 6, (1, 3): 7, (2, 3): 8}
#: decision 17: the values kept of each wedge besides its mode, in their order
VALUES = ("fs", "pressure", "volume", "weight", "exposed_area", "apex_height")


@dataclass(frozen=True)
class Datum:
    """A datum of RF-1: its key (the name an expression uses), its English text (``{fs}``: the design factor of
    safety), its quantity of OGR-CoreBlock 012 (None without unit), whether it counts wedges and whether its worst value
    is the least."""

    key: str
    text: str
    quantity: str | None
    integer: bool
    worst_is_least: bool = False


#: RF-1: the data, in the order of the reference program's list (decision 4)
DATA: tuple[Datum, ...] = (
    Datum("falling", "Num. Falling Wedges", None, True),
    Datum("sliding_1", "Num. Sliding on Joint 1", None, True),
    Datum("sliding_2", "Num. Sliding on Joint 2", None, True),
    Datum("sliding_3", "Num. Sliding on Joint 3", None, True),
    Datum("sliding_12", "Num. Sliding on Joints 1 and 2", None, True),
    Datum("sliding_13", "Num. Sliding on Joints 1 and 3", None, True),
    Datum("sliding_23", "Num. Sliding on Joints 2 and 3", None, True),
    Datum("lifting", "Num. Lifting Wedges", None, True),
    Datum("below_design", "Num. with FS < {fs}", None, True),
    Datum("min_fs", "Min. Factor of Safety", None, False, worst_is_least=True),
    Datum("volume", "Max. Wedge Volume", "volume", False),
    Datum("weight", "Max. Wedge Weight", "force", False),
    Datum("exposed_area", "Max. Exposed Area", "area", False),
    Datum("apex_height", "Max. Apex Height", "length", False),
    Datum("max_pressure", "Max. Pressure for FS={fs}", "stress", False),
)
DATA_KEYS: tuple[str, ...] = tuple(d.key for d in DATA)
BY_KEY = {d.key: d for d in DATA}
#: RF-16: the datum plotted by default
DEFAULT_DATUM = "max_pressure"
_COUNTS = {"falling": (FALLING,), "lifting": (LIFTING,), "sliding_1": (3,), "sliding_2": (4,), "sliding_3": (5,),
           "sliding_12": (6,), "sliding_13": (7,), "sliding_23": (8,)}
_LARGEST = {"volume": "volume", "weight": "weight", "exposed_area": "exposed_area", "apex_height": "apex_height"}


def mode_code(mode_key: str, roles: Sequence[int]) -> int:
    """Decision 17: the code of a wedge of mode ``mode_key`` (a key of ``MODE_KEYS`` of spec 005) that slides on the
    joints of these roles (1 to 3) of its combination."""

    if mode_key == "falling":
        return FALLING
    if mode_key == "lifting":
        return LIFTING
    if mode_key == "sliding_one" and len(roles) == 1:
        return SLIDING_ONE[roles[0]]
    if mode_key == "sliding_two" and len(roles) == 2:
        return SLIDING_TWO[tuple(sorted(roles))]
    return STABLE


def selection_numbers(selection: str | int) -> tuple[int, ...]:
    """RF-2: the wedge numbers of a selection."""

    if selection == "all":
        return PERIMETER_NUMBERS + END_NUMBERS
    if selection == "perimeter":
        return PERIMETER_NUMBERS
    if selection == "end":
        return END_NUMBERS
    return (int(selection),)


# ------------------------------------------------------------ the arrays of a result

_ARRAYS: list = []  # [(result, arrays)]: the last results read, kept while they are in use


def arrays(result: dict) -> dict[str, np.ndarray]:
    """The arrays of a result of the sweep (T × P × C × 10, and ``failed`` T × P × C), read once per result."""

    for kept, value in _ARRAYS:
        if kept is result:
            return value
    value = {"mode": np.asarray(result["mode"], dtype=int).reshape(_shape(result) + (10,))}
    for key in VALUES:
        value[key] = np.asarray(result[key], dtype=float).reshape(_shape(result) + (10,))
    value["failed"] = np.asarray(result["failed"], dtype=bool).reshape(_shape(result))
    _ARRAYS.insert(0, (result, value))
    del _ARRAYS[2:]
    return value


def _shape(result: dict) -> tuple[int, int, int]:
    return len(result["trends"]), len(result["plunges"]), len(result["combinations"])


# ------------------------------------------------------------ a datum (RF-1, RF-2, RF-17)


def base_values(result: dict, datum: str, selection: str | int) -> np.ndarray:
    """A datum of the program in every orientation and combination (T × P × C) over the wedges of ``selection``."""

    data = arrays(result)
    numbers = [n - 1 for n in selection_numbers(selection)]
    mode = data["mode"][..., numbers]
    valid = mode != NO_WEDGE
    if datum in _COUNTS:
        return np.isin(mode, _COUNTS[datum]).sum(axis=-1).astype(float)
    if datum == "below_design":
        fs = data["fs"][..., numbers]
        return (valid & (fs < float(result["design_fs"]))).sum(axis=-1).astype(float)
    any_valid = valid.any(axis=-1)
    if datum == "min_fs":
        fs = np.where(valid, data["fs"][..., numbers], np.inf)
        out = fs.min(axis=-1)
    elif datum == "max_pressure":
        pressure = data["pressure"][..., numbers]
        unreachable = (valid & np.isnan(pressure)).any(axis=-1)
        out = np.where(valid, np.nan_to_num(pressure, nan=-np.inf), -np.inf).max(axis=-1)
        out[unreachable] = np.nan
    else:
        values = np.where(valid, data[_LARGEST[datum]][..., numbers], -np.inf)
        out = values.max(axis=-1)
    out = np.asarray(out, dtype=float)
    out[~any_valid] = np.nan
    return out


def datum_values(result: dict, datum: str, selection: str | int,
                 user_data: Sequence[UserDatum] = ()) -> tuple[np.ndarray, int]:
    """RF-1, RF-17: a datum of the program or of the user (T × P × C), and how many points of a datum of the user gave
    no real value (decision 15; 0 for the data of the program)."""

    if datum in BY_KEY:
        return base_values(result, datum, selection), 0
    user = next((d for d in user_data if d.name == datum), None)
    if user is None:
        raise KeyError(datum)
    from ogr_infrablock.core.orientation.expression import compile_expression, evaluate

    compiled = compile_expression(user.expression)
    shape = _shape(result)
    trends = np.asarray(result["trends"], dtype=float)[:, None, None]
    plunges = np.asarray(result["plunges"], dtype=float)[None, :, None]
    variables: dict[str, Any] = {"trend": np.broadcast_to(trends, shape), "plunge": np.broadcast_to(plunges, shape)}
    for name in compiled.names:
        if name in BY_KEY:
            variables[name] = base_values(result, name, selection)
    values, bad = evaluate(compiled, variables, shape)
    return np.broadcast_to(values, shape).copy(), bad


def worst_is_least(datum: str) -> bool:
    """Decision 11: whether the worst value of a datum is its least (the factor of safety); a datum of the user's worst
    is its largest."""

    return BY_KEY[datum].worst_is_least if datum in BY_KEY else False


def is_integer(datum: str) -> bool:
    return BY_KEY[datum].integer if datum in BY_KEY else False


# ------------------------------------------------------------ the combinations (RF-4)


def combine(values: np.ndarray, how: str, least_is_worst: bool) -> tuple[np.ndarray, np.ndarray]:
    """Decision 11: per orientation (T × P), the worst, the best or the mean value among the combinations, and the
    combination that gives it (−1 for the mean, or without value)."""

    finite_or_inf = ~np.isnan(values)
    empty = ~finite_or_inf.any(axis=-1)
    if how == "mean":
        with np.errstate(all="ignore"):
            total = np.where(finite_or_inf, values, 0.0).sum(axis=-1)
            count = finite_or_inf.sum(axis=-1)
            out = np.where(count > 0, total / np.maximum(count, 1), np.nan)
        return out, np.full(out.shape, -1, dtype=int)
    least = least_is_worst if how == "worst" else not least_is_worst
    if least:
        which = np.where(finite_or_inf, values, np.inf).argmin(axis=-1)
    else:
        which = np.where(finite_or_inf, values, -np.inf).argmax(axis=-1)
    out = np.take_along_axis(values, which[..., None], axis=-1)[..., 0].astype(float)
    out[empty] = np.nan
    which = np.where(empty, -1, which)
    return out, which


# ------------------------------------------------------------ the critical list (RF-6, RF-7)


def critical_rows(values: np.ndarray, critical: str, following: int = 10) -> tuple[list[tuple], float | None]:
    """Decision 12: the (trend index, plunge index, combination index, value, tie) of every orientation and combination
    with the critical value (the least or the largest), in the order of combination, trend and plunge, then the
    ``following`` ones by value; and the critical value (None when no point has one)."""

    t, p, c = np.nonzero(~np.isnan(values))
    if len(t) == 0:
        return [], None
    found = values[t, p, c]
    target = float(found.min() if critical == "minimum" else found.max())
    if math.isinf(target):
        tie = found == target
    else:
        tie = np.abs(found - target) <= 1e-12 * max(1.0, abs(target))
    order = np.lexsort((p, t, c))  # combination first, then trend, then plunge
    ties = [(int(t[k]), int(p[k]), int(c[k]), float(found[k]), True) for k in order if tie[k]]
    rest = [k for k in order if not tie[k]]
    sign = 1.0 if critical == "minimum" else -1.0
    rest.sort(key=lambda k: sign * found[k])  # stable: ties of value keep combination, trend, plunge
    after = [(int(t[k]), int(p[k]), int(c[k]), float(found[k]), False) for k in rest[:max(0, following)]]
    return ties + after, target
