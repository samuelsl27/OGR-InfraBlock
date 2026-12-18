# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The part ``joints`` of the project model (spec 004, RF-1–RF-5, RF-7, RF-8, RF-32; plan, «Una parte
registrada ``joints``»).

- The **joints**: dip, dip direction and the key of their property. A joint is numbered by its row: J1
  is the first (RF-5).
- The **combination**: the numbers of the three joints that form the wedges, in the order of their roles
  «joint 1», «joint 2» and «joint 3» (RF-12, RF-15).
- The **joint properties**: key, name, colour, strength model and the parameters of the three models of
  OGR-CoreBlock 005 (kept for the three, so that changing the model and going back keeps them, as the
  common editor does), and the waviness angle (RF-7); spec 007 gives it its water and spec 010 its continuity
  (infinite, or a persistence or a trace length that limits the wedges: its RF-1, RF-2).
- Spec 012 (RF-4, RF-5, decision 6): the **distributions** of the probabilistic analysis, with their datum as the
  common editors of OGR-CoreBlock 016 keep them: the table's ``statistics`` (none, dip and dip direction, Fisher) and
  whether a Fisher dispersion is a deviation or a K; each joint its dispersion or the distributions of its dip and dip
  direction; each property the distributions of its parameters by key and the correlation of c and φ. The mean of a
  distribution is the value of its datum.

Values are internal: degrees and kPa. Each value is checked when it is read, with the ranges of
OGR-CoreBlock 005, and a bad one is refused by its path (``joints.properties[1].parameters.mohr_coulomb[1]``),
whoever gives it: a file or the API. The fingerprint holds only what acts (RF-14, RF-32): the orientation
and the strength of the chosen model of the three joints of the combination, in their order; the distributions of
spec 012 are out of it (its analysis has its own fingerprint, decision 33).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

import numpy as np
from ogr_coreblock.strength import MODELS, WAVINESS, StrengthModel

from ogr_infrablock.core.excavation.model import SCALE_SEARCH, between, normalized_trend
from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.probabilistic.model import CORRELATION, NO_DIST, Dist, check_dist, read_dist, write_dist
from ogr_infrablock.core.project.sections import (
    expect_bool,
    expect_choice,
    expect_number,
    expect_object,
    expect_text,
)
from ogr_infrablock.core.water.model import WaterPressure, read_water, write_water

#: the strength models of OGR-CoreBlock 005 by the key the file writes (RF-7)
MODEL_KEYS: dict[StrengthModel, str] = {StrengthModel.MOHR_COULOMB: "mohr_coulomb",
                                        StrengthModel.BARTON_BANDIS: "barton_bandis",
                                        StrengthModel.POWER_CURVE: "power_curve"}
MODELS_BY_KEY: dict[str, StrengthModel] = {key: model for model, key in MODEL_KEYS.items()}
#: the colour of the default property: the first of the palette of Okabe and Ito (2008) that
#: OGR-CoreBlock gives its blocks and its editor gives a first property (``ui.colours.BLOCK_PALETTE``,
#: which the core layer cannot import; a test checks they are the same)
DEFAULT_COLOUR = "#e69f00"
#: RF-2: the default property, «Joint Property 1» of the table of the default project of spec 001
DEFAULT_PROPERTY_KEY = "p1"
DEFAULT_PROPERTY_NAME = "Joint Property 1"
DEFAULT_MOHR_COULOMB = (100.0, 35.0, 0.0)  # c (kPa), φ (°), tensile strength (kPa)
#: RF-2: the joints of a new project (dip, dip direction)
DEFAULT_ORIENTATIONS = ((45.0, 180.0), (45.0, 60.0), (45.0, 300.0))
MINIMUM_JOINTS = 3
_COLOUR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _at(path: str, key: str) -> str:
    return path + "." + key


def _item(path: str, index: int) -> str:
    return path + "[" + str(index) + "]"


# ------------------------------------------------------------ the values


def _default_parameters() -> dict[str, tuple[float, ...]]:
    values = {MODEL_KEYS[model]: tuple(p.default for p in info.parameters) for model, info in MODELS.items()}
    values["mohr_coulomb"] = DEFAULT_MOHR_COULOMB
    return values


#: spec 010, RF-1: the continuities of a joint, by the key of the file and the API, in the order of the interface
INFINITE, PERSISTENCE, TRACE_LENGTH = "infinite", "persistence", "trace_length"
CONTINUITIES = (INFINITE, PERSISTENCE, TRACE_LENGTH)
#: what the interface calls each (English texts of ``tr()``)
CONTINUITY_TEXTS = {INFINITE: "Infinite", PERSISTENCE: "Persistence", TRACE_LENGTH: "Trace Length"}
#: spec 010, RF-1: the value a finite continuity takes until one is given (m)
DEFAULT_CONTINUITY_VALUE = 5.0
#: spec 012, RF-4 (decision 7): the statistics of the table of orientations and what a Fisher dispersion is (the
#: values of OGR-CoreBlock 016, ``STATISTICS`` and ``FISHER_OPTIONS``)
STATISTICS = ("none", "dip_dip_direction", "fisher")
FISHER_OPTIONS = ("std", "k")
#: spec 012, RF-5 (decision 9): the keys of the data of a property that may have a distribution besides the parameters
#: of the models (those of OGR-CoreBlock 005): the waviness, the constant water pressure and the continuity
WAVINESS_KEY, WATER_KEY, CONTINUITY_KEY = "waviness_angle", "water_pressure", "continuity_value"


@dataclass(frozen=True)
class Continuity:
    """Spec 010, RF-1, RF-2: how far a joint goes. ``infinite``: no limit; ``persistence``: the persistence of its face
    on any wedge (the largest distance between two of its points) is at most ``value``; ``trace_length``: its trace
    along the excavation is at most ``value`` (m). The value is kept while the continuity is infinite."""

    kind: str = INFINITE
    value: float = DEFAULT_CONTINUITY_VALUE

    def limit(self) -> tuple[str, float] | None:
        """The limit it puts on the wedges: (``persistence`` or ``trace_length``, metres), None when infinite."""

        return None if self.kind == INFINITE else (self.kind, float(self.value))


@dataclass(frozen=True)
class JointProperty:
    """A joint property (RF-7): ``model`` is the key of its strength model (``mohr_coulomb``,
    ``barton_bandis``, ``power_curve``); ``parameters`` the parameters of each of the three models, by
    their key, in the order of ``MODELS[model].parameters`` of OGR-CoreBlock 005 (kPa and degrees; the a
    of the power curve in kPa^(1−b)); ``waviness`` the waviness angle, degrees; ``water`` its water pressure
    (spec 007, RF-1). Spec 012, RF-5: ``distributions`` by the key of the datum (a parameter of OGR-CoreBlock 005,
    ``waviness_angle``, ``water_pressure``, ``continuity_value``), and the correlation of c and φ of Mohr-Coulomb
    (``correlate``, ``correlation``)."""

    key: str
    name: str
    colour: str = DEFAULT_COLOUR
    model: str = "mohr_coulomb"
    parameters: Mapping[str, tuple[float, ...]] = field(default_factory=_default_parameters)
    waviness: float = 0.0
    water: WaterPressure = WaterPressure()
    continuity: Continuity = Continuity()
    distributions: Mapping[str, Dist] = field(default_factory=dict)
    correlate: bool = False
    correlation: float = CORRELATION

    def __post_init__(self) -> None:
        object.__setattr__(self, "parameters",
                           MappingProxyType({k: tuple(float(v) for v in values) for k, values in self.parameters.items()}))
        object.__setattr__(self, "distributions", MappingProxyType(dict(self.distributions)))

    @property
    def strength_model(self) -> StrengthModel:
        return MODELS_BY_KEY[self.model]

    def values(self) -> np.ndarray:
        """The parameters of its model as OGR-CoreBlock 005 takes them, (4,), an unused slot 0."""

        out = np.zeros(4)
        given = self.parameters[self.model]
        out[:len(given)] = given
        return out

    def datum(self, key: str) -> float | None:
        """Spec 012: the value of the datum ``key`` that acts (the mean of its distribution), None when it does not act:
        a parameter of another model, a water pressure that is not constant, an infinite continuity."""

        names = [p.key for p in MODELS[self.strength_model].parameters]
        if key in names:
            return float(self.parameters[self.model][names.index(key)])
        if key == WAVINESS_KEY:
            return float(self.waviness)
        if key == WATER_KEY:
            from ogr_infrablock.core.water.model import CONSTANT

            return float(self.water.pressure) if self.water.type == CONSTANT else None
        if key == CONTINUITY_KEY:
            return None if self.continuity.limit() is None else float(self.continuity.value)
        return None


@dataclass(frozen=True)
class Joint:
    """A joint (RF-1, RF-3): dip and dip direction in degrees (the dip direction in [0°, 360°)) and the
    key of its property. Spec 012, RF-4: its Fisher ``dispersion`` (a deviation in degrees or a K, as the table says;
    None: none) and the distributions of its dip and dip direction."""

    dip: float
    dip_direction: float
    property: str = DEFAULT_PROPERTY_KEY
    dispersion: float | None = None
    dip_stats: Dist = NO_DIST
    dip_direction_stats: Dist = NO_DIST


@dataclass(frozen=True)
class Joints:
    """The joints, the combination (the numbers, from 1, of the three joints that form the wedges, in
    the order of their roles) and the joint properties (RF-1, RF-5, RF-7, RF-12, RF-15); spec 012, RF-4: the
    ``statistics`` of the table (:data:`STATISTICS`) and the ``fisher_option`` (:data:`FISHER_OPTIONS`)."""

    joints: tuple[Joint, ...]
    combination: tuple[int, int, int]
    properties: tuple[JointProperty, ...]
    statistics: str = "none"
    fisher_option: str = "std"

    def __post_init__(self) -> None:
        object.__setattr__(self, "joints", tuple(self.joints))
        object.__setattr__(self, "combination", tuple(int(n) for n in self.combination))
        object.__setattr__(self, "properties", tuple(self.properties))

    @property
    def count(self) -> int:
        return len(self.joints)

    def joint(self, number: int) -> Joint:
        """Joint ``number``, from 1 (RF-5)."""

        return self.joints[number - 1]

    def chosen(self) -> tuple[Joint, Joint, Joint]:
        """The three joints of the combination, in the order of their roles (RF-15)."""

        return tuple(self.joint(n) for n in self.combination)

    def property_of(self, joint: Joint) -> JointProperty:
        return next(p for p in self.properties if p.key == joint.property)

    def first_property(self) -> str:
        """The key of the first property: what a joint added or imported takes (RF-27)."""

        return self.properties[0].key


def default_property() -> JointProperty:
    return JointProperty(DEFAULT_PROPERTY_KEY, DEFAULT_PROPERTY_NAME)


def default_joints() -> Joints:
    """RF-2: three joints 45/180, 45/060 and 45/300, the combination 1-2-3 and «Joint Property 1»."""

    return Joints(tuple(Joint(dip, direction) for dip, direction in DEFAULT_ORIENTATIONS), (1, 2, 3),
                  (default_property(),))


# ------------------------------------------------------------ checking


def _shown(value: float) -> str:
    return f"{value:g}"


def in_range(data: Any, path: str, info) -> float:
    """A number in the range of a parameter of OGR-CoreBlock 005 (``ParameterInfo``: its minimum and
    maximum and whether they are included), refused by its path with a message for the form of the
    range."""

    value = expect_number(data, path)
    low, high = info.minimum, info.maximum
    above = value >= low if info.include_minimum else value > low
    below = value <= high if info.include_maximum else value < high
    if above and below:
        return value
    if math.isinf(high):
        if info.include_minimum:
            raise FieldError("field.at_least", path, minimum=_shown(low))
        if low == 0.0:
            raise FieldError("field.positive", path)
    if info.include_minimum and not info.include_maximum:
        raise FieldError("field.range_below", path, minimum=_shown(low), maximum=_shown(high))
    raise FieldError("field.between", path, minimum=_shown(low), maximum=_shown(high))


def _list(data: Any, path: str) -> list:
    if not isinstance(data, list):
        raise FieldError("field.type", path, expected=Term(TYPE_NAMES[list]),
                         found=Term(TYPE_NAMES.get(type(data), type(data).__name__)))
    return data


def _whole(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and math.isfinite(value) and value.is_integer():
        return int(value)
    return None


def read_continuity(data: Any, path: str) -> Continuity:
    """Spec 010, RF-1: a continuity, refused by the path of what fails (its value, greater than 0)."""

    data = expect_object(data, path, ("type", "value"))
    kind = expect_choice(data["type"], _at(path, "type"), CONTINUITIES)
    value = expect_number(data["value"], _at(path, "value"))
    if value <= 0.0:
        raise FieldError("field.positive", _at(path, "value"))
    return Continuity(kind, value)


def write_continuity(value: Continuity) -> dict:
    return {"type": value.kind, "value": value.value}


#: spec 012: every key of a datum of a property that may have a distribution
DISTRIBUTION_KEYS = tuple(dict.fromkeys([p.key for info in MODELS.values() for p in info.parameters]
                                        + [WAVINESS_KEY, WATER_KEY, CONTINUITY_KEY]))


def datum_range(prop: JointProperty, key: str) -> tuple[float, float, bool, bool]:
    """Spec 012, RF-8: the range of the datum ``key`` of ``prop`` (minimum, maximum and whether they are included)."""

    for info in list(MODELS[prop.strength_model].parameters) + [WAVINESS]:
        if info.key == key:
            return info.minimum, info.maximum, info.include_minimum, info.include_maximum
    if key == WATER_KEY:
        return 0.0, math.inf, True, True
    return 0.0, math.inf, False, True  # the continuity: greater than 0


def _property_distributions(data: Any, path: str, prop: JointProperty) -> JointProperty:
    """Spec 012, RF-5, RF-8: the distributions of a property; those of a datum that acts are checked against its
    range (a datum that does not act keeps its distribution, unused, as the common editor does)."""

    where = _at(path, "distributions")
    dists = expect_object(data["distributions"], where, (), DISTRIBUTION_KEYS)
    read = {key: read_dist(value, _at(where, key)) for key, value in dists.items()}
    for key, dist in read.items():
        mean = prop.datum(key)
        if mean is not None:
            check_dist(dist, mean, _at(where, key), *datum_range(prop, key))
    correlate = expect_bool(data["correlate"], _at(path, "correlate"))
    correlation = between(data["correlation"], _at(path, "correlation"), -1.0, 1.0)
    return JointProperty(prop.key, prop.name, prop.colour, prop.model, prop.parameters, prop.waviness, prop.water,
                         prop.continuity, read, correlate, correlation)


def read_property(data: Any, path: str) -> JointProperty:
    data = expect_object(data, path, ("key", "name", "colour", "model", "parameters", "waviness", "water",
                                      "continuity", "distributions", "correlate", "correlation"))
    key = expect_text(data["key"], _at(path, "key"))
    name = expect_text(data["name"], _at(path, "name"))
    colour = expect_text(data["colour"], _at(path, "colour"))
    if not _COLOUR.match(colour):
        raise FieldError("joints.colour", _at(path, "colour"))
    model = expect_choice(data["model"], _at(path, "model"), tuple(MODELS_BY_KEY))
    where = _at(path, "parameters")
    given = expect_object(data["parameters"], where, tuple(MODELS_BY_KEY))
    parameters = {}
    for key_of_model, strength in MODELS_BY_KEY.items():
        infos = MODELS[strength].parameters
        at = _at(where, key_of_model)
        values = _list(given[key_of_model], at)
        if len(values) != len(infos):
            raise FieldError("joints.parameters", at, count=len(infos))
        parameters[key_of_model] = tuple(in_range(v, _item(at, i), info) for i, (v, info) in enumerate(zip(values, infos)))
    waviness = in_range(data["waviness"], _at(path, "waviness"), WAVINESS)
    water = read_water(data["water"], _at(path, "water"))
    continuity = read_continuity(data["continuity"], _at(path, "continuity"))
    prop = JointProperty(key, name, colour, model, parameters, waviness, water, continuity)
    return _property_distributions(data, path, prop)


def write_property(value: JointProperty) -> dict:
    return {"key": value.key, "name": value.name, "colour": value.colour, "model": value.model,
            "parameters": {key: list(value.parameters[key]) for key in MODELS_BY_KEY}, "waviness": value.waviness,
            "water": write_water(value.water), "continuity": write_continuity(value.continuity),
            "distributions": {k: write_dist(v) for k, v in value.distributions.items()},
            "correlate": value.correlate, "correlation": value.correlation}


def read_joint(data: Any, path: str) -> Joint:
    data = expect_object(data, path, ("dip", "dip_direction", "property", "dispersion", "dip_stats",
                                      "dip_direction_stats"))
    dip = between(data["dip"], _at(path, "dip"), 0.0, 90.0)
    direction = normalized_trend(expect_number(data["dip_direction"], _at(path, "dip_direction")))
    dispersion = data["dispersion"]
    if dispersion is not None:
        dispersion = expect_number(dispersion, _at(path, "dispersion"))
        if dispersion <= 0.0:
            raise FieldError("field.positive", _at(path, "dispersion"))
    dip_stats = read_dist(data["dip_stats"], _at(path, "dip_stats"))
    check_dist(dip_stats, dip, _at(path, "dip_stats"), 0.0, 90.0)  # RF-8: a dip from 0° to 90°
    dip_direction_stats = read_dist(data["dip_direction_stats"], _at(path, "dip_direction_stats"))
    check_dist(dip_direction_stats, direction, _at(path, "dip_direction_stats"))
    return Joint(dip, direction, expect_text(data["property"], _at(path, "property")), dispersion, dip_stats,
                 dip_direction_stats)


def write_joint(value: Joint) -> dict:
    return {"dip": value.dip, "dip_direction": value.dip_direction, "property": value.property,
            "dispersion": value.dispersion, "dip_stats": write_dist(value.dip_stats),
            "dip_direction_stats": write_dist(value.dip_direction_stats)}


def joint_numbers(numbers) -> str:
    """«2, 4»: joint numbers as the messages write them (RF-5)."""

    return ", ".join(str(n) for n in numbers)


class JointsPart:
    """The joints of spec 004 as a registered part of the project model (version 4 of the format)."""

    key = "joints"
    since = 4

    def default(self) -> Joints:
        return default_joints()

    def read(self, data: Any, path: str) -> Joints:
        data = expect_object(data, path, ("joints", "combination", "properties", "statistics"))
        where = _at(path, "statistics")
        statistics = expect_object(data["statistics"], where, ("method", "fisher_option"))
        method = expect_choice(statistics["method"], _at(where, "method"), STATISTICS)
        fisher_option = expect_choice(statistics["fisher_option"], _at(where, "fisher_option"), FISHER_OPTIONS)
        where = _at(path, "properties")
        properties: list[JointProperty] = []
        for index, item in enumerate(_list(data["properties"], where)):
            prop = read_property(item, _item(where, index))
            at = _item(where, index)
            if not prop.key.strip() or any(p.key == prop.key for p in properties):
                raise FieldError("joints.property_key", _at(at, "key"))
            if not prop.name.strip() or any(p.name.strip() == prop.name.strip() for p in properties):
                raise FieldError("joints.property_name", _at(at, "name"))
            properties.append(prop)
        if not properties:
            raise FieldError("joints.no_property", where)
        where = _at(path, "joints")
        joints = [read_joint(item, _item(where, i)) for i, item in enumerate(_list(data["joints"], where))]
        if len(joints) < MINIMUM_JOINTS:
            raise FieldError("joints.too_few", where, count=len(joints))
        keys = {p.key for p in properties}
        unknown = [i for i, joint in enumerate(joints) if joint.property not in keys]
        if unknown:
            missing = joints[unknown[0]].property
            users = [i + 1 for i in unknown if joints[i].property == missing]
            raise FieldError("joints.property_unknown", _at(_item(where, unknown[0]), "property"),
                             joints=joint_numbers(users), key=missing)
        combination = self._combination(data["combination"], _at(path, "combination"), len(joints))
        return Joints(tuple(joints), combination, tuple(properties), method, fisher_option)

    @staticmethod
    def _combination(data: Any, path: str, count: int) -> tuple[int, int, int]:
        numbers = [_whole(v) for v in data] if isinstance(data, list) else []
        if len(numbers) != 3 or None in numbers or len(set(numbers)) != 3 or not all(1 <= n <= count for n in numbers):
            raise FieldError("joints.combination", path, count=count)
        return tuple(numbers)

    def write(self, value: Joints) -> dict:
        return {"joints": [write_joint(j) for j in value.joints],
                "combination": list(value.combination),
                "properties": [write_property(p) for p in value.properties],
                "statistics": {"method": value.statistics, "fisher_option": value.fisher_option}}

    def fingerprint_data(self, value: Joints) -> list:
        # RF-14, RF-32: only the joints of the combination act, in the order of their roles, with the
        # strength of the model they use; names, colours, keys, the joints and properties no joint of the
        # combination uses and the parameters of the other models change no result; spec 007, RF-19: the water of
        # the type chosen; spec 010, RF-1: the continuity, when it is finite
        out = []
        scales = False
        for joint in value.chosen():
            prop = value.property_of(joint)
            limit = prop.continuity.limit()
            scales = scales or limit is not None
            out.append([joint.dip, joint.dip_direction, prop.model, list(prop.parameters[prop.model]), prop.waviness,
                        prop.water.acting()] + ([list(limit)] if limit is not None else []))
        if scales:  # R01-36: the search of the scaled wedge (``SCALE_SEARCH``)
            out.append({"scale_search": SCALE_SEARCH})
        return out


JOINTS = JointsPart()
