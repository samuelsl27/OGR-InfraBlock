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


def probabilistic_tutorial(samples: int = 1000, **settings):
    """Spec 012: the tutorial of the probabilistic analysis of the reference program as its file has it: the section of
    the quick-start tutorial, axis 0/0, J1 45/180, J2 45/060 and J3 45/300 with Fisher deviations of 7°, 7° and 10°, c
    0.1 MPa and φ 35° normal (deviation 5°, relative limits 15° and 15°), γ 0.027 MN/m³, design FS 1; the analysis
    probabilistic with ``samples`` (1000 in its file), Latin Hypercube and the seed 10116; ``settings`` change the part
    ``probabilistic``."""

    from ogr_infrablock.core.probabilistic.model import Dist

    project = project_with(QUICK_START_SECTION, [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")],
                           properties=(joint_property("p1", 100.0, 35.0),))
    joints = project.section("joints")
    rows = tuple(replace(joint, dispersion=deviation) for joint, deviation in zip(joints.joints, (7.0, 7.0, 10.0)))
    prop = replace(joints.properties[0], distributions={"friction_angle": Dist("normal", 5.0, 15.0, 15.0)})
    project = project.with_section("joints", replace(joints, joints=rows, properties=(prop,), statistics="fisher"))
    project = with_probabilistic(project, samples=samples, **settings)
    return project


def with_probabilistic(project, on: bool = True, **settings):
    """``project`` with the probabilistic analysis ticked (or not) and these fields of its part changed (spec 012)."""

    from ogr_infrablock.core.project.sections import Settings

    analyses = {**project.section("settings").analyses, "probabilistic": on}
    project = project.with_section("settings", Settings(analyses))
    return project.with_section("probabilistic", replace(project.section("probabilistic"), **settings))


#: a square section of 10 × 8 m (spec 012: a quick project for the samples)
SQUARE = ((0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0))


def sliding_square(cohesion: float = 0.0, friction: float = 35.0, **analysis):
    """Spec 012: the square section, axis 45/0, the joints of the quick-start tutorial (60/030, 60/150, 60/270) with one
    property (c in kPa, φ in degrees), no end wedges: a floor wedge stable, a lower right one sliding on J1 and J3 (FS
    1.222 with φ 35° and no cohesion, segment 2), an upper left one sliding on J2 (FS 0.404, segment 4) and a roof one
    falling (segment 3)."""

    analysis.setdefault("end_wedges", False)
    return project_with(SQUARE, [(60, 30, "p1"), (60, 150, "p1"), (60, 270, "p1")],
                        properties=(joint_property("p1", cohesion, friction),), trend=45.0, **analysis)


def orientation_tutorial(all_combinations: bool = True, **settings):
    """Spec 013: the tutorial of the orientations of the tunnel of the reference program as its file has it
    (``_reference.ORIENTATION_TUTORIAL_JOINTS``), its block of orientations with every combination; ``settings`` change
    the part ``orientation``."""

    from _reference import ORIENTATION_TUTORIAL_JOINTS

    project = project_with(QUICK_START_SECTION, list(ORIENTATION_TUTORIAL_JOINTS),
                           properties=(joint_property("rough", 10.0, 35.0), joint_property("smooth", 0.0, 20.0)),
                           trend=45.0)
    settings["all_combinations"] = all_combinations
    return project.with_section("orientation", replace(project.section("orientation"), **settings))


def intersecting_tunnels():
    """R01-01 (spec 005, decision 14): the example of two intersecting tunnels drawn from a plan
    (``_reference.INTERSECTING_SECTION``): axis 0/90, three joints of φ 30° and no cohesion, γ 2.7 t/m³."""

    from _reference import INTERSECTING_JOINTS, INTERSECTING_SECTION

    return project_with(INTERSECTING_SECTION, list(INTERSECTING_JOINTS), properties=(joint_property("p1", 0.0, 30.0),),
                        plunge=90.0, unit_weight=2.7 * 9.80665)


def orientation_combination(combination):
    """R01-01: the tutorial of the orientations of the tunnel with this combination of its five joints, axis 45/0."""

    from _reference import ORIENTATION_TUTORIAL_JOINTS

    return project_with(QUICK_START_SECTION, list(ORIENTATION_TUTORIAL_JOINTS), combination=tuple(combination),
                        properties=(joint_property("rough", 10.0, 35.0), joint_property("smooth", 0.0, 20.0)),
                        trend=45.0)


def tail_project(trend: float, combination):
    """R01-03 (spec 005, decision 17): the five joints of the tutorial of joint combinations on its section, with the axis
    of trend ``trend`` (060: the tutorial; 088: the model of joint combinations, γ 26.5 kN/m³)."""

    from _reference import TAIL_MODEL_UNIT_WEIGHT

    weight = TAIL_MODEL_UNIT_WEIGHT if trend == 88.0 else 27.0
    return project_with(COMBINATIONS_SECTION, COMBINATIONS_JOINTS, combination=tuple(combination), trend=float(trend),
                        unit_weight=weight)


def cavern(turn: float = 0.0):
    """R01-03 (spec 005, decision 17): the cavern example, its third joint (60/270, parallel to the axis 000/00) turned
    by ``turn`` degrees in dip direction."""

    from _reference import CAVERN_JOINTS, CAVERN_SECTION, CAVERN_UNIT_WEIGHT

    joints = [(dip, direction, "p1") for dip, direction in CAVERN_JOINTS]
    joints[2] = (joints[2][0], joints[2][1] + turn, "p1")
    return project_with(CAVERN_SECTION, joints, properties=(joint_property("p1", 0.0, 30.0),),
                        unit_weight=CAVERN_UNIT_WEIGHT)


def spike_sample(turn: tuple[int, int, float] | None = None):
    """R01-03 (spec 005, decision 17): sample 936 of the probabilistic tutorial of importing joints; ``turn`` = (joint 0 to
    2, 0 dip or 1 dip direction, degrees) turns one joint."""

    from _reference import SPIKE_SAMPLE

    joints = [list(j) for j in SPIKE_SAMPLE["joints"]]
    if turn is not None:
        joints[turn[0]][turn[1]] += turn[2]
    return project_with(COMBINATIONS_SECTION, [(d, a % 360.0, "p1") for d, a in joints], end_wedges=False)
