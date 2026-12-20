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
    water = found["joints.properties[1].water.elevation"]  # R01-29: the distance is of a shaft, not listed here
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


# ------------------------------------------------------------ R01-29: what to turn on, and the marks of use corrected


def _with(project, part: str, **changes):
    return project.with_section(part, replace(project.section(part), **changes))


def _wet(project, water: WaterPressure, key: str | None = None):
    joints = project.section("joints")
    properties = tuple(replace(p, water=water) if key in (None, p.key) else p for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=properties))


def test_decision53_each_datum_not_used_says_what_to_turn_on_in_english_and_in_spanish():
    project = quick_start()
    found = _by_key(project)
    actions = {key: v.action.english for key, v in found.items() if not v.used}
    assert actions["excavation.length.value"] == "tick «Tunnel Length» in «Input Data»"
    assert actions["excavation.minimum_size.weight"] == "tick «Minimum Wedge Size» in «Input Data»"
    assert actions["excavation.seismic.coefficient"] == "tick «Seismic Force» in «Input Data»"
    assert actions["joints.properties[0].water.pressure"] == \
        "choose «Constant» on the page «Water Pressure» of the property in «Input Data»"
    assert actions["joints.properties[0].water.elevation"] == \
        "choose «Elevation» on the page «Water Pressure» of the property in «Input Data»"
    assert actions["joints.properties[0].continuity.value"] == \
        "choose «Persistence» or «Trace Length» on the page «Joint Structure» of the property in «Input Data»"
    assert actions["stress.constant.sigma1"] == "tick «Use stresses in analysis» in «Field Stress»"
    assert actions["support.bolt_properties[0].parameters.mechanically_anchored[0]"] == \
        "use the property in a bolt pattern or a spot bolt"
    assert actions["support.shotcrete_properties[0].thickness"] == "use the property in a shotcrete layer"
    assert actions["support.end_pressure.magnitude"] == \
        "tick «Apply a pressure on the ends» in «End Shotcrete and Pressure»"
    assert all(v.action is None for v in found.values() if v.used)
    spanish = words("es")
    assert found["joints.properties[0].water.pressure"].action.render(spanish) == \
        "elige «Constante» en la página «Presión de agua» de la propiedad en «Datos de entrada»"
    assert found["excavation.length.value"].action.render(spanish) == \
        "marca «Longitud del túnel» en «Datos de entrada»"
    # the other type of field stress, the seismic direction, a limit of the scaling
    stressed = _by_key(_with(project, "stress", use=True))
    assert stressed["stress.gravitational.ground_elevation"].action.english == \
        "choose «Gravitational» as the type of field stress in «Field Stress»"
    seismic = _by_key(_with(project, "excavation", seismic=replace(project.section("excavation").seismic, on=True)))
    assert seismic["excavation.seismic.trend"].action.english == \
        "choose «Trend and plunge» as the direction of «Seismic Force» in «Input Data»"
    assert seismic["excavation.seismic.local[0]"].action.render(spanish) == \
        "elige «X, Y, Z locales» como dirección de «Fuerza sísmica» en «Datos de entrada»"
    assert seismic["excavation.seismic.north_east_down[2]"].action.english == \
        "choose «North, East, Down» as the direction of «Seismic Force» in «Input Data»"


def test_decision55_the_seismic_coefficient_counts_only_with_the_directions_that_take_it():
    from ogr_infrablock.core.excavation.model import Seismic

    project = quick_start()
    for direction, used in (("sliding", True), ("trend_plunge", True), ("local", False),
                            ("north_east_down", False)):
        seismic = Seismic(on=True, direction=direction, coefficient=0.1, local=(0.1, 0.0, 0.0),
                          north_east_down=(0.0, 0.1, 0.0))
        coefficient = _by_key(_with(project, "excavation", seismic=seismic))["excavation.seismic.coefficient"]
        assert coefficient.used is used, direction
        if not used:
            assert coefficient.reason == "The seismic force takes another direction"
            assert coefficient.action.english == ("choose «Sliding direction» or «Trend and plunge» as the direction "
                                                  "of «Seismic Force» in «Input Data»")


def test_decision55_the_unit_weight_of_the_water_counts_only_with_water_measured_by_a_level_or_a_head():
    from ogr_infrablock.core.water.model import PressureGrid

    project = quick_start()
    dry = _by_key(project)["excavation.unit_weight.water"]
    assert not dry.used
    assert dry.reason == "No joint of the combination in use has water that depends on its unit weight"
    assert dry.action.english == ("give a property of the combination in use a water pressure by a water level or "
                                  "by a grid of heads, in «Input Data»")
    constant = _by_key(_wet(project, WaterPressure("constant", 50.0)))["excavation.unit_weight.water"]
    assert not constant.used  # a constant pressure takes no unit weight
    assert _by_key(_wet(project, WaterPressure("elevation", 0.0, 20.0), "smooth"))["excavation.unit_weight.water"].used
    grid = _wet(project, WaterPressure("grid"))
    water = grid.section("water")
    assert not _by_key(grid)["excavation.unit_weight.water"].used  # a grid of pore pressures
    heads = grid.with_section("water", replace(water, grid=PressureGrid("total_head", water.grid.method,
                                                                        water.grid.points)))
    assert _by_key(heads)["excavation.unit_weight.water"].used
    # the property of a joint out of the combination does not count
    out = _wet(project, WaterPressure("elevation", 0.0, 20.0), "smooth")
    joints = out.section("joints")
    out = out.with_section("joints", replace(joints, joints=tuple(replace(j, property="rough") for j in joints.joints)))
    assert not _by_key(out)["excavation.unit_weight.water"].used


def test_decision55_the_data_the_mode_of_the_excavation_never_uses_are_not_listed():
    tunnel = _by_key(quick_start())
    assert "joints.properties[0].water.distance" not in tunnel and "joints.properties[0].water.elevation" in tunnel
    assert "stress.gravitational.ground_elevation" in tunnel
    shaft = quick_start(mode="shaft")
    found = _by_key(shaft)
    assert "joints.properties[0].water.elevation" not in found and "joints.properties[0].water.distance" in found
    assert not any(key.startswith("stress.gravitational.") for key in found)
    # a shaft whose field stress is (wrongly) gravitational uses no stress: the constant one says to choose it
    from ogr_infrablock.core.stress.model import GRAVITATIONAL

    found = _by_key(_with(shaft, "stress", use=True, type=GRAVITATIONAL))
    for key in ("stress.constant.sigma1", "stress.poisson"):
        assert not found[key].used and found[key].reason == "The field stress is of the other type", key
        assert found[key].action.english == "choose «Constant» as the type of field stress in «Field Stress»"
    assert _by_key(_with(shaft, "stress", use=True))["stress.poisson"].used


def test_decision56_with_every_combination_each_joint_counts():
    from _wedge_projects import combinations_tutorial

    project = combinations_tutorial()  # five joints, the combination 1-2-3 in use
    one = {v.key: v for v in variables(project)}
    assert not one["joints.joints[3].dip"].used
    assert one["joints.joints[3].dip"].action.english == \
        "put the joint in the combination in use in «Input Data», or tick «All joint combinations»"
    every = {v.key: v for v in variables(project, every_combination=True)}
    assert every["joints.joints[3].dip"].used and every["joints.joints[4].dip_direction"].used
    # a property of no joint: «no joint», not «no joint of the combination in use»
    from _wedge_projects import joint_property

    joints = project.section("joints")
    spare = project.with_section("joints", replace(joints, properties=joints.properties + (joint_property("p2", 0.0,
                                                                                                         30.0),)))
    alone = {v.key: v for v in variables(spare, every_combination=True)}["joints.properties[1].waviness"]
    assert not alone.used and alone.reason == "No joint has this property"
    assert alone.action.english == "give the property to a joint in «Input Data»"
    assert {v.key: v for v in variables(spare)}["joints.properties[1].waviness"].action.english == \
        "give the property to a joint of the combination in use in «Input Data»"
