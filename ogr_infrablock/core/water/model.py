# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The water pressure of a joint property and the grid of pressures of the project, as values of the model
(spec 007, RF-1, RF-10, RF-19, RF-21; plan, «El agua es un campo de la propiedad de junta» and «La malla es una
parte nueva del modelo»).

A joint property has one type of water pressure and keeps the data of every type, as it keeps the parameters of
the three strength models (decision 1 of the spec): the constant pressure (kPa), the elevation of the water
table (m, a Y of the section), the distance of the phreatic surface above the roof end of a shaft (m) and
whether the pressure is nil on the boundary of the excavation. Only those of the type chosen act, and only they
are in the fingerprint.

The grid of pressures is one for the project (decision 10): the kind of its values (pore pressure in kPa, total
or pressure head in m), the method of interpolation and its points (x, y in the section, m; value). Two points
at the same place with different values are refused naming their rows (RF-21); with the same value they are one.
Whether the excavation drains (RF-23, decision 24): its boundary goes into the grid with zero pressure, and only the
methods of Chugh interpolate it (RF-24, decision 25).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project.sections import expect_bool, expect_choice, expect_number, expect_object

#: RF-1: the types of water pressure, by the key of the file and the API, in the order of the interface
NONE, CONSTANT, ELEVATION, SURFACE, GRID, DISTANCE, PLANE = (
    "none", "constant", "elevation", "surface", "grid", "distance", "plane")
TYPES = (NONE, CONSTANT, ELEVATION, SURFACE, GRID, DISTANCE, PLANE)
#: the name of each type, as the interface writes it (English texts of ``tr()``)
TYPE_TEXTS = {NONE: "No Water", CONSTANT: "Constant", ELEVATION: "Elevation", SURFACE: "Ground/Truncation Surface",
              GRID: "Pressure Grid", DISTANCE: "Distance Above Roof End", PLANE: "Ground/Truncation Plane"}
#: decision 2: the types of a tunnel and of a vertical shaft («none» and the constant one in both)
TUNNEL_TYPES = (NONE, CONSTANT, ELEVATION, SURFACE, GRID)
SHAFT_TYPES = (NONE, CONSTANT, DISTANCE, PLANE)
#: RF-5, decision 6: the types that take «zero pressure on the boundary»
ZERO_ON_BOUNDARY_TYPES = (ELEVATION, SURFACE, DISTANCE, PLANE)
#: RF-10: the kinds of value of the grid and the quantity of each (OGR-CoreBlock 012)
PORE_PRESSURE, TOTAL_HEAD, PRESSURE_HEAD = "pore_pressure", "total_head", "pressure_head"
KINDS = (PORE_PRESSURE, TOTAL_HEAD, PRESSURE_HEAD)
KIND_QUANTITIES = {PORE_PRESSURE: "stress", TOTAL_HEAD: "length", PRESSURE_HEAD: "length"}
#: RF-12: the methods of interpolation, in the order of the interface
METHODS = ("thin_plate_spline", "local_thin_plate_spline", "chugh", "modified_chugh", "delaunay",
           "inverse_distance", "linear_by_elevation")
#: the name of each method, as the interface and the report write it (English texts of ``tr()``)
METHOD_TEXTS = {"thin_plate_spline": "Thin plate spline", "local_thin_plate_spline": "Local thin plate spline",
                "chugh": "Chugh", "modified_chugh": "Modified Chugh", "delaunay": "Delaunay triangulation (linear)",
                "inverse_distance": "Inverse distance", "linear_by_elevation": "Linear by elevation"}
#: decision 10: what a new grid uses
DEFAULT_KIND = PORE_PRESSURE
DEFAULT_METHOD = "local_thin_plate_spline"
#: RF-24, decision 25: the methods that interpolate a grid with the boundary of a draining excavation. Only the
#: modified Chugh: the others, through the boundary at zero pressure, fall well below the pressure near it — Chugh's
#: own by its planes that extrapolate (down to the whole force of a joint less, against a closed form), the splines,
#: the inverse distance and the linear by elevation by more (R01-20)
DRAINED_METHODS = ("modified_chugh",)
#: as many points as a grid may have
MAX_POINTS = 20000
#: two points of the grid closer than this fraction of its size are at the same place
SAME_PLACE = 1e-9


def _at(path: str, key: str) -> str:
    return path + "." + key


def _item(path: str, index: int) -> str:
    return path + "[" + str(index) + "]"


@dataclass(frozen=True)
class WaterPressure:
    """The water pressure of a joint property (RF-1 to RF-5, RF-8): ``type`` one of :data:`TYPES`;
    ``pressure`` (kPa, the constant one), ``elevation`` (m, the Y of the water table in the section),
    ``distance`` (m, of the phreatic surface above the roof end of a shaft) and ``zero_on_boundary``."""

    type: str = NONE
    pressure: float = 0.0
    elevation: float = 0.0
    distance: float = 0.0
    zero_on_boundary: bool = False

    @property
    def zero(self) -> bool:
        """Whether the pressure is nil on the boundary: ticked and the type takes it (RF-5)."""

        return self.zero_on_boundary and self.type in ZERO_ON_BOUNDARY_TYPES

    def acting(self) -> dict:
        """The data of the type chosen, those that move a number (the fingerprint, RF-19)."""

        data: dict[str, Any] = {"type": self.type}
        if self.type == CONSTANT:
            data["pressure"] = self.pressure
        elif self.type == ELEVATION:
            data["elevation"] = self.elevation
        elif self.type == DISTANCE:
            data["distance"] = self.distance
        if self.type in ZERO_ON_BOUNDARY_TYPES:
            data["zero_on_boundary"] = self.zero_on_boundary
        return data


def read_water(data: Any, path: str) -> WaterPressure:
    data = expect_object(data, path, ("type", "pressure", "elevation", "distance", "zero_on_boundary"))
    kind = expect_choice(data["type"], _at(path, "type"), TYPES)
    pressure = expect_number(data["pressure"], _at(path, "pressure"))
    if pressure < 0.0:
        raise FieldError("field.at_least", _at(path, "pressure"), minimum=0)
    return WaterPressure(kind, pressure, expect_number(data["elevation"], _at(path, "elevation")),
                         expect_number(data["distance"], _at(path, "distance")),
                         expect_bool(data["zero_on_boundary"], _at(path, "zero_on_boundary")))


def write_water(value: WaterPressure) -> dict:
    return {"type": value.type, "pressure": value.pressure, "elevation": value.elevation,
            "distance": value.distance, "zero_on_boundary": value.zero_on_boundary}


# ------------------------------------------------------------ the grid (RF-10, RF-21)


@dataclass(frozen=True)
class PressureGrid:
    """The grid of pressures: ``kind`` of its values (:data:`KINDS`), ``method`` of interpolation
    (:data:`METHODS`), ``points``, (x, y, value) in m and kPa or m (as the kind says), and ``drained``: the
    excavation drains, its boundary is in the grid with zero pressure (RF-23)."""

    kind: str = DEFAULT_KIND
    method: str = DEFAULT_METHOD
    points: tuple[tuple[float, float, float], ...] = ()
    drained: bool = False

    @property
    def count(self) -> int:
        return len(self.points)


def same_places(points) -> tuple[list[tuple[int, int]], list[int]]:
    """RF-21: the pairs of rows (from 0) at the same place with different values, and the rows that repeat an
    earlier one with the same value (to be left out)."""

    if not points:
        return [], []
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    size = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    tol = SAME_PLACE * max(size, 1.0)
    seen: dict[tuple[int, int], list[int]] = {}
    clashes, repeats = [], []
    cell = max(tol, 1e-300)
    for row, (x, y, value) in enumerate(points):
        key = (round(x / cell), round(y / cell))
        twin = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for other in seen.get((key[0] + dx, key[1] + dy), ()):
                    ox, oy, _ = points[other]
                    if math.hypot(x - ox, y - oy) <= tol:
                        twin = other
                        break
                if twin is not None:
                    break
            if twin is not None:
                break
        if twin is None:
            seen.setdefault(key, []).append(row)
        elif points[twin][2] == value:
            repeats.append(row)
        else:
            clashes.append((twin, row))
    return clashes, repeats


def grid_of(kind: str, method: str, points, path: str = "water.grid", drained: bool = False) -> PressureGrid:
    """A grid from what a file or the API gives: the points are checked (three finite numbers each), two at the
    same place with different values are refused by their rows (RF-21), and one that repeats another with its
    value is left out; a draining excavation takes a method of :data:`DRAINED_METHODS` (RF-24)."""

    where = _at(path, "points")
    if not isinstance(points, (list, tuple)):
        raise FieldError("water.points", where)
    if len(points) > MAX_POINTS:
        raise FieldError("water.too_many", where, count=len(points), limit=MAX_POINTS)
    read = []
    for row, point in enumerate(points):
        at = _item(where, row)
        if not isinstance(point, (list, tuple)) or len(point) != 3:
            raise FieldError("water.point", at)
        read.append(tuple(expect_number(v, _item(at, k)) for k, v in enumerate(point)))
    clashes, repeats = same_places(read)
    if clashes:
        first, second = clashes[0]
        raise FieldError("water.same_place", _item(where, second), first=first + 1, second=second + 1)
    left_out = set(repeats)
    kept = tuple(p for row, p in enumerate(read) if row not in left_out)
    kind = expect_choice(kind, _at(path, "kind"), KINDS)
    method = expect_choice(method, _at(path, "method"), METHODS)
    drained = expect_bool(drained, _at(path, "drained"))
    if drained and method not in DRAINED_METHODS:
        raise FieldError("water.drained_method", _at(path, "method"), found=method,
                         allowed=", ".join(DRAINED_METHODS))
    return PressureGrid(kind, method, kept, drained)


def zero_values(kind: str, y) -> np.ndarray:
    """RF-23: the value of the kind ``kind`` that is zero pressure at the elevations ``y`` (m): the elevation itself
    for a total head (h = y: u = γw·(h − y) = 0), 0 for a pore pressure or a pressure head."""

    y = np.asarray(y, dtype=float)
    return y.copy() if kind == TOTAL_HEAD else np.zeros_like(y)


@dataclass(frozen=True)
class Water:
    """The part ``water`` of the model: the grid of pressures (RF-10)."""

    grid: PressureGrid = PressureGrid()


class WaterPart:
    """The grid as a registered part of the project model (version 7 of the format; ``drained`` since version 16,
    decision 24), internal units::

        {"grid": {"kind": "pore_pressure", "method": "local_thin_plate_spline", "points": [[x, y, v], …],
                  "drained": false}}

    An older file takes the default: a grid without points (RF-19), and one of a version before 16 a grid whose
    excavation does not drain (``fileformat``)."""

    key = "water"
    since = 7

    def default(self) -> Water:
        return Water()

    def read(self, data: Any, path: str) -> Water:
        data = expect_object(data, path, ("grid",))
        where = _at(path, "grid")
        grid = expect_object(data["grid"], where, ("kind", "method", "points", "drained"))
        return Water(grid_of(grid["kind"], grid["method"], grid["points"], where, grid["drained"]))

    def write(self, value: Water) -> dict:
        grid = value.grid
        return {"grid": {"kind": grid.kind, "method": grid.method, "points": [list(p) for p in grid.points],
                         "drained": grid.drained}}

    def fingerprint_data(self, value: Water) -> dict:
        """The grid as written; ``drained`` only when ticked, so that a grid of before keeps its fingerprint and its
        results (decision 24)."""

        data = self.write(value)
        if not value.grid.drained:
            del data["grid"]["drained"]
        return data


WATER = WaterPart()
