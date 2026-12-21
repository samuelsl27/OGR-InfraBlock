# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The support of the excavation as a part of the model (spec 009, RF-5, RF-12, RF-13, RF-15 to RF-18, RF-31, RF-32;
plan, «El sostenimiento es una parte nueva del modelo»).

The bolt and shotcrete properties and what is installed: on the perimeter, bolt patterns between two points of the
section, spot bolts, shotcrete layers and pressures; at the ends, bolt patterns on a grid, spot bolts, the shotcrete
layers and the pressure of both faces. The points on the perimeter are kept as (x, y) and projected on the section of
the moment when it is used (decision 4 of the spec), so that the support survives an edit of the vertices.

A bolt property keeps the six parameters of each of the seven types of OGR-CoreBlock 008 (``support.BOLT_TYPES``),
as its common editor does; the bonded length «the whole bolt», infinite in the core, is ``None`` here (the model
keeps no infinite: spec 001, RF-7). Bolts and shotcrete are always passive (decision 17); a pressure is active or
passive. Names and colours move no number: they are out of the fingerprint.

Units: forces kN, bond strength kN/m, pressures and strengths kPa, lengths m, unit weights kN/m³, angles degrees.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np
from ogr_coreblock.support import BOLT_TYPES, BoltType, EfficiencyMethod

from ogr_infrablock.core.excavation.model import at_least_zero, between, normalized_trend, positive
from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.project.sections import (
    _type_name,
    expect_bool,
    expect_choice,
    expect_number,
    expect_object,
    expect_text,
)

#: the key of each bolt type in the file, the API and the interface (OGR-CoreBlock 008 names them)
TYPE_KEYS: dict[BoltType, str] = {kind: info.key for kind, info in BOLT_TYPES.items()}
KIND_OF: dict[str, BoltType] = {key: kind for kind, key in TYPE_KEYS.items()}
#: the efficiency methods, by their key (RF-31; OGR-CoreBlock 008, RF-12)
EFFICIENCY_KEYS: dict[str, EfficiencyMethod] = {"cosine": EfficiencyMethod.COSINE,
                                                "linear": EfficiencyMethod.LINEAR,
                                                "binary": EfficiencyMethod.BINARY}
#: RF-6, RF-12: the orientations of a bolt on the perimeter, and those of a spot bolt (no radial one)
ORIENTATIONS = ("normal", "trend_plunge", "angle_x", "drilling_point")
SPOT_ORIENTATIONS = ("normal", "trend_plunge", "angle_x")
#: RF-13, RF-15: the orientations of a bolt at an end
END_ORIENTATIONS = ("normal", "trend_plunge")
#: RF-15: to which ends an end pattern applies
END_CHOICES = ("both", "near", "far")
ENDS = ("near", "far")
#: the kinds of installed support, by their key in the file and the API (RF-33)
KINDS = ("patterns", "spot_bolts", "shotcrete_layers", "pressures", "end_patterns", "end_spot_bolts")
#: the defaults of the dialogues of the reference program (captures 059 and its help, spec RF-5, RF-12, RF-15, RF-18)
PATTERN_LENGTH, SPOT_LENGTH, END_PATTERN_LENGTH = 2.0, 2.0, 1.0
IN_PLANE, OUT_OF_PLANE, END_SPACING = 1.5, 2.5, 1.0
PRESSURE = 100.0
#: a bolt blue and a shotcrete ochre: as the reference colours them (blue bolts, its capture 056). Not 3:1 on both
#: canvases (R01-28: the blue has 2.49 on the dark one, the ochre 2.32 on the light one): the window draws a datum of
#: colour at 3:1 (spec 001, decision 59, ``gui.wedge_colours.shown_colour``) and the datum stays as it is
BOLT_COLOUR = "#1f4fd8"
SHOTCRETE_COLOUR = "#c9a227"
_COLOUR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _at(path: str, key: str | int) -> str:
    return f"{path}[{key}]" if isinstance(key, int) else f"{path}.{key}"


Point = tuple[float, float]


# ------------------------------------------------------------ the properties (RF-31)


def _default_parameters() -> tuple[tuple[float, ...], ...]:
    """The six parameters of each type, in the order of :class:`BoltType`, bonded length None (whole)."""

    rows = []
    for kind in BoltType:
        values = list(BOLT_TYPES[kind].defaults)
        rows.append(tuple(None if (i == 4 and math.isinf(v)) else float(v) for i, v in enumerate(values)))
    return tuple(rows)


@dataclass(frozen=True)
class BoltProperty:
    """A bolt property: ``key``, ``name``, ``colour``, its ``kind``, the six ``parameters`` of every type (in the
    order of :class:`BoltType`, the bonded length None for the whole bolt), the ``table`` distance (m) – capacity
    (kN) of a user-defined bolt, whether it uses its orientation ``efficiency`` (and the ``method``) and its shear
    capacity (``use_shear``). Always passive (decision 17)."""

    key: str = "bolt1"
    name: str = "Bolt Property 1"
    colour: str = BOLT_COLOUR
    kind: BoltType = BoltType.MECHANICAL
    parameters: tuple[tuple[float | None, ...], ...] = field(default_factory=_default_parameters)
    table: tuple[tuple[float, float], ...] = ()
    use_efficiency: bool = True
    method: EfficiencyMethod = EfficiencyMethod.COSINE
    use_shear: bool = False

    def values(self) -> np.ndarray:
        """The six parameters of its type as OGR-CoreBlock takes them (the bonded length infinite for None)."""

        row = self.parameters[list(BoltType).index(self.kind)]
        return np.array([math.inf if v is None else v for v in row], dtype=float)

    def table_array(self, rows: int) -> np.ndarray:
        out = np.full((max(rows, 2), 2), np.nan)
        if self.table:
            out[:len(self.table)] = self.table
        return out

    @property
    def efficiency_method(self) -> EfficiencyMethod:
        return self.method if self.use_efficiency else EfficiencyMethod.NONE


@dataclass(frozen=True)
class ShotcreteProperty:
    """A shotcrete property: ``key``, ``name``, ``colour``, ``thickness`` (m), shear ``strength`` (kPa) and
    ``unit_weight`` (kN/m³); the defaults of OGR-CoreBlock 008 (1 MPa, 10 cm, 26 kN/m³)."""

    key: str = "shotcrete1"
    name: str = "Shotcrete Property 1"
    colour: str = SHOTCRETE_COLOUR
    thickness: float = 0.1
    strength: float = 1000.0
    unit_weight: float = 26.0


# ------------------------------------------------------------ what is installed (RF-5, RF-12, RF-13, RF-15–RF-18)


@dataclass(frozen=True)
class Orientation:
    """How a bolt points (RF-6, decisions 6 and 7): ``kind`` one of :data:`ORIENTATIONS`; ``trend`` and ``plunge``
    local (degrees), the ``angle`` with the local X axis (degrees, anticlockwise) and the drilling ``point``; each
    used only by its kind."""

    kind: str = "normal"
    trend: float = 0.0
    plunge: float = 0.0
    angle: float = 0.0
    point: Point = (0.0, 0.0)


@dataclass(frozen=True)
class Pattern:
    """A bolt pattern on the perimeter (RF-5 to RF-8)."""

    property: str = "bolt1"
    length: float = PATTERN_LENGTH
    orientation: Orientation = field(default_factory=Orientation)
    out_of_plane_angle: float = 0.0
    in_plane_spacing: float = IN_PLANE
    out_of_plane_spacing: float = OUT_OF_PLANE
    offset: float = 0.0
    start: Point = (0.0, 0.0)
    end: Point = (0.0, 0.0)


@dataclass(frozen=True)
class SpotBolt:
    """A spot bolt on the perimeter (RF-12): its ``point`` on the section, its ``offset`` z along the axis."""

    property: str = "bolt1"
    length: float = SPOT_LENGTH
    orientation: Orientation = field(default_factory=Orientation)
    out_of_plane_angle: float = 0.0
    offset: float = 0.0
    point: Point = (0.0, 0.0)


@dataclass(frozen=True)
class ShotcreteLayer:
    """A shotcrete layer on the perimeter, from ``start`` to ``end`` anticlockwise (RF-17)."""

    property: str = "shotcrete1"
    start: Point = (0.0, 0.0)
    end: Point = (0.0, 0.0)


@dataclass(frozen=True)
class Pressure:
    """A support pressure on the perimeter (RF-18): ``magnitude`` (kPa), ``active`` (else passive), on the whole
    perimeter or from ``start`` to ``end`` anticlockwise."""

    magnitude: float = PRESSURE
    active: bool = False
    whole: bool = False
    start: Point = (0.0, 0.0)
    end: Point = (0.0, 0.0)


@dataclass(frozen=True)
class EndPattern:
    """A bolt pattern at the ends (RF-15): a grid of ``horizontal_spacing`` × ``vertical_spacing`` (local X, Y) through
    ``point``, on ``ends`` (both, near or far)."""

    property: str = "bolt1"
    length: float = END_PATTERN_LENGTH
    orientation: Orientation = field(default_factory=Orientation)
    horizontal_spacing: float = END_SPACING
    vertical_spacing: float = END_SPACING
    ends: str = "both"
    point: Point = (0.0, 0.0)


@dataclass(frozen=True)
class EndSpotBolt:
    """A spot bolt at an end (RF-13): its ``end`` and its ``point`` inside the section."""

    end: str = "near"
    property: str = "bolt1"
    length: float = SPOT_LENGTH
    orientation: Orientation = field(default_factory=Orientation)
    point: Point = (0.0, 0.0)


@dataclass(frozen=True)
class EndPressure:
    """The pressure on the exposed face of both end wedges (RF-16)."""

    applied: bool = False
    magnitude: float = PRESSURE
    active: bool = False


@dataclass(frozen=True)
class Support:
    """The part ``support`` of the model (RF-31, RF-32)."""

    bolt_properties: tuple[BoltProperty, ...] = (BoltProperty(),)
    shotcrete_properties: tuple[ShotcreteProperty, ...] = (ShotcreteProperty(),)
    patterns: tuple[Pattern, ...] = ()
    spot_bolts: tuple[SpotBolt, ...] = ()
    shotcrete_layers: tuple[ShotcreteLayer, ...] = ()
    pressures: tuple[Pressure, ...] = ()
    end_patterns: tuple[EndPattern, ...] = ()
    end_spot_bolts: tuple[EndSpotBolt, ...] = ()
    end_shotcrete: tuple[str, ...] = ()
    end_pressure: EndPressure = field(default_factory=EndPressure)

    def bolt(self, key: str) -> BoltProperty:
        return next(p for p in self.bolt_properties if p.key == key)

    def shotcrete(self, key: str) -> ShotcreteProperty:
        return next(p for p in self.shotcrete_properties if p.key == key)

    def items(self, kind: str) -> tuple:
        return getattr(self, kind)

    def with_items(self, kind: str, items) -> "Support":
        return replace(self, **{kind: tuple(items)})

    def installed(self) -> bool:
        """Whether any support is installed (an end pressure applied counts)."""

        return any(self.items(kind) for kind in KINDS) or bool(self.end_shotcrete) or self.end_pressure.applied

    def perimeter_installed(self) -> bool:
        return any(self.items(kind) for kind in KINDS[:4])

    def end_installed(self) -> bool:
        return bool(self.end_patterns or self.end_spot_bolts or self.end_shotcrete) or self.end_pressure.applied

    def without_installed(self) -> "Support":
        """Spec 002, RF-15 (decision 22): the properties without what is installed."""

        return Support(self.bolt_properties, self.shotcrete_properties)

    def used_bolts(self) -> set[str]:
        return {item.property for kind in ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts")
                for item in self.items(kind)}

    def used_shotcrete(self) -> set[str]:
        return {layer.property for layer in self.shotcrete_layers} | set(self.end_shotcrete)


# ------------------------------------------------------------ reading and writing (RF-32)


def _colour(data: Any, path: str) -> str:
    colour = expect_text(data, path)
    if not _COLOUR.match(colour):
        raise FieldError("joints.colour", path)
    return colour


def _point(data: Any, path: str) -> Point:
    if not isinstance(data, list) or len(data) != 2:
        raise FieldError("support.point", path)
    return (expect_number(data[0], _at(path, 0)), expect_number(data[1], _at(path, 1)))


def _list(data: Any, path: str) -> list:
    if not isinstance(data, list):
        raise FieldError("field.type", path, expected=Term(TYPE_NAMES[list]), found=_type_name(data))
    return data


def _parameters(data: Any, path: str) -> tuple:
    data = expect_object(data, path, tuple(TYPE_KEYS.values()))
    rows = []
    for kind in BoltType:
        key = TYPE_KEYS[kind]
        where = _at(path, key)
        row = data[key]
        if not isinstance(row, list) or len(row) != 6:
            raise FieldError("support.parameters", where)
        values = []
        for i, value in enumerate(row):
            if i == 4 and value is None:
                values.append(None)
            else:
                values.append(at_least_zero(value, _at(where, i)))
        rows.append(tuple(values))
    return tuple(rows)


def _table(data: Any, path: str) -> tuple:
    rows = []
    for i, row in enumerate(_list(data, path)):
        d, c = _point(row, _at(path, i))
        rows.append((d, c))
    return tuple(rows)


def _bolt_property(data: Any, path: str) -> BoltProperty:
    data = expect_object(data, path, ("key", "name", "colour", "type", "parameters", "table", "use_efficiency",
                                      "efficiency", "use_shear"))
    return BoltProperty(expect_text(data["key"], _at(path, "key")), expect_text(data["name"], _at(path, "name")),
                        _colour(data["colour"], _at(path, "colour")),
                        KIND_OF[expect_choice(data["type"], _at(path, "type"), tuple(KIND_OF))],
                        _parameters(data["parameters"], _at(path, "parameters")),
                        _table(data["table"], _at(path, "table")),
                        expect_bool(data["use_efficiency"], _at(path, "use_efficiency")),
                        EFFICIENCY_KEYS[expect_choice(data["efficiency"], _at(path, "efficiency"),
                                                      tuple(EFFICIENCY_KEYS))],
                        expect_bool(data["use_shear"], _at(path, "use_shear")))


def _shotcrete_property(data: Any, path: str) -> ShotcreteProperty:
    data = expect_object(data, path, ("key", "name", "colour", "thickness", "strength", "unit_weight"))
    return ShotcreteProperty(expect_text(data["key"], _at(path, "key")), expect_text(data["name"], _at(path, "name")),
                             _colour(data["colour"], _at(path, "colour")),
                             positive(data["thickness"], _at(path, "thickness")),
                             at_least_zero(data["strength"], _at(path, "strength")),
                             at_least_zero(data["unit_weight"], _at(path, "unit_weight")))


_ORIENTATION_KEYS = ("kind", "trend", "plunge", "angle", "point")


def _orientation(data: Any, path: str, allowed: tuple[str, ...]) -> Orientation:
    data = expect_object(data, path, _ORIENTATION_KEYS)
    return Orientation(expect_choice(data["kind"], _at(path, "kind"), allowed),
                       normalized_trend(expect_number(data["trend"], _at(path, "trend"))),
                       between(data["plunge"], _at(path, "plunge"), -90.0, 90.0),
                       expect_number(data["angle"], _at(path, "angle")) % 360.0,
                       _point(data["point"], _at(path, "point")))


def _angle(data: Any, path: str) -> float:
    return between(data, path, -90.0, 90.0)


def _pattern(data: Any, path: str) -> Pattern:
    keys = ("property", "length", "orientation", "out_of_plane_angle", "in_plane_spacing", "out_of_plane_spacing",
            "offset", "start", "end")
    data = expect_object(data, path, keys)
    return Pattern(expect_text(data["property"], _at(path, "property")), positive(data["length"], _at(path, "length")),
                   _orientation(data["orientation"], _at(path, "orientation"), ORIENTATIONS),
                   _angle(data["out_of_plane_angle"], _at(path, "out_of_plane_angle")),
                   positive(data["in_plane_spacing"], _at(path, "in_plane_spacing")),
                   positive(data["out_of_plane_spacing"], _at(path, "out_of_plane_spacing")),
                   expect_number(data["offset"], _at(path, "offset")),
                   _point(data["start"], _at(path, "start")), _point(data["end"], _at(path, "end")))


def _spot_bolt(data: Any, path: str) -> SpotBolt:
    data = expect_object(data, path, ("property", "length", "orientation", "out_of_plane_angle", "offset", "point"))
    return SpotBolt(expect_text(data["property"], _at(path, "property")), positive(data["length"], _at(path, "length")),
                    _orientation(data["orientation"], _at(path, "orientation"), SPOT_ORIENTATIONS),
                    _angle(data["out_of_plane_angle"], _at(path, "out_of_plane_angle")),
                    expect_number(data["offset"], _at(path, "offset")), _point(data["point"], _at(path, "point")))


def _layer(data: Any, path: str) -> ShotcreteLayer:
    data = expect_object(data, path, ("property", "start", "end"))
    return ShotcreteLayer(expect_text(data["property"], _at(path, "property")),
                          _point(data["start"], _at(path, "start")), _point(data["end"], _at(path, "end")))


def _pressure(data: Any, path: str) -> Pressure:
    data = expect_object(data, path, ("magnitude", "active", "whole", "start", "end"))
    return Pressure(positive(data["magnitude"], _at(path, "magnitude")), expect_bool(data["active"], _at(path, "active")),
                    expect_bool(data["whole"], _at(path, "whole")), _point(data["start"], _at(path, "start")),
                    _point(data["end"], _at(path, "end")))


def _end_pattern(data: Any, path: str) -> EndPattern:
    keys = ("property", "length", "orientation", "horizontal_spacing", "vertical_spacing", "ends", "point")
    data = expect_object(data, path, keys)
    return EndPattern(expect_text(data["property"], _at(path, "property")),
                      positive(data["length"], _at(path, "length")),
                      _orientation(data["orientation"], _at(path, "orientation"), END_ORIENTATIONS),
                      positive(data["horizontal_spacing"], _at(path, "horizontal_spacing")),
                      positive(data["vertical_spacing"], _at(path, "vertical_spacing")),
                      expect_choice(data["ends"], _at(path, "ends"), END_CHOICES),
                      _point(data["point"], _at(path, "point")))


def _end_spot_bolt(data: Any, path: str) -> EndSpotBolt:
    data = expect_object(data, path, ("end", "property", "length", "orientation", "point"))
    return EndSpotBolt(expect_choice(data["end"], _at(path, "end"), ENDS),
                       expect_text(data["property"], _at(path, "property")),
                       positive(data["length"], _at(path, "length")),
                       _orientation(data["orientation"], _at(path, "orientation"), END_ORIENTATIONS),
                       _point(data["point"], _at(path, "point")))


def _end_pressure(data: Any, path: str) -> EndPressure:
    data = expect_object(data, path, ("applied", "magnitude", "active"))
    return EndPressure(expect_bool(data["applied"], _at(path, "applied")),
                       positive(data["magnitude"], _at(path, "magnitude")),
                       expect_bool(data["active"], _at(path, "active")))


READERS = {"patterns": _pattern, "spot_bolts": _spot_bolt, "shotcrete_layers": _layer, "pressures": _pressure,
           "end_patterns": _end_pattern, "end_spot_bolts": _end_spot_bolt}
_KEYS = ("bolt_properties", "shotcrete_properties") + KINDS + ("end_shotcrete", "end_pressure")


def read_item(kind: str, data: Any, path: str):
    """One installed item of ``kind`` (:data:`KINDS`) as the file and the API write it."""

    return READERS[kind](data, path)


def _unique(keys: list[str], path: str, code: str) -> None:
    seen = set()
    for i, key in enumerate(keys):
        if key in seen or not key:
            raise FieldError(code, _at(path, i))
        seen.add(key)


def check_properties(value: Support, path: str = "support") -> None:
    """RF-31: at least one property of each, keys of their own, and every item using one that exists."""

    if not value.bolt_properties:
        raise FieldError("support.no_bolt_property", _at(path, "bolt_properties"))
    if not value.shotcrete_properties:
        raise FieldError("support.no_shotcrete_property", _at(path, "shotcrete_properties"))
    _unique([p.key for p in value.bolt_properties], _at(path, "bolt_properties"), "support.property_key")
    _unique([p.key for p in value.shotcrete_properties], _at(path, "shotcrete_properties"), "support.property_key")
    bolts = {p.key for p in value.bolt_properties}
    shotcretes = {p.key for p in value.shotcrete_properties}
    for kind in ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts"):
        for i, item in enumerate(value.items(kind)):
            if item.property not in bolts:
                raise FieldError("support.unknown_property", _at(_at(_at(path, kind), i), "property"),
                                 key=item.property)
    for i, layer in enumerate(value.shotcrete_layers):
        if layer.property not in shotcretes:
            raise FieldError("support.unknown_property", _at(_at(_at(path, "shotcrete_layers"), i), "property"),
                             key=layer.property)
    for i, key in enumerate(value.end_shotcrete):
        if key not in shotcretes:
            raise FieldError("support.unknown_property", _at(_at(path, "end_shotcrete"), i), key=key)


def read_support(data: Any, path: str) -> Support:
    data = expect_object(data, path, _KEYS)
    items = {kind: tuple(read_item(kind, item, _at(_at(path, kind), i))
                         for i, item in enumerate(_list(data[kind], _at(path, kind)))) for kind in KINDS}
    value = Support(
        tuple(_bolt_property(item, _at(_at(path, "bolt_properties"), i))
              for i, item in enumerate(_list(data["bolt_properties"], _at(path, "bolt_properties")))),
        tuple(_shotcrete_property(item, _at(_at(path, "shotcrete_properties"), i))
              for i, item in enumerate(_list(data["shotcrete_properties"], _at(path, "shotcrete_properties")))),
        end_shotcrete=tuple(expect_text(key, _at(_at(path, "end_shotcrete"), i))
                            for i, key in enumerate(_list(data["end_shotcrete"], _at(path, "end_shotcrete")))),
        end_pressure=_end_pressure(data["end_pressure"], _at(path, "end_pressure")), **items)
    check_properties(value, path)
    return value


def write_orientation(value: Orientation) -> dict:
    return {"kind": value.kind, "trend": value.trend, "plunge": value.plunge, "angle": value.angle,
            "point": list(value.point)}


def write_item(item) -> dict:
    """An installed item as the file and the API write it."""

    out = {}
    for key, value in item.__dict__.items():
        if isinstance(value, Orientation):
            out[key] = write_orientation(value)
        elif isinstance(value, tuple):
            out[key] = list(value)
        else:
            out[key] = value
    return out


def write_bolt_property(value: BoltProperty) -> dict:
    return {"key": value.key, "name": value.name, "colour": value.colour, "type": TYPE_KEYS[value.kind],
            "parameters": {TYPE_KEYS[kind]: list(row) for kind, row in zip(BoltType, value.parameters)},
            "table": [list(row) for row in value.table], "use_efficiency": value.use_efficiency,
            "efficiency": next(k for k, m in EFFICIENCY_KEYS.items() if m == value.method),
            "use_shear": value.use_shear}


def write_shotcrete_property(value: ShotcreteProperty) -> dict:
    return {"key": value.key, "name": value.name, "colour": value.colour, "thickness": value.thickness,
            "strength": value.strength, "unit_weight": value.unit_weight}


def read_bolt_property(data: Any, path: str) -> BoltProperty:
    return _bolt_property(data, path)


def read_shotcrete_property(data: Any, path: str) -> ShotcreteProperty:
    return _shotcrete_property(data, path)


def read_end_pressure(data: Any, path: str) -> EndPressure:
    return _end_pressure(data, path)


class SupportPart:
    """The support as a registered part of the project model (version 9 of the format), internal units: see the plan,
    «Modelo de datos». An older file takes the default: the two default properties, nothing installed (RF-32)."""

    key = "support"
    since = 9

    def default(self) -> Support:
        return Support()

    def read(self, data: Any, path: str) -> Support:
        return read_support(data, path)

    @staticmethod
    def write(value: Support) -> dict:
        out = {"bolt_properties": [write_bolt_property(p) for p in value.bolt_properties],
               "shotcrete_properties": [write_shotcrete_property(p) for p in value.shotcrete_properties]}
        for kind in KINDS:
            out[kind] = [write_item(item) for item in value.items(kind)]
        out["end_shotcrete"] = list(value.end_shotcrete)
        out["end_pressure"] = {"applied": value.end_pressure.applied, "magnitude": value.end_pressure.magnitude,
                               "active": value.end_pressure.active}
        return out

    def fingerprint_data(self, value: Support) -> dict:
        """Names and colours move no number (decision 15)."""

        written = self.write(value)
        for key in ("bolt_properties", "shotcrete_properties"):
            for item in written[key]:
                del item["name"], item["colour"]
        return written


SUPPORT = SupportPart()
