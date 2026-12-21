# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, T1: the water pressure of a joint property and the grid of water pressures as values of the model
(``core.water.model``), without Qt — RF-1 (its data), RF-19, RF-21."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from _fakes import UNIT_KEYS

from ogr_infrablock.core.joints.model import JOINTS, JointProperty, write_property
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.water.model import (
    METHODS,
    SHAFT_TYPES,
    TUNNEL_TYPES,
    TYPES,
    WATER,
    PressureGrid,
    Water,
    WaterPressure,
    grid_of,
    read_water,
    write_water,
)

DATA = Path(__file__).resolve().parent / "data"


def _refused(read, data, path: str) -> FieldError:
    try:
        read(data)
    except FieldError as error:
        assert error.path == path, (error.path, path)
        return error
    raise AssertionError(f"accepted: {path}")


# ------------------------------------------------------------ the water of a joint property


def test_rf1_a_property_has_no_water_by_default_and_keeps_the_data_of_every_type():
    prop = JointProperty("p1", "P1")
    assert prop.water == WaterPressure() and prop.water.type == "none"
    assert TYPES == ("none", "constant", "elevation", "surface", "grid", "distance", "plane")
    # decision 2: the types of each mode; «none» and the constant one in both
    assert TUNNEL_TYPES == ("none", "constant", "elevation", "surface", "grid")
    assert SHAFT_TYPES == ("none", "constant", "distance", "plane")
    water = WaterPressure("elevation", 50.0, 12.5, 3.0, True)
    assert read_water(write_water(water), "w") == water
    assert write_water(water) == {"type": "elevation", "pressure": 50.0, "elevation": 12.5, "distance": 3.0,
                                  "zero_on_boundary": True}


def test_rf5_zero_pressure_on_the_boundary_acts_only_with_the_types_that_take_it():
    assert WaterPressure("elevation", zero_on_boundary=True).zero
    assert WaterPressure("distance", zero_on_boundary=True).zero
    assert not WaterPressure("constant", zero_on_boundary=True).zero
    assert not WaterPressure("grid", zero_on_boundary=True).zero
    assert not WaterPressure("elevation").zero


def test_rf19_only_the_data_of_the_type_chosen_are_in_the_fingerprint():
    base = WaterPressure("elevation", 10.0, 5.0, 2.0, False)
    assert base.acting() == {"type": "elevation", "elevation": 5.0, "zero_on_boundary": False}
    assert replace(base, pressure=99.0, distance=7.0).acting() == base.acting()
    assert replace(base, elevation=6.0).acting() != base.acting()
    assert WaterPressure("constant", 30.0, 5.0).acting() == {"type": "constant", "pressure": 30.0}
    assert WaterPressure("none", 30.0, 5.0, 1.0, True).acting() == {"type": "none"}
    # the joints: changing the water of a property the combination uses moves the fingerprint, the data of
    # another type do not
    joints = default_project("metric_kpa").section("joints")
    dry = JOINTS.fingerprint_data(joints)
    prop = joints.properties[0]
    other_type = replace(joints, properties=(replace(prop, water=replace(prop.water, elevation=40.0)),))
    assert JOINTS.fingerprint_data(other_type) == dry
    wet = replace(joints, properties=(replace(prop, water=WaterPressure("constant", 20.0)),))
    assert JOINTS.fingerprint_data(wet) != dry


def test_a_bad_water_datum_is_refused_by_its_path():
    good = write_property(JointProperty("p1", "P1"))
    for change, path in ((lambda w: w.update(type="flood"), "joints.properties[0].water.type"),
                         (lambda w: w.update(pressure=-1.0), "joints.properties[0].water.pressure"),
                         (lambda w: w.update(elevation="high"), "joints.properties[0].water.elevation"),
                         (lambda w: w.update(zero_on_boundary=1), "joints.properties[0].water.zero_on_boundary"),
                         (lambda w: w.pop("distance"), "joints.properties[0].water.distance"),
                         (lambda w: w.update(other=1), "joints.properties[0].water.other")):
        data = JOINTS.write(default_project("metric_kpa").section("joints"))
        data["properties"] = [json.loads(json.dumps(good))]
        change(data["properties"][0]["water"])
        _refused(lambda d: JOINTS.read(d, "joints"), data, path)


# ------------------------------------------------------------ the grid (RF-10, RF-21)


def test_rf10_the_grid_is_a_part_of_the_model_with_no_points_by_default():
    assert list(SECTIONS)[:7] == ["settings", "section", "analysis", "excavation", "joints", "boundaries", "water"]
    assert SECTIONS["water"].since == 7 and fileformat.CURRENT_VERSION >= 7
    value = default_project("metric_kpa").section("water")
    assert value == Water() == WATER.default()
    # decision 10: pore pressure and the local thin plate spline
    assert value.grid == PressureGrid("pore_pressure", "local_thin_plate_spline", ())
    assert METHODS == ("thin_plate_spline", "local_thin_plate_spline", "chugh", "modified_chugh", "delaunay",
                       "inverse_distance", "linear_by_elevation")


def test_a_grid_goes_and_comes_back_and_its_fingerprint_is_all_of_it():
    written = {"grid": {"kind": "total_head", "method": "chugh", "points": [[0.0, 0.0, 10.0], [5.0, 0.0, 12.0],
                                                                         [0.0, 5.0, 11.0]], "drained": False}}
    value = WATER.read(written, "model.water")
    assert value.grid.count == 3 and value.grid.kind == "total_head" and value.grid.points[1] == (5.0, 0.0, 12.0)
    assert WATER.write(value) == written
    moved = Water(replace(value.grid, method="delaunay"))
    assert WATER.fingerprint_data(moved) != WATER.fingerprint_data(value)


def test_rf21_two_points_at_the_same_place_with_different_values_are_refused_by_their_rows():
    error = _refused(lambda p: grid_of("pore_pressure", "chugh", p),
                     [[0, 0, 1], [1, 0, 2], [0, 0, 3]], "water.grid.points[2]")
    assert error.said.english == "water.grid.points[2]: rows 1 and 3 of the grid are at the same place with " \
                                 "different values"
    # the same point twice with the same value is one
    grid = grid_of("pore_pressure", "chugh", [[0, 0, 1], [1, 0, 2], [0.0, 0.0, 1.0]])
    assert grid.points == ((0.0, 0.0, 1.0), (1.0, 0.0, 2.0))


def test_a_bad_grid_is_refused_by_its_path():
    good = {"grid": {"kind": "pore_pressure", "method": "chugh", "points": [[0.0, 0.0, 1.0]], "drained": False}}
    for change, path in ((lambda g: g.update(kind="height"), "model.water.grid.kind"),
                         (lambda g: g.update(method="kriging"), "model.water.grid.method"),
                         (lambda g: g.update(points=[[0, 0]]), "model.water.grid.points[0]"),
                         (lambda g: g.update(points=[[0, 0, "x"]]), "model.water.grid.points[0][2]"),
                         (lambda g: g.update(points={}), "model.water.grid.points"),
                         (lambda g: g.pop("method"), "model.water.grid.method")):
        data = json.loads(json.dumps(good))
        change(data["grid"])
        _refused(lambda d: WATER.read(d, "model.water"), data, path)


# ------------------------------------------------------------ the file (RF-19)


def test_rf19_the_sample_of_version_7_opens_and_version_6_opens_without_water():
    # spec 008 raised the format to version 8: the sample of version 7 opens converted and saves as the current one
    loaded = fileformat.from_bytes((DATA / "format_v7.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 7 and loaded.project.section("water") == Water()
    current = (DATA / "format_v16.ogrib").read_bytes()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == current
    old = fileformat.from_bytes((DATA / "format_v6.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 6 and old.project.section("water") == Water()
    assert all(p.water == WaterPressure() for p in old.project.section("joints").properties)
    # and a file of version 1 goes all the way with «none» in its property
    first = fileformat.from_bytes((DATA / "format_v1.ogrib").read_bytes(), UNIT_KEYS)
    assert first.project.section("joints").properties[0].water == WaterPressure()


def test_a_project_with_water_goes_and_comes_back():
    project = default_project("metric_kpa")
    joints = project.section("joints")
    prop = replace(joints.properties[0], water=WaterPressure("distance", 0.0, 0.0, 10.0, True))
    project = project.with_section("joints", replace(joints, properties=(prop,))).with_section(
        "water", Water(PressureGrid("pressure_head", "delaunay", ((0.0, 0.0, 2.0), (1.0, 0.0, 3.0)))))
    loaded = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert loaded.project == project
