# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Projects of the tests of spec 005: the quick-start tutorial of the reference program and its tutorial of
joint combinations (``_reference.py``), built on the default project."""

from __future__ import annotations

from dataclasses import replace

from _reference import COMBINATIONS_SECTION, QUICK_START_SECTION

from ogr_infrablock.core.joints.model import Joint, JointProperty, Joints, _default_parameters
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.section.model import section_of

#: kN per MN and kPa per MPa: the reference writes MN and MPa
MEGA = 1000.0


def joint_property(key: str, cohesion: float, friction: float) -> JointProperty:
    """A Mohr-Coulomb property: c in kPa, φ in degrees, no tensile strength."""

    return JointProperty(key, key, parameters={**_default_parameters(), "mohr_coulomb": (cohesion, friction, 0.0)})


def project_with(section, joints, combination=(1, 2, 3), properties=None, trend=0.0, plunge=0.0,
                 unit_weight=27.0, **analysis):
    """The default project with this section (local x, y in metres), these joints ((dip, dip direction,
    property key)), axis and unit weight of the rock (kN/m³); ``analysis`` changes the settings of spec 003
    (mode, end_wedges, design_fs)."""

    properties = properties or (joint_property("p1", 0.0, 35.0),)
    project = default_project("metric_kpa")
    excavation = replace(project.section("excavation"), trend=trend, plunge=plunge, rock_unit_weight=unit_weight)
    joints_value = Joints(tuple(Joint(float(dip), float(direction), key) for dip, direction, key in joints), combination,
                          tuple(properties))
    project = (project.with_section("section", section_of(section) if section is not None else None)
               .with_section("excavation", excavation).with_section("joints", joints_value))
    if analysis:
        project = project.with_section("analysis", replace(project.section("analysis"), **analysis))
    return project


def quick_start(**analysis):
    """The quick-start tutorial: trend 45, J1 60/030 rough (φ 35°, c 0.01 MPa), J2 60/150 and J3 60/270
    smooth (φ 20°), γ 0.027 MN/m³."""

    return project_with(QUICK_START_SECTION, [(60, 30, "rough"), (60, 150, "smooth"), (60, 270, "smooth")],
                        properties=(joint_property("rough", 10.0, 35.0), joint_property("smooth", 0.0, 20.0)),
                        trend=45.0, **analysis)


#: the five joints of the tutorial of joint combinations (φ 35°, no cohesion)
COMBINATIONS_JOINTS = [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1"), (65, 0, "p1"), (30, 135, "p1")]


def combinations_tutorial(combination=(1, 2, 3)):
    """The tutorial of joint combinations: trend 60, five joints, φ 35°, γ 0.027 MN/m³."""

    return project_with(COMBINATIONS_SECTION, COMBINATIONS_JOINTS, combination=combination, trend=60.0)


def ground_tutorial(surface=None):
    """The tutorial of the ground surface: trend 125, plunge 15, J1 80/036, J2 85/144, J3 85/264, c 0.1 MPa,
    φ 30°, γ 0.027 MN/m³; ``surface``, the vertices of its ground surface (spec 006)."""

    from _reference import GROUND_TUTORIAL_SECTION

    from ogr_infrablock.core.section.boundaries import Surface

    project = project_with(GROUND_TUTORIAL_SECTION, [(80, 36, "p1"), (85, 144, "p1"), (85, 264, "p1")],
                           properties=(joint_property("p1", 100.0, 30.0),), trend=125.0, plunge=15.0)
    if surface is not None:
        project = with_boundaries(project, ground=Surface(tuple(surface)))
    return project


def with_boundaries(project, **changes):
    """``project`` with these fields of its part «boundaries» changed (spec 006)."""

    return project.with_section("boundaries", replace(project.section("boundaries"), **changes))


def with_stress(project, constant=None, gravitational=None, **changes):
    """``project`` with its field stress (spec 008) used and these data changed: ``constant`` and ``gravitational``
    are dicts of the fields of each type (the constant one in MPa, as the reference writes it)."""

    from ogr_infrablock.core.stress.model import FieldStress

    value = project.section("stress")
    if constant is not None:
        values = {k: (v * MEGA if k in ("sigma1", "sigma2", "sigma3") else v) for k, v in constant.items()}
        value = replace(value, constant=replace(value.constant, **values))
    if gravitational is not None:
        value = replace(value, gravitational=replace(value.gravitational, **gravitational))
    changes.setdefault("use", True)
    return project.with_section("stress", replace(value, **changes) if isinstance(value, FieldStress) else value)


def stress_tutorial(elements=None, points=None, **changes):
    """The tutorial of field stress (``_reference.py``) with its field used and the discretisation of its file (100
    elements and 100 sample points) unless ``elements`` and ``points`` say otherwise; ``changes`` change the field
    stress (``with_stress``)."""

    from _reference import (
        STRESS_TUTORIAL_AXIS,
        STRESS_TUTORIAL_DISCRETISATION,
        STRESS_TUTORIAL_FIELD,
        STRESS_TUTORIAL_JOINTS,
        STRESS_TUTORIAL_SECTION,
    )

    trend, plunge = STRESS_TUTORIAL_AXIS
    project = project_with(STRESS_TUTORIAL_SECTION, [(dip, direction, "p1") for dip, direction in STRESS_TUTORIAL_JOINTS],
                           properties=(joint_property("p1", 0.0, 30.0),), trend=trend, plunge=plunge)
    default_elements, default_points = STRESS_TUTORIAL_DISCRETISATION
    changes.setdefault("constant", STRESS_TUTORIAL_FIELD)
    return with_stress(project, elements=elements or default_elements, sample_points=points or default_points,
                       **changes)


def scaling_tutorial(step: int = 0):
    """Spec 010: the tutorial of the scaling of wedges in its ``step``: 0, its initial file (no limit); 1, the
    tunnel length of 10 m and the persistence of 5 m of J1; 2, and the trace length of 3 m of J3; 3, and traces of 4 m
    of J1 and 2.8 m of J2 for all the wedges; 4, and 2 m of J2 for the roof wedge [8]."""

    from _reference import GROUND_TUTORIAL_SECTION, SCALING_TUTORIAL_JOINTS

    from ogr_infrablock.core.joints.model import Continuity
    from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling

    keys = ("j1", "j2", "j3")
    continuity = [Continuity(), Continuity(), Continuity()]
    if step >= 1:
        continuity[0] = Continuity("persistence", 5.0)
    if step >= 2:
        continuity[2] = Continuity("trace_length", 3.0)
    properties = tuple(replace(joint_property(key, 100.0, 30.0), continuity=c) for key, c in zip(keys, continuity))
    project = project_with(GROUND_TUTORIAL_SECTION, [(d, dd, k) for (d, dd), k in zip(SCALING_TUTORIAL_JOINTS, keys)],
                           properties=properties, trend=125.0, plunge=15.0)
    if step >= 1:
        project = project.with_section("excavation", replace(project.section("excavation"), length_on=True,
                                                             length=10.0))
    if step >= 3:
        everyone = ScaleLimits(trace=(Limit(True, 4.0), Limit(True, 2.8), Limit()))
        own = {8: ScaleLimits(trace=(Limit(), Limit(True, 2.0), Limit()))} if step >= 4 else {}
        project = project.with_section("scaling", Scaling(everyone, own))
    return project
