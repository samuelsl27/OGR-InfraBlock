# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, RF-4 to RF-8, RF-19: the random variables of a project (only what acts) and the project of a sample."""

from __future__ import annotations

import math
from dataclasses import replace

from _wedge_projects import probabilistic_tutorial, with_probabilistic

from ogr_coreblock.statistics import Distribution, FisherVariable, PlaneVariable, RandomVariable, fisher_k

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.probabilistic.model import Dist
from ogr_infrablock.core.probabilistic.variables import (
    columns_of,
    deterministic_project,
    refuse_empty,
    sample_project,
    sampling_plan,
    variables,
    why_not,
)


def _with_property(project, **changes):
    joints = project.section("joints")
    return project.with_section("joints", replace(joints, properties=(replace(joints.properties[0], **changes),)))


def test_rf4_rf5_the_tutorial_has_three_fisher_joints_and_its_friction_angle():
    project = probabilistic_tutorial()
    found, correlations = variables(project)
    assert [v.name for v in found] == ["J1", "J2", "J3", "property:p1:friction_angle"] and correlations == []
    first = found[0].sampling
    assert isinstance(first, FisherVariable) and (first.dip, first.dip_direction) == (45.0, 180.0)
    assert math.isclose(first.k, (81.0 / 7.0) ** 2) and math.isclose(found[2].sampling.k, (81.0 / 10.0) ** 2)
    friction = found[3].sampling
    assert isinstance(friction, RandomVariable) and friction.kind == Distribution.NORMAL
    assert friction.params == (35.0, 5.0, 15.0, 15.0)
    columns = columns_of(found)
    assert [c["name"] for c in columns] == ["J1.dip", "J1.dip_direction", "J2.dip", "J2.dip_direction", "J3.dip",
                                            "J3.dip_direction", "property:p1:friction_angle"]
    assert columns[0]["text"] == {"template": "Dip (J{joint})", "fields": {"joint": 1}}
    assert columns[6]["text"] == {"template": "{datum} ({property})",
                                  "fields": {"datum": {"term": "Friction angle"}, "property": "p1"}}
    plan, _ = sampling_plan(project, 10116)
    assert plan.seed == 10116 and plan.names == tuple(c["name"] for c in columns)
    # a Fisher dispersion given as a K is taken as it is
    joints = project.section("joints")
    as_k = project.with_section("joints", replace(joints, fisher_option="k"))
    assert variables(as_k)[0][0].sampling.k == 7.0 and fisher_k(7.0).value[0] != 7.0


def test_rf4_dip_and_dip_direction_apart_and_a_joint_out_of_the_combination_is_no_variable():
    project = probabilistic_tutorial()
    joints = project.section("joints")
    rows = (replace(joints.joints[0], dip_stats=Dist("normal", 3.0, 9.0, 9.0)), joints.joints[1],
            replace(joints.joints[2], dip_direction_stats=Dist("uniform", 0.0, 10.0, 10.0)))
    project = project.with_section("joints", replace(joints, joints=rows, statistics="dip_dip_direction"))
    found, _ = variables(project)
    assert [v.name for v in found] == ["J1", "J3", "property:p1:friction_angle"]
    plane = found[0].sampling
    assert isinstance(plane, PlaneVariable) and plane.dip_kind == Distribution.NORMAL
    assert plane.dip_direction_kind == Distribution.NONE and plane.dip_params == (45.0, 3.0, 9.0, 9.0)
    # «none»: the dispersions and distributions stay, unused
    plain = project.with_section("joints", replace(project.section("joints"), statistics="none"))
    assert [v.name for v in variables(plain)[0]] == ["property:p1:friction_angle"]


def test_rf5_a_datum_that_does_not_act_is_no_variable_and_c_phi_are_correlated():
    project = probabilistic_tutorial()
    prop = project.section("joints").properties[0]
    dists = {**prop.distributions, "cohesion": Dist("normal", 20.0, 60.0, 60.0), "jrc": Dist("normal", 1.0, 2.0, 2.0),
             "water_pressure": Dist("normal", 5.0, 10.0, 10.0), "continuity_value": Dist("normal", 1.0, 2.0, 2.0)}
    project = _with_property(project, distributions=dists, correlate=True, correlation=-0.4)
    found, correlations = variables(project)
    names = [v.name for v in found]
    # the JRC is of another model, the water is not constant and the continuity is infinite (decision 9)
    assert names[3:] == ["property:p1:cohesion", "property:p1:friction_angle"]
    (correlation,) = correlations
    assert (correlation.first, correlation.second, correlation.coefficient) == ("property:p1:friction_angle",
                                                                                 "property:p1:cohesion", -0.4)
    from ogr_infrablock.core.joints.model import Continuity
    from ogr_infrablock.core.water.model import WaterPressure

    wet = _with_property(project, water=WaterPressure("constant", 20.0),
                         continuity=Continuity("persistence", 3.0))
    names = [v.name for v in variables(wet)[0]]
    assert "property:p1:water_pressure" in names and "property:p1:continuity_value" in names
    assert why_not(project, "joints", "p1", "jrc") == "The strength model of this property does not use this datum"
    assert why_not(project, "joints", "p1", "water_pressure") == "The water pressure of this property is not constant"
    assert why_not(project, "joints", "p1", "continuity_value") == "The continuity of this property is infinite"
    assert why_not(wet, "joints", "p1", "continuity_value") is None


def test_rf8_a_distribution_beyond_the_range_of_a_datum_changed_since_refuses_the_calculation():
    project = probabilistic_tutorial()
    prop = project.section("joints").properties[0]
    lower = _with_property(project, parameters={**prop.parameters, "mohr_coulomb": (100.0, 10.0, 0.0)})
    try:
        variables(lower)
    except FieldError as error:
        assert error.path == "joints.properties[0].distributions.friction_angle"
        assert error.said.code == "distribution.range"
    else:
        raise AssertionError("φ 10° ± 15° was accepted")
    try:
        refuse_empty([])
    except FieldError as error:
        assert error.said.code == "probabilistic.no_variable"
    else:
        raise AssertionError("no variable was accepted")


def _supported(project):
    from ogr_infrablock.core.support.model import Pattern, ShotcreteLayer

    support = project.section("support")
    patterns = (Pattern(start=(277.5, 317.0), end=(264.5, 317.0), out_of_plane_spacing=1.5),
                Pattern(start=(264.5, 317.0), end=(264.5, 303.0), out_of_plane_spacing=2.0))
    layers = (ShotcreteLayer(start=(277.5, 317.0), end=(264.5, 317.0)),)
    return project.with_section("support", replace(support, patterns=patterns, shotcrete_layers=layers))


def test_rf6_rf7_bolts_shotcrete_and_offsets_of_the_support_in_use():
    project = probabilistic_tutorial()
    variables_of = {"bolt1": {"tensile_capacity": Dist("normal", 10.0, 30.0, 30.0),
                              "bond_strength": Dist("normal", 10.0, 30.0, 30.0)}}
    project = with_probabilistic(project, bolts=variables_of,
                                 shotcrete={"shotcrete1": {"thickness": Dist("normal", 0.01, 0.03, 0.03)}})
    assert [v.name for v in variables(project)[0]][4:] == []  # no support installed: no variable of it
    project = _supported(project)
    names = [v.name for v in variables(project)[0]][4:]
    # the mechanically anchored bolt has no bond strength (decision 11)
    assert names == ["bolt:bolt1:tensile_capacity", "shotcrete:shotcrete1:thickness"]
    assert why_not(project, "bolts", "bolt1", "bond_strength") == "The type of this bolt property does not use this datum"
    offsets = with_probabilistic(project, random_bolt_offset=True)
    found = variables(offsets)[0]
    assert [v.name for v in found][6:] == ["offset:1", "offset:2"]
    uniform = found[6].sampling
    assert uniform.kind == Distribution.UNIFORM and uniform.params == (0.75, 0.0, 0.75, 0.75)  # [0, 1.5]


def test_rf6_the_field_stress_only_when_it_is_used_and_by_its_type_without_e():
    from ogr_infrablock.core.stress.model import GRAVITATIONAL

    project = with_probabilistic(probabilistic_tutorial(), stress={"sigma1": Dist("normal", 100.0, 300.0, 300.0),
                                                                    "major_ratio": Dist("normal", 0.1, 0.3, 0.3),
                                                                    "poisson": Dist("normal", 0.02, 0.05, 0.05)})
    assert [v.name for v in variables(project)[0]][4:] == []
    assert why_not(project, "stress", "", "sigma1") == "The field stress is not used in the analysis"
    stress = project.section("stress")
    used = project.with_section("stress", replace(stress, use=True))
    assert [v.name for v in variables(used)[0]][4:] == ["stress:sigma1", "stress:poisson"]
    gravitational = project.with_section("stress", replace(stress, use=True, type=GRAVITATIONAL))
    assert [v.name for v in variables(gravitational)[0]][4:] == ["stress:major_ratio", "stress:poisson"]
    assert why_not(gravitational, "stress", "", "sigma1") == "This datum is not of the type of field stress chosen"


def test_rf19_the_project_of_a_sample_has_its_values_and_the_deterministic_model_no_distributions():
    project = _supported(with_probabilistic(probabilistic_tutorial(), random_bolt_offset=True,
                                            bolts={"bolt1": {"tensile_capacity": Dist("normal", 10.0, 30.0, 30.0)}},
                                            shotcrete={"shotcrete1": {"strength": Dist("normal", 100.0, 300.0, 300.0)}}))
    columns = ["J1.dip", "J1.dip_direction", "property:p1:friction_angle", "bolt:bolt1:tensile_capacity",
               "shotcrete:shotcrete1:strength", "offset:2"]
    sample = sample_project(project, columns, [50.0, 365.0, 31.0, 90.0, 900.0, 1.2], combination=(1, 3, 2))
    joints = sample.section("joints")
    assert (joints.joints[0].dip, joints.joints[0].dip_direction) == (50.0, 5.0) and joints.combination == (1, 3, 2)
    assert joints.joints[1] == project.section("joints").joints[1]
    assert joints.properties[0].parameters["mohr_coulomb"] == (100.0, 31.0, 0.0)
    support = sample.section("support")
    assert support.bolt_properties[0].values()[0] == 90.0 and support.shotcrete_properties[0].strength == 900.0
    assert support.patterns[1].offset == 1.2 and support.patterns[0].offset == 0.0
    assert project.section("joints").properties[0].parameters["mohr_coulomb"] == (100.0, 35.0, 0.0)  # untouched
    model = deterministic_project(project, columns, [50.0, 365.0, 31.0, 90.0, 900.0, 1.2])
    assert model.section("settings").analyses["probabilistic"] is False
    plain = model.section("joints")
    assert plain.statistics == "none" and all(j.dispersion is None for j in plain.joints)
    assert all(not p.distributions for p in plain.properties) and plain.properties[0].parameters["mohr_coulomb"][1] == 31
    assert not model.section("probabilistic").random_bolt_offset
    assert model.section("support").patterns[1].offset == 1.2
