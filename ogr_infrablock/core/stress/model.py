# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The field stress and its settings as a part of the model (spec 008, RF-2 to RF-6, RF-9, RF-16, RF-21; plan, «El
campo es una parte nueva del modelo» and «El tensor de un campo»).

Whether the stresses are used, the type of the initial field and the data of both types (the model keeps them, as
the joint properties keep the parameters of every strength model): a constant field by its principal stresses
(compression positive, kPa) and the trend and plunge of σ1 and σ3, σ2 perpendicular to both; a gravitational one
by the elevation of the ground (a Y of the section), the trend of the major horizontal stress and the ratios of the
horizontal stresses to the vertical one. And the settings of the stress analysis: Poisson's ratio of the rock mass,
the number of boundary elements, the number of sample points (triangles) of each joint face and whether only the
factor of safety with stresses is given. Only the data that move a number are in the fingerprint.

A field that is not one is refused by the path of the datum that fails (RF-5): σ1 ≥ σ2 ≥ σ3; the lines of σ1 and
σ3 perpendicular within 0.5° unless the field is hydrostatic; K_H ≥ K_h ≥ 0.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from ogr_coreblock.orientation import line_vector

from ogr_infrablock.core.excavation.model import at_least_zero, between, normalized_trend
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project.sections import expect_bool, expect_choice, expect_number, expect_object

#: RF-3: the types of field, by the key of the file and the API, in the order of the interface
CONSTANT, GRAVITATIONAL = "constant", "gravitational"
TYPES = (CONSTANT, GRAVITATIONAL)
#: the name of each type, as the interface writes it (English texts of ``tr()``)
TYPE_TEXTS = {CONSTANT: "Constant", GRAVITATIONAL: "Gravitational"}
#: RF-5: how far from 90° the lines of σ1 and σ3 may be (degrees)
PERPENDICULAR_TOLERANCE = 0.5
#: RF-9, RF-12: the ranges of the number of boundary elements and of sample points of a joint face (plan, «Riesgos»)
ELEMENTS_RANGE = (20, 1000)
SAMPLE_POINTS_RANGE = (10, 5000)
#: RF-9: Poisson's ratio of the rock mass, in [0, 0.5)
POISSON_RANGE = (0.0, 0.5)
_CONSTANT_KEYS = ("sigma1", "sigma1_trend", "sigma1_plunge", "sigma2", "sigma3", "sigma3_trend", "sigma3_plunge")
_GRAVITATIONAL_KEYS = ("ground_elevation", "major_trend", "major_ratio", "minor_ratio")
_KEYS = ("use", "type", "constant", "gravitational", "poisson", "elements", "sample_points", "stressed_only",
         "pressures_as_boundary")
#: R01-22 of the first review (spec 008, decision 28): the revision of the required pressure with «only stressed» (the
#: larger of that without the stress and that which brings the stressed factor of safety to the design one, since
#: 2026-12-21), in the fingerprint of the stress part when the stresses are used and the box is ticked: results kept
#: before it no longer belong to the model (spec 001, RF-12); unticked, the fingerprint does not change
STRESSED_PRESSURE = 2
#: R01-23 of the first review (spec 008, decisions 29 and 30): the revision of the strength of the joints with the field
#: stress (none where they open, neither in shear nor in tension, since 2026-12-23), in the fingerprint of the stress
#: part when the stresses are used
OPENED_JOINTS = 3


def _at(path: str, key: str) -> str:
    return path + "." + key


@dataclass(frozen=True)
class Principal:
    """RF-4: a constant field: σ1, σ2, σ3 in kPa, compression positive; trend and plunge of σ1 and σ3 in degrees
    (decision 2 of the spec: 1 MPa each, σ1 000/90 and σ3 090/00)."""

    sigma1: float = 1000.0
    sigma1_trend: float = 0.0
    sigma1_plunge: float = 90.0
    sigma2: float = 1000.0
    sigma3: float = 1000.0
    sigma3_trend: float = 90.0
    sigma3_plunge: float = 0.0

    @property
    def hydrostatic(self) -> bool:
        return self.sigma1 == self.sigma3


@dataclass(frozen=True)
class Gravitational:
    """RF-6: a gravitational field: the elevation of the ground (m, a Y of the section), the trend of the major
    horizontal stress (degrees) and the ratios K_H = σH/σv and K_h = σh/σv."""

    ground_elevation: float = 0.0
    major_trend: float = 0.0
    major_ratio: float = 1.0
    minor_ratio: float = 1.0


@dataclass(frozen=True)
class FieldStress:
    """The part ``stress`` of the model: whether the stresses are ``use``\\ d (RF-2), the ``type`` of the field
    (RF-3) and the data of both types (RF-4, RF-6), ``poisson`` (ν), ``elements`` (RF-9), ``sample_points`` (RF-12)
    and ``stressed_only`` (RF-16)."""

    use: bool = False
    type: str = CONSTANT
    constant: Principal = field(default_factory=Principal)
    gravitational: Gravitational = field(default_factory=Gravitational)
    poisson: float = 0.25
    elements: int = 200
    sample_points: int = 200
    stressed_only: bool = False
    #: spec 009, RF-29: the pressures of the perimeter support act on the boundary of the stress analysis
    pressures_as_boundary: bool = True

    def acting(self) -> dict:
        """The data that move a number (the fingerprint, decision 19): only ``use`` when they are not used."""

        if not self.use:
            return {"use": False}
        written = StressPart.write(self)
        other = GRAVITATIONAL if self.type == CONSTANT else CONSTANT
        del written[other]
        return written


# ------------------------------------------------------------ the tensor of a field (RF-4, RF-6)


def _line(trend: float, plunge: float) -> np.ndarray:
    return np.asarray(line_vector(trend, plunge).vector, dtype=float).reshape(3)


def angle_between(principal: Principal) -> float:
    """The angle (degrees, 0 to 90) between the lines of σ1 and σ3."""

    cosine = abs(float(_line(principal.sigma1_trend, principal.sigma1_plunge)
                       @ _line(principal.sigma3_trend, principal.sigma3_plunge)))
    return math.degrees(math.acos(min(1.0, cosine)))


def principal_tensor(principal: Principal) -> np.ndarray:
    """RF-4: the tensor (3, 3) of a constant field in the global axes x East, y North, z up, kPa, compression
    positive: Σ σᵢ vᵢ vᵢᵀ with v₁ and v₃ the lines of σ1 and σ3 (trend, plunge; OGR-CoreBlock 002, ``line_vector``),
    v₃ made exactly perpendicular to v₁ (Gram-Schmidt: they are within 0.5°, RF-5) and v₂ = v₃ × v₁."""

    v1 = _line(principal.sigma1_trend, principal.sigma1_plunge)
    v3 = _line(principal.sigma3_trend, principal.sigma3_plunge)
    v3 = v3 - (v3 @ v1) * v1
    size = float(np.linalg.norm(v3))
    if size < 1e-12:  # the same line: only possible for a hydrostatic field, where it does not matter
        v3 = np.cross(v1, [1.0, 0.0, 0.0] if abs(v1[0]) < 0.9 else [0.0, 1.0, 0.0])
        size = float(np.linalg.norm(v3))
    v3 = v3 / size
    v2 = np.cross(v3, v1)
    return (principal.sigma1 * np.outer(v1, v1) + principal.sigma2 * np.outer(v2, v2)
            + principal.sigma3 * np.outer(v3, v3))


def gravitational_unit(gravitational: Gravitational) -> np.ndarray:
    """RF-6: the tensor (3, 3) of a gravitational field per unit of vertical stress, in the global axes: K_H along
    the trend of the major horizontal stress, K_h across it, 1 vertically (the help of the reference program,
    «Gravity Field Stress»: K_H1 = σH1/σv, K_H3 = σH3/σv)."""

    t = math.radians(gravitational.major_trend)
    major = np.array([math.sin(t), math.cos(t), 0.0])
    minor = np.array([math.cos(t), -math.sin(t), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    return (gravitational.major_ratio * np.outer(major, major) + gravitational.minor_ratio * np.outer(minor, minor)
            + np.outer(up, up))


# ------------------------------------------------------------ reading and writing (RF-5, RF-21)


def _whole(data: Any, path: str, low: int, high: int) -> int:
    value = expect_number(data, path)
    if value != int(value) or not low <= value <= high:
        raise FieldError("stress.whole", path, minimum=low, maximum=high)
    return int(value)


def _principal(data: Any, path: str) -> Principal:
    data = expect_object(data, path, _CONSTANT_KEYS)
    values = {}
    for key in _CONSTANT_KEYS:
        where = _at(path, key)
        if key.endswith("_trend"):
            values[key] = normalized_trend(expect_number(data[key], where))
        elif key.endswith("_plunge"):
            values[key] = between(data[key], where, -90.0, 90.0)
        else:
            values[key] = expect_number(data[key], where)
    principal = Principal(**values)
    check_principal(principal, path)
    return principal


def check_principal(principal: Principal, path: str = "stress.constant") -> None:
    """RF-5: σ1 ≥ σ2 ≥ σ3 and, unless the field is hydrostatic, the lines of σ1 and σ3 perpendicular within
    0.5°; refused by the path of the datum that fails."""

    if principal.sigma2 > principal.sigma1:
        raise FieldError("stress.sigma2_above", _at(path, "sigma2"))
    if principal.sigma3 > principal.sigma2:
        raise FieldError("stress.sigma3_above", _at(path, "sigma3"))
    if principal.hydrostatic:
        return
    angle = angle_between(principal)
    if abs(90.0 - angle) > PERPENDICULAR_TOLERANCE:
        raise FieldError("stress.not_perpendicular", _at(path, "sigma3_trend"), angle=f"{angle:.1f}")


def _gravitational(data: Any, path: str) -> Gravitational:
    data = expect_object(data, path, _GRAVITATIONAL_KEYS)
    gravitational = Gravitational(expect_number(data["ground_elevation"], _at(path, "ground_elevation")),
                                  normalized_trend(expect_number(data["major_trend"], _at(path, "major_trend"))),
                                  at_least_zero(data["major_ratio"], _at(path, "major_ratio")),
                                  at_least_zero(data["minor_ratio"], _at(path, "minor_ratio")))
    check_gravitational(gravitational, path)
    return gravitational


def check_gravitational(gravitational: Gravitational, path: str = "stress.gravitational") -> None:
    """RF-5: the major horizontal ratio is not less than the minor one (both ≥ 0, which reading checks)."""

    if gravitational.major_ratio < gravitational.minor_ratio:
        raise FieldError("stress.ratios", _at(path, "minor_ratio"))


def read_stress(data: Any, path: str) -> FieldStress:
    data = expect_object(data, path, _KEYS)
    poisson = expect_number(data["poisson"], _at(path, "poisson"))
    low, high = POISSON_RANGE
    if not low <= poisson < high:
        raise FieldError("field.range_below", _at(path, "poisson"), minimum=f"{low:g}", maximum=f"{high:g}")
    return FieldStress(expect_bool(data["use"], _at(path, "use")),
                       expect_choice(data["type"], _at(path, "type"), TYPES),
                       _principal(data["constant"], _at(path, "constant")),
                       _gravitational(data["gravitational"], _at(path, "gravitational")),
                       poisson,
                       _whole(data["elements"], _at(path, "elements"), *ELEMENTS_RANGE),
                       _whole(data["sample_points"], _at(path, "sample_points"), *SAMPLE_POINTS_RANGE),
                       expect_bool(data["stressed_only"], _at(path, "stressed_only")),
                       expect_bool(data["pressures_as_boundary"], _at(path, "pressures_as_boundary")))


class StressPart:
    """The field stress as a registered part of the project model (version 8 of the format), internal units::

        {"use": false, "type": "constant",
         "constant": {"sigma1": 1000.0, "sigma1_trend": 0.0, "sigma1_plunge": 90.0, "sigma2": 1000.0,
                      "sigma3": 1000.0, "sigma3_trend": 90.0, "sigma3_plunge": 0.0},
         "gravitational": {"ground_elevation": 0.0, "major_trend": 0.0, "major_ratio": 1.0, "minor_ratio": 1.0},
         "poisson": 0.25, "elements": 200, "sample_points": 200, "stressed_only": false,
         "pressures_as_boundary": true}

    An older file takes the default: no field stress (RF-21); a file of version 8, the pressures as boundary
    conditions (spec 009, RF-29, RF-32)."""

    key = "stress"
    since = 8

    def default(self) -> FieldStress:
        return FieldStress()

    def read(self, data: Any, path: str) -> FieldStress:
        return read_stress(data, path)

    @staticmethod
    def write(value: FieldStress) -> dict:
        c, g = value.constant, value.gravitational
        return {"use": value.use, "type": value.type,
                "constant": {key: getattr(c, key) for key in _CONSTANT_KEYS},
                "gravitational": {key: getattr(g, key) for key in _GRAVITATIONAL_KEYS},
                "poisson": value.poisson, "elements": value.elements, "sample_points": value.sample_points,
                "stressed_only": value.stressed_only, "pressures_as_boundary": value.pressures_as_boundary}

    def fingerprint_data(self, value: FieldStress) -> dict:
        data = value.acting()
        if value.use:
            data["opened"] = OPENED_JOINTS  # decisions 29 and 30
        if value.use and value.stressed_only:  # decision 28
            data["pressure"] = STRESSED_PRESSURE
        return data


STRESS = StressPart()
