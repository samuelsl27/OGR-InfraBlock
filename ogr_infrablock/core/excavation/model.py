# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The two parts of the project model that spec 003 brings (RF-1, RF-6–RF-8, RF-12, RF-14,
RF-16–RF-20, RF-23, RF-27; plan, «Dos partes registradas del modelo»).

- ``analysis``: the settings of «Project Settings»: tunnel or vertical shaft, whether the end wedges
  are computed, the design factor of safety and the design standard (with the user's standards).
  They are settings: «Make current settings the default» keeps them (RF-28).
- ``excavation``: the data of «Input Data»: the axis (trend, plunge), the length of the tunnel, the
  unit weights, the seismic force, the minimum wedge size and the volume of a negligible wedge. Data of the model,
  never defaults.

Values are internal: degrees, metres, kN, kN/m³. Each value is checked when it is read, and a bad one
is refused by its path (``model.excavation.seismic.coefficient``), whoever gives it: a file or the API.
The fingerprint of each part leaves out what does not act (RF-27): a length that is unticked, a seismic
force off or null, a minimum size off, the user's standards not chosen and the name of the standard.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from ogr_coreblock.design import FACTOR_SLOTS, NONE, STANDARDS, DesignStandard, Factor, FactorError
from ogr_coreblock.orientation import normalize_azimuth

from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.project.sections import (
    expect_bool,
    expect_choice,
    expect_number,
    expect_object,
    expect_text,
)

#: RF-7: the modes of analysis
MODES = ("tunnel", "shaft")
#: RF-20: the four ways of giving the direction of the seismic force
DIRECTIONS = ("sliding", "local", "north_east_down", "trend_plunge")


def _at(path: str, key: str) -> str:
    return path + "." + key


def _item(path: str, index: int) -> str:
    return path + "[" + str(index) + "]"


# ------------------------------------------------------------ the values


#: R01-36 of the first review (spec 010, decision 31): the revision of the search of a scaled perimeter wedge, in the
#: fingerprint of every part that can make a perimeter wedge scale (a limit, a finite continuity, the length of the
#: tunnel): results kept before it no longer belong to the model (spec 001, RF-12); a project nothing scales keeps
#: its fingerprint
SCALE_SEARCH = 2

#: R01-31 of the first review (spec 005, decision 16): the revision of the design water (the factor of the water
#: pressure of the standard multiplies the water of every wedge since 2026-12-17, decision 13), in the fingerprint of
#: the analysis part when the factor of the water of the standard chosen is not 1: results kept before it no longer
#: belong to the model (spec 001, RF-12); without a standard, or with the factor 1 (every predefined one), the
#: fingerprint does not change
WATER_DESIGN = 2

#: R01-04 of the first review (spec 005, decision 19; spec 003, decision 20): a wedge of less volume than this (m³)
#: is negligible and not valid, whatever the minimum wedge size; the default of the model (format 15), the least
#: volume the reference program keeps in all its results of the review (1.00016e-4 m³ of 470 701 wedges)
NEGLIGIBLE_VOLUME = 1e-4

@dataclass(frozen=True)
class AnalysisOptions:
    """RF-7, RF-14, RF-16, RF-23: ``standard`` is the design standard chosen; ``standards`` those of
    the user (the predefined ones are OGR-CoreBlock's)."""

    mode: str = "tunnel"
    end_wedges: bool = True
    design_fs: float = 1.0
    standard: DesignStandard = NONE
    standards: tuple[DesignStandard, ...] = ()

    @property
    def shaft(self) -> bool:
        return self.mode == "shaft"


@dataclass(frozen=True)
class Seismic:
    """RF-19, RF-20. ``coefficient`` (k ≥ 0) acts with ``sliding`` and ``trend_plunge`` (with
    ``trend`` and ``plunge``, the direction of the force); ``local`` (X, Y, Z) and ``north_east_down``
    are three signed coefficients. All are kept, whichever is chosen."""

    on: bool = False
    direction: str = "sliding"
    coefficient: float = 0.0
    local: tuple[float, float, float] = (0.0, 0.0, 0.0)
    north_east_down: tuple[float, float, float] = (0.0, 0.0, 0.0)
    trend: float = 0.0
    plunge: float = 0.0

    @property
    def acts(self) -> bool:
        """Whether a seismic force acts: ticked and not null (RF-19: a coefficient 0 is none)."""

        if not self.on:
            return False
        if self.direction == "local":
            return any(self.local)
        if self.direction == "north_east_down":
            return any(self.north_east_down)
        return self.coefficient > 0.0


@dataclass(frozen=True)
class MinimumSize:
    """RF-18: the weight (kN) and the apex angle (degrees) below which a wedge is not valid."""

    on: bool = False
    weight: float = 1.0
    apex_angle: float = 0.0


@dataclass(frozen=True)
class Excavation:
    """RF-1, RF-12, RF-17–RF-20, RF-29. The trend is kept normalised to [0°, 360°); the plunge is that of the
    tunnel, kept while the mode is a shaft (RF-8: the calculation then takes 90°, :func:`axis_of`).
    ``negligible_volume`` (m³, decision 20): a wedge of less volume is not valid, ticked or not the minimum size."""

    trend: float = 0.0
    plunge: float = 0.0
    length_on: bool = False
    length: float = 50.0
    rock_unit_weight: float = 27.0
    water_unit_weight: float = 9.81
    seismic: Seismic = field(default_factory=Seismic)
    minimum_size: MinimumSize = field(default_factory=MinimumSize)
    negligible_volume: float = NEGLIGIBLE_VOLUME

    @property
    def finite_length(self) -> float:
        """The length of the tunnel, or infinity when it is not limited (RF-12)."""

        return self.length if self.length_on else math.inf


def axis_of(project) -> tuple[float, float]:
    """The axis the calculation uses (RF-8): (trend, 90) in a vertical shaft, (trend, plunge) in a
    tunnel. Degrees."""

    excavation = project.section("excavation")
    if project.section("analysis").shaft:
        return excavation.trend, 90.0
    return excavation.trend, excavation.plunge


# ------------------------------------------------------------ checking numbers


def normalized_trend(value: float) -> float:
    """RF-5: a trend taken to [0°, 360°) (OGR-CoreBlock 002, ``normalize_azimuth``)."""

    return float(normalize_azimuth(float(value)).azimuth[0])


def between(data: Any, path: str, minimum: float, maximum: float) -> float:
    value = expect_number(data, path)
    if not minimum <= value <= maximum:
        raise FieldError("field.between", path, minimum=_shown(minimum), maximum=_shown(maximum))
    return value


def positive(data: Any, path: str) -> float:
    value = expect_number(data, path)
    if value <= 0.0:
        raise FieldError("field.positive", path)
    return value


def at_least_zero(data: Any, path: str) -> float:
    value = expect_number(data, path)
    if value < 0.0:
        raise FieldError("field.at_least", path, minimum=0)
    return value


def _shown(value: float) -> str:
    return f"{value:g}"


def _three(data: Any, path: str) -> tuple[float, float, float]:
    if not isinstance(data, list) or len(data) != 3:
        raise FieldError("excavation.three", path)
    return tuple(expect_number(v, _item(path, i)) for i, v in enumerate(data))


# ------------------------------------------------------------ the design standard (RF-23)


def _standard(data: Any, path: str, predefined_allowed: bool) -> DesignStandard:
    keys = ("name", "predefined", "factors") if predefined_allowed else ("name", "factors")
    data = expect_object(data, path, keys)
    name = expect_text(data["name"], _at(path, "name"))
    predefined = expect_bool(data["predefined"], _at(path, "predefined")) if predefined_allowed else False
    where = _at(path, "factors")
    if not isinstance(data["factors"], list) or len(data["factors"]) != FACTOR_SLOTS:
        raise FieldError("standard.factors", where, count=FACTOR_SLOTS)
    factors = [expect_number(v, _item(where, i)) for i, v in enumerate(data["factors"])]
    if predefined and name not in STANDARDS:
        raise FieldError("standard.unknown", _at(path, "name"), found=name)
    if not predefined and (not name.strip() or name in STANDARDS):
        raise FieldError("standard.name", _at(path, "name"))
    bad = DesignStandard.invalid_factor(factors)
    if bad is not None:
        slot = next(i for i, info in enumerate(_factor_keys()) if info == bad)
        raise FieldError("standard.factor", _item(where, slot))
    try:
        return DesignStandard(name.strip() if not predefined else name, tuple(factors), predefined=predefined)
    except (FactorError, ValueError):
        raise FieldError("standard.name", _at(path, "name")) from None


def _factor_keys() -> list[str]:
    from ogr_coreblock.design import FACTORS

    return [info.key for info in FACTORS]


def _write_standard(standard: DesignStandard, with_flag: bool) -> dict:
    written: dict[str, Any] = {"name": standard.name}
    if with_flag:
        written["predefined"] = standard.predefined
    written["factors"] = list(standard.factors)
    return written


# ------------------------------------------------------------ the parts


class AnalysisPart:
    """The settings of spec 003 as a registered part of the project model (version 3 of the format)."""

    key = "analysis"
    since = 3

    def default(self) -> AnalysisOptions:
        return AnalysisOptions()

    def read(self, data: Any, path: str) -> AnalysisOptions:
        data = expect_object(data, path, ("mode", "end_wedges", "design_fs", "design_standard", "standards"))
        mode = expect_choice(data["mode"], _at(path, "mode"), MODES)
        end_wedges = expect_bool(data["end_wedges"], _at(path, "end_wedges"))
        design_fs = positive(data["design_fs"], _at(path, "design_fs"))
        where = _at(path, "standards")
        if not isinstance(data["standards"], list):
            found = Term(TYPE_NAMES.get(type(data["standards"]), type(data["standards"]).__name__))
            raise FieldError("field.type", where, expected=Term(TYPE_NAMES[list]), found=found)
        standards = []
        for index, item in enumerate(data["standards"]):
            standard = _standard(item, _item(where, index), predefined_allowed=False)
            if any(other.name == standard.name for other in standards):
                raise FieldError("standard.duplicate", _at(_item(where, index), "name"), name=standard.name)
            standards.append(standard)
        chosen_path = _at(path, "design_standard")
        chosen = _standard(data["design_standard"], chosen_path, predefined_allowed=True)
        if not chosen.predefined and chosen not in standards:
            raise FieldError("standard.not_listed", _at(chosen_path, "name"), name=chosen.name)
        return AnalysisOptions(mode, end_wedges, design_fs, chosen, tuple(standards))

    def write(self, value: AnalysisOptions) -> dict:
        return {"mode": value.mode, "end_wedges": value.end_wedges, "design_fs": value.design_fs,
                "design_standard": _write_standard(value.standard, True),
                "standards": [_write_standard(s, False) for s in value.standards]}

    def fingerprint_data(self, value: AnalysisOptions) -> dict:
        # the name of the standard and the user's standards not chosen change no result (RF-27)
        data = {"mode": value.mode, "end_wedges": value.end_wedges, "design_fs": value.design_fs,
                "factors": list(value.standard.factors)}
        if value.standard.factors[Factor.WATER_PRESSURE] != 1.0:
            data["water_design"] = WATER_DESIGN
        return data


class ExcavationPart:
    """The data of «Input Data» as a registered part of the project model (version 3 of the format)."""

    key = "excavation"
    since = 3

    def default(self) -> Excavation:
        return Excavation()

    def read(self, data: Any, path: str) -> Excavation:
        data = expect_object(data, path, ("trend", "plunge", "length", "unit_weight", "seismic", "minimum_size",
                                          "negligible_volume"))
        trend = normalized_trend(expect_number(data["trend"], _at(path, "trend")))
        plunge = between(data["plunge"], _at(path, "plunge"), 0.0, 90.0)
        where = _at(path, "length")
        length = expect_object(data["length"], where, ("on", "value"))
        length_on = expect_bool(length["on"], _at(where, "on"))
        length_value = positive(length["value"], _at(where, "value"))
        where = _at(path, "unit_weight")
        weights = expect_object(data["unit_weight"], where, ("rock", "water"))
        rock = positive(weights["rock"], _at(where, "rock"))
        water = positive(weights["water"], _at(where, "water"))
        seismic = self._seismic(data["seismic"], _at(path, "seismic"))
        where = _at(path, "minimum_size")
        size = expect_object(data["minimum_size"], where, ("on", "weight", "apex_angle"))
        minimum = MinimumSize(expect_bool(size["on"], _at(where, "on")),
                              at_least_zero(size["weight"], _at(where, "weight")),
                              between(size["apex_angle"], _at(where, "apex_angle"), 0.0, 90.0))
        negligible = at_least_zero(data["negligible_volume"], _at(path, "negligible_volume"))
        return Excavation(trend, plunge, length_on, length_value, rock, water, seismic, minimum, negligible)

    @staticmethod
    def _seismic(data: Any, path: str) -> Seismic:
        data = expect_object(data, path, ("on", "direction", "coefficient", "local", "north_east_down", "trend",
                                          "plunge"))
        return Seismic(expect_bool(data["on"], _at(path, "on")),
                       expect_choice(data["direction"], _at(path, "direction"), DIRECTIONS),
                       at_least_zero(data["coefficient"], _at(path, "coefficient")),
                       _three(data["local"], _at(path, "local")),
                       _three(data["north_east_down"], _at(path, "north_east_down")),
                       normalized_trend(expect_number(data["trend"], _at(path, "trend"))),
                       between(data["plunge"], _at(path, "plunge"), -90.0, 90.0))

    def write(self, value: Excavation) -> dict:
        s, m = value.seismic, value.minimum_size
        return {"trend": value.trend, "plunge": value.plunge,
                "length": {"on": value.length_on, "value": value.length},
                "unit_weight": {"rock": value.rock_unit_weight, "water": value.water_unit_weight},
                "seismic": {"on": s.on, "direction": s.direction, "coefficient": s.coefficient,
                            "local": list(s.local), "north_east_down": list(s.north_east_down),
                            "trend": s.trend, "plunge": s.plunge},
                "minimum_size": {"on": m.on, "weight": m.weight, "apex_angle": m.apex_angle},
                "negligible_volume": value.negligible_volume}

    def fingerprint_data(self, value: Excavation) -> dict:
        s, m = value.seismic, value.minimum_size
        seismic = None
        if s.acts:
            seismic = {"direction": s.direction}
            if s.direction == "local":
                seismic["local"] = list(s.local)
            elif s.direction == "north_east_down":
                seismic["north_east_down"] = list(s.north_east_down)
            else:
                seismic["coefficient"] = s.coefficient
                if s.direction == "trend_plunge":
                    seismic.update(trend=s.trend, plunge=s.plunge)
        return {"trend": value.trend, "plunge": value.plunge,
                "length": value.length if value.length_on else None,
                **({"scale_search": SCALE_SEARCH} if value.length_on else {}),
                "unit_weight": {"rock": value.rock_unit_weight, "water": value.water_unit_weight},
                "seismic": seismic,
                "minimum_size": {"weight": m.weight, "apex_angle": m.apex_angle} if m.on else None,
                # decision 20: it always acts; results kept before it (format 14 and earlier) no longer belong to the
                # model (spec 001, RF-12): they had no such key
                "negligible_volume": value.negligible_volume}


ANALYSIS = AnalysisPart()
EXCAVATION = ExcavationPart()
