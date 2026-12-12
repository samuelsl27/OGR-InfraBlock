# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-17, RF-20 (decisions 23, 24): the data of a project a spreadsheet can vary, and their values put in a
project with the validation of the file."""

from __future__ import annotations

from dataclasses import replace

from _wedge_projects import quick_start

from ogr_infrablock.core.automation.variables import apply, owner, parse, variables
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.water.model import WaterPressure
from ogr_infrablock.i18n import words


def _by_key(project) -> dict:
    return {v.key: v for v in variables(project)}


def test_rf17_the_data_of_the_tutorial_with_their_quantity_value_and_use():
    found = _by_key(quick_start())
    assert list(found)[:4] == ["excavation.trend", "excavation.plunge", "excavation.length.value", "analysis.design_fs"]
    trend = found["excavation.trend"]
    assert (trend.quantity, trend.value, trend.used) == ("angle", 45.0, True)
    assert trend.title() == "Tunnel — Trend" and trend.title(words("es")) == "Túnel — Dirección (trend)"
    friction = found["joints.properties[0].parameters.mohr_coulomb[1]"]
    assert friction.title() == "Joint Property «rough» — Friction Angle" and friction.value == 35.0
    assert friction.quantity == "angle" and friction.used
    # what the project does not use now: listed, said why
    length = found["excavation.length.value"]
    assert not length.used and length.reason == "The tunnel length is not ticked"
    water = found["joints.properties[1].water.distance"]
    assert not water.used and water.reason == "The water pressure of the property is of another type"
    assert not found["stress.constant.sigma1"].used and found["stress.constant.sigma1"].quantity == "stress"
    assert found["joints.joints[2].dip_direction"].title(words("es")) == "Junta 3 — Dirección de buzamiento"
    assert {v.key.split(".")[0].split("[")[0] for v in found.values()} == {
        "excavation", "analysis", "joints", "stress", "support"}  # no limit given: no scaling datum


def test_rf17_a_shaft_has_no_plunge_and_a_used_water_distance_is_used():
    project = quick_start(mode="shaft")
    joints = project.section("joints")
    wet = tuple(replace(p, water=WaterPressure("distance", 0.0, 0.0, 10.0, False)) for p in joints.properties)
    project = project.with_section("joints", replace(joints, properties=wet))
    found = _by_key(project)
    assert "excavation.plunge" not in found
    distance = found["joints.properties[0].water.distance"]
    assert distance.used and distance.value == 10.0 and distance.quantity == "length"


def test_decision24_values_are_put_with_the_validation_of_the_file():
    project = quick_start()
    assert parse("joints.properties[1].parameters.mohr_coulomb[1]") == ["joints", "properties", 1, "parameters",
                                                                        "mohr_coulomb", 1]
    changed = apply(project, {"excavation.trend": 60.0, "joints.joints[0].dip": 55.0,
                              "joints.properties[1].parameters.mohr_coulomb[1]": 25.0, "analysis.design_fs": 1.3})
    assert changed.section("excavation").trend == 60.0 and changed.section("joints").joints[0].dip == 55.0
    assert changed.section("joints").properties[1].parameters["mohr_coulomb"][1] == 25.0
    assert changed.section("analysis").design_fs == 1.3 and project.section("excavation").trend == 45.0
    keys = ["excavation.trend", "joints.joints[0].dip"]
    try:
        apply(project, {"excavation.trend": 10.0, "joints.joints[0].dip": 95.0})
    except FieldError as error:
        assert error.path == "joints.joints[0].dip" and owner(error, keys) == "joints.joints[0].dip"
        assert error.said.english.endswith("must be from 0 to 90")
    else:
        raise AssertionError("a dip of 95° was taken")
    # a check of several data together is said by the datum of its part given in the row
    try:
        apply(project, {"stress.constant.sigma1": 10.0})
    except FieldError as error:
        assert error.path == "stress.constant.sigma2" and owner(error, ["stress.constant.sigma1"]) == \
            "stress.constant.sigma1"
    else:
        raise AssertionError("σ1 below σ2 was taken")
    for key in ("excavation.nothing.value", "joints.joints[7].dip", "nothing.at.all"):
        try:
            apply(project, {key: 1.0})
        except KeyError as error:
            assert error.args[0].startswith(key.split("[")[0].split(".")[0]), error.args
        else:
            raise AssertionError(key)
