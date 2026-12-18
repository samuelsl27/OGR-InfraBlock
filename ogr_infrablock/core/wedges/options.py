# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The limits of the scaling of the wedges and the filters of modes and codes, as parts of the model (spec 010, RF-3,
RF-4, RF-9, RF-12, RF-13, RF-17; plan, «Dos partes nuevas del modelo»).

``scaling``: the limits of «Scale Wedges» for all the wedges and for each wedge by its number (1 to 10). Each limit
is ticked or not and keeps its value when it is not («the dialog will remember the scaling values»: decision 13 of
the spec): the trace and the persistence of each of the three joints of the combination, by their role, and the
volume, the weight, the exposed area, the apex height and the out-of-plane (z) length. Only the limits ticked are
in the fingerprint.

``filter``: the failure mode filter (applied or not, and the nine modes it allows) and the joint code filter
(applied or not, and the eight codes it allows, 000 to 111: the perimeter wedges 1 to 8). A filter not applied, or
applied allowing everything, is out of the fingerprint.

Values are internal: m, m², m³, kN.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import Any, Mapping

from ogr_infrablock.core.excavation.model import SCALE_SEARCH
from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.project.sections import expect_bool, expect_number, expect_object

#: the measures a wedge is limited by, one value each (the trace and the persistence are per joint)
BLOCK_MEASURES = ("volume", "weight", "exposed_area", "apex_height", "z_length")
JOINT_MEASURES = ("trace", "persistence")
#: the wedges a limit of their own can be given to: the eight perimeter wedges and the two ends (spec 005)
WEDGE_NUMBERS = tuple(range(1, 11))
#: RF-12: the modes of the failure mode filter, in the order of the dialog: sliding on two joints and on one (the
#: joints of the combination by their role), infinitely stable, falling, lifting
MODES = ("sliding_12", "sliding_13", "sliding_23", "sliding_1", "sliding_2", "sliding_3", "stable", "falling", "lifting")
CODES = 8


def _at(path: str, key: str) -> str:
    return path + "." + key


def _item(path: str, index: int) -> str:
    return path + "[" + str(index) + "]"


@dataclass(frozen=True)
class Limit:
    """A limit of the scaling: ticked (``on``) and its ``value`` (None until one is given)."""

    on: bool = False
    value: float | None = None

    @property
    def acting(self) -> float | None:
        """The value when it is ticked, else None."""

        return self.value if self.on else None


_NONE = Limit()


@dataclass(frozen=True)
class ScaleLimits:
    """The limits of «Scale Wedges» for one target (all the wedges, or one): ``trace`` and ``persistence`` of each
    joint of the combination by its role, and one limit for each of :data:`BLOCK_MEASURES`."""

    trace: tuple[Limit, Limit, Limit] = (_NONE, _NONE, _NONE)
    persistence: tuple[Limit, Limit, Limit] = (_NONE, _NONE, _NONE)
    volume: Limit = _NONE
    weight: Limit = _NONE
    exposed_area: Limit = _NONE
    apex_height: Limit = _NONE
    z_length: Limit = _NONE

    def __post_init__(self) -> None:
        object.__setattr__(self, "trace", tuple(self.trace))
        object.__setattr__(self, "persistence", tuple(self.persistence))

    def all_limits(self) -> list[Limit]:
        return list(self.trace) + list(self.persistence) + [getattr(self, key) for key in BLOCK_MEASURES]

    def any_on(self) -> bool:
        return any(limit.on for limit in self.all_limits())

    def is_blank(self) -> bool:
        """No limit ticked nor any value remembered: nothing to write."""

        return all(limit == _NONE for limit in self.all_limits())

    def cleared(self) -> "ScaleLimits":
        """Every limit unticked, the values kept (RF-9)."""

        off = lambda limit: replace(limit, on=False)  # noqa: E731
        return ScaleLimits(tuple(map(off, self.trace)), tuple(map(off, self.persistence)),
                           *(off(getattr(self, key)) for key in BLOCK_MEASURES))

    def acting(self) -> dict:
        """What acts, for the fingerprint: the values ticked, None elsewhere."""

        return {"trace": [limit.acting for limit in self.trace],
                "persistence": [limit.acting for limit in self.persistence],
                **{key: getattr(self, key).acting for key in BLOCK_MEASURES}}


@dataclass(frozen=True)
class Scaling:
    """RF-4: the limits of all the wedges (``all``) and of each wedge by its number (``wedges``)."""

    all: ScaleLimits = field(default_factory=ScaleLimits)
    wedges: Mapping[int, ScaleLimits] = field(default_factory=dict)

    def __post_init__(self) -> None:
        kept = {int(n): limits for n, limits in sorted(self.wedges.items()) if not limits.is_blank()}
        object.__setattr__(self, "wedges", MappingProxyType(kept))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Scaling) and self.all == other.all and dict(self.wedges) == dict(other.wedges)

    def __hash__(self) -> int:
        return hash((self.all, tuple(self.wedges.items())))

    def limits_of(self, number: int) -> ScaleLimits:
        """The limits of wedge ``number`` of its own (none when it has none)."""

        return self.wedges.get(int(number), ScaleLimits())

    def with_limits(self, target: int | None, limits: ScaleLimits) -> "Scaling":
        """These ``limits`` for all the wedges (``target`` None) or for wedge ``target``."""

        if target is None:
            return Scaling(limits, self.wedges)
        return Scaling(self.all, {**self.wedges, int(target): limits})

    def any_on(self) -> bool:
        return self.all.any_on() or any(limits.any_on() for limits in self.wedges.values())

    def cleared(self) -> "Scaling":
        """RF-9: «Maximize»: every limit unticked, of all the wedges and of each; the values kept."""

        return Scaling(self.all.cleared(), {n: limits.cleared() for n, limits in self.wedges.items()})


@dataclass(frozen=True)
class WedgeFilter:
    """RF-12, RF-13: the failure mode filter (``modes_on`` and the modes allowed, by the keys of :data:`MODES`) and
    the joint code filter (``codes_on`` and whether each code 0 to 7 is allowed)."""

    modes_on: bool = False
    modes: Mapping[str, bool] = field(default_factory=lambda: {mode: True for mode in MODES})
    codes_on: bool = False
    codes: tuple[bool, ...] = (True,) * CODES

    def __post_init__(self) -> None:
        object.__setattr__(self, "modes", MappingProxyType({mode: bool(self.modes.get(mode, True)) for mode in MODES}))
        object.__setattr__(self, "codes", tuple(bool(c) for c in self.codes))

    def __eq__(self, other: object) -> bool:
        return (isinstance(other, WedgeFilter) and (self.modes_on, dict(self.modes), self.codes_on, self.codes)
                == (other.modes_on, dict(other.modes), other.codes_on, other.codes))

    def __hash__(self) -> int:
        return hash((self.modes_on, tuple(self.modes.items()), self.codes_on, self.codes))

    def allows_mode(self, mode: str) -> bool:
        return not self.modes_on or self.modes[mode]

    def allows_code(self, code: int) -> bool:
        return not self.codes_on or self.codes[int(code)]

    def excludes_any(self) -> bool:
        """Some mode or code is excluded by a filter that is applied."""

        return ((self.modes_on and not all(self.modes.values()))
                or (self.codes_on and not all(self.codes)))


# ------------------------------------------------------------ reading and writing


def _read_limit(data: Any, path: str) -> Limit:
    data = expect_object(data, path, ("on", "value"))
    on = expect_bool(data["on"], _at(path, "on"))
    value = data["value"]
    if value is None:
        if on:
            raise FieldError("field.positive", _at(path, "value"))
        return Limit(False, None)
    value = expect_number(value, _at(path, "value"))
    if value <= 0.0:
        raise FieldError("field.positive", _at(path, "value"))
    return Limit(on, value)


def _write_limit(limit: Limit) -> dict:
    return {"on": limit.on, "value": limit.value}


def _three(data: Any, path: str) -> tuple[Limit, Limit, Limit]:
    if not isinstance(data, list) or len(data) != 3:
        raise FieldError("scaling.three", path)
    return tuple(_read_limit(item, _item(path, k)) for k, item in enumerate(data))


def read_limits(data: Any, path: str) -> ScaleLimits:
    data = expect_object(data, path, JOINT_MEASURES + BLOCK_MEASURES)
    return ScaleLimits(_three(data["trace"], _at(path, "trace")), _three(data["persistence"], _at(path, "persistence")),
                       *(_read_limit(data[key], _at(path, key)) for key in BLOCK_MEASURES))


def write_limits(limits: ScaleLimits) -> dict:
    return {"trace": [_write_limit(limit) for limit in limits.trace],
            "persistence": [_write_limit(limit) for limit in limits.persistence],
            **{key: _write_limit(getattr(limits, key)) for key in BLOCK_MEASURES}}


class ScalingPart:
    """The limits of the scaling as a registered part of the project model (version 10 of the format)::

        {"all": LIMITS, "wedges": {"8": LIMITS}}

    with ``LIMITS`` = ``{"trace": [{"on", "value"} ×3], "persistence": [… ×3], "volume": {"on", "value"}, "weight",
    "exposed_area", "apex_height", "z_length"}``. An older file takes the default: no limits (RF-17)."""

    key = "scaling"
    since = 10

    def default(self) -> Scaling:
        return Scaling()

    def read(self, data: Any, path: str) -> Scaling:
        data = expect_object(data, path, ("all", "wedges"))
        everyone = read_limits(data["all"], _at(path, "all"))
        where = _at(path, "wedges")
        given = data["wedges"]
        if not isinstance(given, dict):
            raise FieldError("field.type", where, expected=Term(TYPE_NAMES[dict]),
                             found=Term(TYPE_NAMES.get(type(given), type(given).__name__)))
        wedges = {}
        for key, item in given.items():
            at = _at(where, str(key))
            if not (isinstance(key, str) and key.isdigit() and int(key) in WEDGE_NUMBERS):
                raise FieldError("scaling.wedge_number", at)
            wedges[int(key)] = read_limits(item, at)
        return Scaling(everyone, wedges)

    @staticmethod
    def write(value: Scaling) -> dict:
        return {"all": write_limits(value.all),
                "wedges": {str(n): write_limits(limits) for n, limits in value.wedges.items()}}

    def fingerprint_data(self, value: Scaling) -> dict:
        out = {"all": value.all.acting(),
               "wedges": {str(n): limits.acting() for n, limits in value.wedges.items() if limits.any_on()}}
        if value.any_on():  # R01-36: the search of the scaled wedge
            out["scale_search"] = SCALE_SEARCH
        return out


class FilterPart:
    """The filters of modes and of codes as a registered part of the project model (version 10 of the format)::

        {"modes": {"apply": false, "sliding_12": true, …, "lifting": true},
         "codes": {"apply": false, "allow": [true ×8]}}

    An older file takes the default: no filter (RF-17)."""

    key = "filter"
    since = 10

    def default(self) -> WedgeFilter:
        return WedgeFilter()

    def read(self, data: Any, path: str) -> WedgeFilter:
        data = expect_object(data, path, ("modes", "codes"))
        where = _at(path, "modes")
        modes = expect_object(data["modes"], where, ("apply",) + MODES)
        on = expect_bool(modes["apply"], _at(where, "apply"))
        allowed = {mode: expect_bool(modes[mode], _at(where, mode)) for mode in MODES}
        where = _at(path, "codes")
        codes = expect_object(data["codes"], where, ("apply", "allow"))
        codes_on = expect_bool(codes["apply"], _at(where, "apply"))
        allow = codes["allow"]
        if not isinstance(allow, list) or len(allow) != CODES:
            raise FieldError("filter.codes", _at(where, "allow"))
        return WedgeFilter(on, allowed, codes_on, tuple(expect_bool(v, _item(_at(where, "allow"), k))
                                                        for k, v in enumerate(allow)))

    @staticmethod
    def write(value: WedgeFilter) -> dict:
        return {"modes": {"apply": value.modes_on, **dict(value.modes)},
                "codes": {"apply": value.codes_on, "allow": list(value.codes)}}

    def fingerprint_data(self, value: WedgeFilter) -> dict:
        excluded_modes = [m for m in MODES if not value.allows_mode(m)]
        excluded_codes = [c for c in range(CODES) if not value.allows_code(c)]
        return {"modes": excluded_modes, "codes": excluded_codes}


SCALING = ScalingPart()
FILTER = FilterPart()
