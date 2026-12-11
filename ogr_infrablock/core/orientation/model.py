# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The part ``orientation`` of the project model (spec 013, RF-3, RF-4, RF-17, RF-18; decisions 9 to 11, 14, 15, 28;
plan, «La parte orientation»).

One set of settings for the analyzer of orientations and for the plot of the axis, as the reference program keeps one
block of them in its file (decision 9)::

    {"axis": "trend_plunge",
     "trend": {"minimum": 0.0, "maximum": 360.0, "intervals": 36},
     "plunge": {"minimum": 0.0, "maximum": 90.0, "intervals": 9},
     "wedges": "all", "all_combinations": false, "combine": "worst",
     "user_data": [{"name": "Support index", "expression": "max_pressure * exposed_area"}],
     "trace": [{"trend": 40.0, "plunge": 8.0, "label": "Ramp 1"}]}

``axis``: the sweep varies trend and plunge, only the trend (with the plunge of the axis of the model) or only the
plunge (with its trend; decision 10). ``wedges``: «all», «perimeter», «end» or the number of a wedge, 1 to 10
(decision 7). ``combine``: with every combination, how the plot takes the value of an orientation among them («worst»,
«best» or «mean»: decision 11). ``user_data``: data of the user, a name and an expression (decision 15); ``trace``: the
orientations of a real alignment drawn over the plot (decision 14).

It is out of the fingerprint of the model (no wedge depends on it): the sweep has its own (decision 16). Angles in
degrees; a bad value is refused by its path.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project.sections import expect_bool, expect_choice, expect_number, expect_object, \
    expect_text

#: RF-3: the kinds of sweep, in the order of the dialog
AXES = ("trend_plunge", "trend", "plunge")
#: decision 7: the selections that are not a wedge number; the wedge numbers (8 perimeter wedges and 2 end wedges)
SELECTIONS = ("all", "perimeter", "end")
WEDGE_NUMBERS = tuple(range(1, 11))
PERIMETER_NUMBERS = tuple(range(1, 9))
END_NUMBERS = (9, 10)
#: decision 11: how the plot takes the value of an orientation among the combinations
COMBINE = ("worst", "best", "mean")
#: RF-3: the most intervals of a range
MAX_INTERVALS = 360


def _at(path: str, key: str) -> str:
    return path + "." + key


@dataclass(frozen=True)
class Range:
    """RF-3: from ``minimum`` to ``maximum`` (degrees) in ``intervals`` intervals: intervals + 1 angles."""

    minimum: float
    maximum: float
    intervals: int

    def angles(self) -> tuple[float, ...]:
        step = (self.maximum - self.minimum) / self.intervals
        return tuple(self.minimum + k * step for k in range(self.intervals)) + (self.maximum,)


@dataclass(frozen=True)
class UserDatum:
    """RF-17: a datum of the user, its ``name`` and its ``expression`` of the data of RF-1 (decision 15)."""

    name: str
    expression: str


@dataclass(frozen=True)
class TracePoint:
    """RF-18: an orientation of a real alignment and its label."""

    trend: float
    plunge: float
    label: str = ""


@dataclass(frozen=True)
class Orientation:
    """The settings of the sweep and of the plot (see the module)."""

    axis: str = "trend_plunge"
    trend: Range = field(default_factory=lambda: Range(0.0, 360.0, 36))
    plunge: Range = field(default_factory=lambda: Range(0.0, 90.0, 9))
    wedges: str | int = "all"
    all_combinations: bool = False
    combine: str = "worst"
    user_data: tuple[UserDatum, ...] = ()
    trace: tuple[TracePoint, ...] = ()

    def user_datum(self, name: str) -> UserDatum | None:
        return next((d for d in self.user_data if d.name == name), None)


def _whole(data: Any, path: str, low: int, high: int) -> int:
    value = expect_number(data, path)
    if value != int(value) or not low <= value <= high:
        raise FieldError("orientation.whole", path, minimum=str(low), maximum=str(high))
    return int(value)


def read_range(data: Any, path: str, low: float, high: float, span: float) -> Range:
    """A range of angles between ``low`` and ``high`` whose maximum is above its minimum by ``span`` at most."""

    data = expect_object(data, path, ("minimum", "maximum", "intervals"))
    minimum = expect_number(data["minimum"], _at(path, "minimum"))
    maximum = expect_number(data["maximum"], _at(path, "maximum"))
    for key, value in (("minimum", minimum), ("maximum", maximum)):
        if not low <= value <= high:
            raise FieldError("orientation.angle", _at(path, key), minimum=f"{low:g}", maximum=f"{high:g}")
    if not maximum > minimum:
        raise FieldError("orientation.empty_range", _at(path, "maximum"), minimum=f"{minimum:g}")
    if maximum - minimum > span + 1e-9:
        raise FieldError("orientation.wide_range", _at(path, "maximum"), span=f"{span:g}")
    intervals = _whole(data["intervals"], _at(path, "intervals"), 1, MAX_INTERVALS)
    return Range(minimum, maximum, intervals)


def read_wedges(data: Any, path: str) -> str | int:
    if isinstance(data, (int, float)) and not isinstance(data, bool):
        return _whole(data, path, WEDGE_NUMBERS[0], WEDGE_NUMBERS[-1])
    return expect_choice(data, path, SELECTIONS)


def read_user_data(data: Any, path: str) -> tuple[UserDatum, ...]:
    """Decision 15: each datum of the user with a name of its own (not a datum of the program, not repeated) and an
    expression the evaluator accepts."""

    from ogr_infrablock.core.orientation.data import DATA_KEYS
    from ogr_infrablock.core.orientation.expression import check

    if not isinstance(data, list):
        expect_object(data, path, ())  # says what it is by its path
    out: list[UserDatum] = []
    for index, item in enumerate(data):
        where = f"{path}[{index}]"
        item = expect_object(item, where, ("name", "expression"))
        name = expect_text(item["name"], _at(where, "name")).strip()
        if not name:
            raise FieldError("orientation.no_name", _at(where, "name"))
        if name in DATA_KEYS or name.lower() in (d.name.lower() for d in out):
            raise FieldError("orientation.name_taken", _at(where, "name"), name=name)
        expression = expect_text(item["expression"], _at(where, "expression"))
        check(expression, _at(where, "expression"))
        out.append(UserDatum(name, expression))
    return tuple(out)


def read_trace(data: Any, path: str) -> tuple[TracePoint, ...]:
    if not isinstance(data, list):
        expect_object(data, path, ())
    out = []
    for index, item in enumerate(data):
        where = f"{path}[{index}]"
        item = expect_object(item, where, ("trend", "plunge", "label"))
        trend = expect_number(item["trend"], _at(where, "trend"))
        plunge = expect_number(item["plunge"], _at(where, "plunge"))
        if not 0.0 <= plunge <= 90.0:
            raise FieldError("orientation.angle", _at(where, "plunge"), minimum="0", maximum="90")
        out.append(TracePoint(trend % 360.0, plunge, expect_text(item["label"], _at(where, "label"))))
    return tuple(out)


class OrientationPart:
    """The part ``orientation`` of the model (version 13 of the format)."""

    key = "orientation"
    since = 13

    def default(self) -> Orientation:
        return Orientation()

    def read(self, data: Any, path: str) -> Orientation:
        data = expect_object(data, path, ("axis", "trend", "plunge", "wedges", "all_combinations", "combine",
                                          "user_data", "trace"))
        axis = expect_choice(data["axis"], _at(path, "axis"), AXES)
        trend = read_range(data["trend"], _at(path, "trend"), -360.0, 720.0, 360.0)
        plunge = read_range(data["plunge"], _at(path, "plunge"), 0.0, 90.0, 90.0)
        wedges = read_wedges(data["wedges"], _at(path, "wedges"))
        every = expect_bool(data["all_combinations"], _at(path, "all_combinations"))
        combine = expect_choice(data["combine"], _at(path, "combine"), COMBINE)
        user_data = read_user_data(data["user_data"], _at(path, "user_data"))
        trace = read_trace(data["trace"], _at(path, "trace"))
        return Orientation(axis, trend, plunge, wedges, every, combine, user_data, trace)

    def write(self, value: Orientation) -> dict:
        return {"axis": value.axis, "trend": write_range(value.trend), "plunge": write_range(value.plunge),
                "wedges": value.wedges, "all_combinations": value.all_combinations, "combine": value.combine,
                "user_data": [{"name": d.name, "expression": d.expression} for d in value.user_data],
                "trace": [{"trend": p.trend, "plunge": p.plunge, "label": p.label} for p in value.trace]}

    def fingerprint_data(self, value: Orientation) -> None:
        # decision 16: no wedge depends on it; the sweep has its own fingerprint
        return None


def write_range(value: Range) -> dict:
    return {"minimum": value.minimum, "maximum": value.maximum, "intervals": value.intervals}


ORIENTATION = OrientationPart()
