# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, T1: the field stress and its settings as a part of the model (``core.stress.model``), without Qt —
RF-2 to RF-6 (their data), RF-9 (its data), RF-16 (its datum), RF-21."""

from __future__ import annotations

import copy
import math
from dataclasses import replace
from pathlib import Path

import numpy as np
from _fakes import UNIT_KEYS

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.stress.model import (
    CONSTANT,
    GRAVITATIONAL,
    STRESS,
    TYPES,
    FieldStress,
    Gravitational,
    Principal,
    angle_between,
    gravitational_unit,
    principal_tensor,
)

DATA = Path(__file__).resolve().parent / "data"


def _refused(data, path: str) -> FieldError:
    try:
        STRESS.read(data, "model.stress")
    except FieldError as error:
        assert error.path == path, (error.path, path)
        return error
    raise AssertionError(f"accepted: {path}")


def _written(**changes) -> dict:
    data = STRESS.write(FieldStress())
    for key, value in changes.items():
        if isinstance(value, dict):
            data[key] = {**data[key], **value}
        else:
            data[key] = value
    return data


# ------------------------------------------------------------ the values (RF-2 to RF-6, RF-9, RF-16)


def test_rf2_the_stresses_are_not_used_by_default_and_the_defaults_are_those_of_the_reference():
    # decision 2: σ1 = σ2 = σ3 = 1 MPa, σ1 000/90, σ3 090/00; ν 0.25, 200 elements and 200 sample points
    value = STRESS.default()
    assert value == FieldStress() and not value.use and value.type == CONSTANT and TYPES == (CONSTANT, GRAVITATIONAL)
    c = value.constant
    assert (c.sigma1, c.sigma2, c.sigma3) == (1000.0, 1000.0, 1000.0)
    assert (c.sigma1_trend, c.sigma1_plunge, c.sigma3_trend, c.sigma3_plunge) == (0.0, 90.0, 90.0, 0.0)
    g = value.gravitational
    assert (g.ground_elevation, g.major_trend, g.major_ratio, g.minor_ratio) == (0.0, 0.0, 1.0, 1.0)
    assert (value.poisson, value.elements, value.sample_points, value.stressed_only) == (0.25, 200, 200, False)
    assert SECTIONS["stress"] is STRESS and STRESS.since == 8


def test_a_field_goes_and_comes_back():
    value = FieldStress(True, GRAVITATIONAL, Principal(30.0, 10.0, 20.0, 20.0, 5.0, 190.0, 70.0),
                        Gravitational(120.0, 45.0, 2.0, 1.5), 0.3, 150, 400, True)
    assert STRESS.read(copy.deepcopy(STRESS.write(value)), "model.stress") == value


def test_rf4_the_tensor_of_a_constant_field_has_its_principal_stresses_on_their_lines():
    # the field of the tutorial of field stress of the reference program: σ1 vertical, σ3 East
    tensor = principal_tensor(Principal(1000.0, 0.0, 90.0, 850.0, 750.0, 90.0, 0.0))
    assert np.allclose(tensor, np.diag([750.0, 850.0, 1000.0]), atol=1e-9)
    # any orientation: the eigenvalues are the magnitudes and σ1 lies on its line
    principal = Principal(30.0, 40.0, 25.0, 20.0, 5.0, 220.0, 65.0)
    tensor = principal_tensor(principal)
    values, vectors = np.linalg.eigh(tensor)
    assert np.allclose(values, [5.0, 20.0, 30.0], atol=1e-9)
    from ogr_coreblock.orientation import line_vector

    v1 = np.asarray(line_vector(40.0, 25.0).vector).reshape(3)
    assert abs(abs(vectors[:, 2] @ v1) - 1.0) < 1e-9
    assert abs(angle_between(principal) - 90.0) < 1e-9


def test_rf6_the_tensor_of_a_gravitational_field_per_unit_of_vertical_stress():
    unit = gravitational_unit(Gravitational(0.0, 30.0, 2.0, 0.5))
    major = np.array([math.sin(math.radians(30.0)), math.cos(math.radians(30.0)), 0.0])
    assert abs(major @ unit @ major - 2.0) < 1e-12 and abs(unit[2, 2] - 1.0) < 1e-12
    minor = np.array([math.cos(math.radians(30.0)), -math.sin(math.radians(30.0)), 0.0])
    assert abs(minor @ unit @ minor - 0.5) < 1e-12 and abs(major @ unit @ minor) < 1e-12


# ------------------------------------------------------------ what is refused (RF-5)


def test_rf5_principal_stresses_out_of_order_are_refused_saying_which():
    error = _refused(_written(constant={"sigma2": 1100.0}), "model.stress.constant.sigma2")
    assert error.said.code == "stress.sigma2_above"
    error = _refused(_written(constant={"sigma3": 1100.0, "sigma1": 2000.0, "sigma2": 1000.0}),
                     "model.stress.constant.sigma3")
    assert error.said.code == "stress.sigma3_above"


def test_rf5_lines_of_sigma1_and_sigma3_not_perpendicular_within_half_a_degree_are_refused():
    field = {"sigma1": 3000.0, "sigma2": 2000.0, "sigma3": 1000.0}
    error = _refused(_written(constant={**field, "sigma3_plunge": 0.6}), "model.stress.constant.sigma3_trend")
    assert error.said.code == "stress.not_perpendicular" and error.said.fields["angle"] == "89.4"
    STRESS.read(_written(constant={**field, "sigma3_plunge": 0.4}), "model.stress")  # within 0.5°: accepted
    # a hydrostatic field: its lines do not matter
    STRESS.read(_written(constant={"sigma3_plunge": 40.0}), "model.stress")


def test_rf5_ratios_of_the_gravitational_field_negative_or_out_of_order_are_refused():
    _refused(_written(gravitational={"major_ratio": -1.0}), "model.stress.gravitational.major_ratio")
    error = _refused(_written(gravitational={"major_ratio": 1.0, "minor_ratio": 1.5}),
                     "model.stress.gravitational.minor_ratio")
    assert error.said.code == "stress.ratios"


def test_a_bad_datum_is_refused_by_its_path():
    for changes, path in (({"use": 1}, "model.stress.use"),
                          ({"type": "hydrostatic"}, "model.stress.type"),
                          ({"poisson": 0.5}, "model.stress.poisson"),
                          ({"poisson": -0.1}, "model.stress.poisson"),
                          ({"elements": 19}, "model.stress.elements"),
                          ({"elements": 200.5}, "model.stress.elements"),
                          ({"sample_points": 5001}, "model.stress.sample_points"),
                          ({"stressed_only": "no"}, "model.stress.stressed_only"),
                          ({"constant": {"sigma1_plunge": 91.0}}, "model.stress.constant.sigma1_plunge"),
                          ({"constant": {"sigma2": "a"}}, "model.stress.constant.sigma2"),
                          ({"gravitational": {"ground_elevation": None}}, "model.stress.gravitational.ground_elevation"),
                          ({"other": 1}, "model.stress.other")):
        _refused(_written(**changes), path)
    data = _written()
    del data["sample_points"]
    _refused(data, "model.stress.sample_points")
    error = _refused(_written(elements=5), "model.stress.elements")
    assert error.said.code == "stress.whole"
    assert (error.said.fields["minimum"], error.said.fields["maximum"]) == (20, 1000)


def test_a_trend_is_taken_to_0_to_360():
    value = STRESS.read(_written(gravitational={"major_trend": -30.0}), "model.stress")
    assert value.gravitational.major_trend == 330.0


# ------------------------------------------------------------ the fingerprint (decision 19)


def test_only_the_data_that_move_a_number_are_in_the_fingerprint():
    project = default_project("metric_kpa")
    base = model_fingerprint(project)
    # unused: nothing of it moves a number
    unused = FieldStress(constant=Principal(sigma1=5000.0), poisson=0.3, elements=100)
    assert model_fingerprint(project.with_section("stress", unused)) == base
    used = project.with_section("stress", FieldStress(use=True))
    assert model_fingerprint(used) != base
    # used with the constant field: the gravitational data do not move it, the constant ones do
    other = FieldStress(use=True, gravitational=Gravitational(50.0, 10.0, 2.0, 1.0))
    assert model_fingerprint(project.with_section("stress", other)) == model_fingerprint(used)
    for changed in (FieldStress(use=True, constant=Principal(sigma1=1200.0)), FieldStress(use=True, poisson=0.3),
                    FieldStress(use=True, elements=100), FieldStress(use=True, sample_points=100),
                    FieldStress(use=True, stressed_only=True)):
        assert model_fingerprint(project.with_section("stress", changed)) != model_fingerprint(used)
    assert "constant" not in FieldStress(use=True, type=GRAVITATIONAL).acting()


# ------------------------------------------------------------ the file (RF-21)


def test_rf21_the_sample_of_version_8_opens_and_version_7_opens_without_stresses():
    # spec 009 raised the format to version 9 (the support): the sample of version 8 opens converted, without
    # stresses and with the pressures as boundary conditions (spec 009, RF-29), and is saved as the current one
    current = (DATA / "format_v13.ogrib").read_bytes()
    loaded = fileformat.from_bytes((DATA / "format_v8.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 8 and loaded.project.section("stress") == FieldStress()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == current
    old = fileformat.from_bytes((DATA / "format_v7.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 7 and old.project.section("stress") == FieldStress()
    assert fileformat.to_bytes(old.project, old.results, "0.0.0", "0.0.0") == current


def test_a_project_with_field_stress_goes_and_comes_back():
    value = FieldStress(True, GRAVITATIONAL, gravitational=Gravitational(80.0, 135.0, 1.5, 0.8), sample_points=50)
    project = default_project("metric_kpa").with_section("stress", value)
    loaded = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert loaded.project == project
