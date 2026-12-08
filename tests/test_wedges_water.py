# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, T5: the water in the calculation of the wedges (``core.wedges.compute``) — RF-6, RF-8, RF-9 (data),
RF-17, RF-18 (data).

Validated against the tutorial of a vertical shaft of the reference program (rule 1; its captures in
``../Referencias/``, numbers in ``_reference.py``): the factor of safety, the resisting and driving forces, the
required support pressure and the twelve joint water forces of its three captures with water, to half a unit of
the last figure published (non-functional requirement of the spec)."""

from __future__ import annotations

import math
from dataclasses import replace

from _reference import QUICK_START_SECTION, SHAFT_TUTORIAL, SHAFT_TUTORIAL_JOINTS, SHAFT_TUTORIAL_SECTION
from _wedge_projects import joint_property, project_with, quick_start, with_boundaries

from ogr_coreblock.mechanics import FailureMode

from ogr_infrablock.core.section.boundaries import Surface
from ogr_infrablock.core.water.model import WaterPressure
from ogr_infrablock.core.wedges.compute import compute_wedges

#: kN per MN and kPa per MPa: the reference writes MN and MPa
MEGA = 1000.0
#: half a unit of the third decimal it publishes
HALF = 0.0005


def _shaft(length: float | None, distance: float | None):
    """Its tutorial: J1 60/180, J2 90/060, J3 55/300 of one property (φ 35°), γ 27 kN/m³; water by the distance
    above the roof end (None: dry); the length of the shaft ticked (None: not)."""

    water = WaterPressure() if distance is None else WaterPressure("distance", distance=distance)
    prop = replace(joint_property("p1", 0.0, 35.0), water=water)
    project = project_with(SHAFT_TUTORIAL_SECTION, [(d, dd, "p1") for d, dd in SHAFT_TUTORIAL_JOINTS],
                           properties=(prop,), mode="shaft", end_wedges=False)
    if length is not None:
        project = project.with_section("excavation", replace(project.section("excavation"), length_on=True,
                                                             length=length))
    return project


def _near(value: float, published: float) -> bool:
    return abs(value / MEGA - published) <= HALF + 1e-12


def test_the_shaft_tutorial_dry_gives_its_four_wedges():
    wedges = {w.number: w for w in compute_wedges(_shaft(100.0, None)).wedges if w.valid}
    assert sorted(wedges) == [2, 4, 5, 7]
    for number, expected in SHAFT_TUTORIAL["dry"].items():
        assert abs(wedges[number].fs - expected["fs"]) <= HALF, number
        assert _near(wedges[number].weight, expected["weight"]), number
        assert wedges[number].joints[0].water_force == 0.0 and not wedges[number].water_raises_fs


def test_rf8_rf9_the_shaft_tutorial_with_water_gives_every_number_of_its_captures():
    for case, published in SHAFT_TUTORIAL.items():
        if case == "dry":
            continue
        length, distance = case
        result = compute_wedges(_shaft(length, distance))
        assert result.notes == (), [n.english for n in result.notes]
        wedges = {w.number: w for w in result.wedges if w.valid}
        for number, expected in published.items():
            wedge = wedges[number]
            assert abs(wedge.fs - expected["fs"]) <= HALF, (case, number, wedge.fs)
            if "resisting" not in expected:
                continue
            assert _near(wedge.resisting_force, expected["resisting"]), (case, number)
            assert _near(wedge.driving_force, expected["driving"]), (case, number)
            assert _near(wedge.required_pressure, expected["pressure"]), (case, number)
            for joint, force in zip(wedge.joints, expected["water"]):
                assert _near(joint.water_force, force), (case, number, joint.number, joint.water_force)


def test_the_water_can_lift_a_wedge_off_all_its_joints():
    # its East wedge [7] with the phreatic surface at the roof end: «lost contact along all three joints»
    east = compute_wedges(_shaft(10.0, 0.0)).wedge(7)
    assert east.mode == int(FailureMode.FALLS) and east.fs == 0.0 and east.resisting_force == 0.0


def test_rf17_a_shaft_without_a_length_has_no_water_and_says_why():
    result = compute_wedges(_shaft(None, 0.0))
    assert [n.code for n in result.notes] == ["water.no_length"]
    assert all(j.water_force == 0.0 for w in result.wedges if w.valid for j in w.joints)
    assert abs(result.wedge(2).fs - SHAFT_TUTORIAL["dry"][2]["fs"]) <= HALF


def _constant(project, pressure: float, keys=None):
    """``project`` with a constant water pressure in its properties (those of ``keys``; all by default)."""

    joints = project.section("joints")
    properties = tuple(replace(p, water=WaterPressure("constant", pressure=pressure))
                       if keys is None or p.key in keys else p for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=properties))


def test_rf6_only_the_faces_of_the_joints_carry_water_not_those_of_a_cut_nor_the_free_ones():
    # a constant pressure gives u·A on each joint, A its area once cut (spec 006): the faces of the truncation
    # surface and those on the excavation carry nothing; the end wedges of a tunnel take the same water (decision 9)
    project = with_boundaries(_constant(quick_start(), 30.0),
                              truncation=Surface(((260.0, 321.0), (280.0, 321.0))))
    result = compute_wedges(project)
    roof = result.wedge(8)
    assert roof.truncated_by == ("truncation_surface",)
    for wedge in result.wedges:
        if not wedge.valid:
            continue
        for joint in wedge.joints:
            assert math.isclose(joint.water_force, 30.0 * joint.area, rel_tol=1e-12), (wedge.number, joint.number)
    assert result.wedge(9).joints[0].water_force > 0.0 and result.wedge(10).joints[0].water_force > 0.0


def test_rf18_a_wedge_whose_factor_of_safety_rises_with_the_water_says_so():
    # steep joints: the roof wedge falls dry, and the water on J3 presses it against the other two
    box = ((-3.0, 0.0), (3.0, 0.0), (3.0, 6.0), (-3.0, 6.0))
    props = (joint_property("dry", 0.0, 35.0), joint_property("wet", 0.0, 35.0))
    project = project_with(box, [(85, 0, "dry"), (80, 120, "dry"), (75, 240, "wet")], properties=props,
                           end_wedges=False)
    dry = compute_wedges(project).wedge(8)
    wet = compute_wedges(_constant(project, 50.0, ("wet",))).wedge(8)
    assert dry.fs == 0.0 and wet.fs > 0.6 and wet.water_raises_fs and not dry.water_raises_fs
    # and one that it lowers does not say it
    lowered = compute_wedges(_constant(quick_start(), 20.0)).wedge(3)
    assert lowered.fs < 1.059 and not lowered.water_raises_fs
    assert compute_wedges(_constant(quick_start(), 20.0)).data()["wedges"][1]["water_raises_fs"] is False


def test_rf17_a_type_of_the_other_mode_gives_no_water_and_the_result_says_it():
    joints = quick_start().section("joints")
    properties = tuple(replace(p, water=WaterPressure("distance", distance=5.0)) for p in joints.properties)
    result = compute_wedges(quick_start().with_section("joints", replace(joints, properties=properties)))
    assert [n.code for n in result.notes] == ["water.mode", "water.mode"]  # one per property of the combination
    assert all(j.water_force == 0.0 for w in result.wedges if w.valid for j in w.joints)


def test_rf9_the_water_force_of_each_joint_is_a_datum_of_the_result():
    data = compute_wedges(_shaft(10.0, 0.0)).data()
    west = next(w for w in data["wedges"] if w["number"] == 2)
    assert [round(j["water_force"] / MEGA, 3) for j in west["joints"]] == [0.163, 0.442, 0.100]
    assert west["water_raises_fs"] is False


def test_rf3_raising_the_water_table_one_metre_adds_the_unit_weight_by_the_area_of_each_joint():
    # the quick-start section is at x 264–278, y 303–320: water tables by elevation in those coordinates, above
    # every wedge, so the whole of each face is below them
    assert QUICK_START_SECTION[0] == (264.5, 303.0)

    def wedges(elevation):
        joints = quick_start().section("joints")
        properties = tuple(replace(p, water=WaterPressure("elevation", elevation=elevation)) for p in joints.properties)
        return compute_wedges(quick_start().with_section("joints", replace(joints, properties=properties)))

    low, high = wedges(340.0), wedges(341.0)
    for a, b in zip(low.wedges, high.wedges):
        if a.valid:
            for ja, jb in zip(a.joints, b.joints):
                assert math.isclose(jb.water_force - ja.water_force, 9.81 * ja.area, rel_tol=1e-9), a.number


def test_rf13_a_grid_that_does_not_reach_the_wedges_says_how_many_points_needed_the_secondary_methods():
    from ogr_infrablock.core.water.model import PressureGrid, Water

    joints = quick_start().section("joints")
    properties = tuple(replace(p, water=WaterPressure("grid")) for p in joints.properties)
    project = quick_start().with_section("joints", replace(joints, properties=properties))
    # a linear pore pressure over a small square away from the wedges: Delaunay gives no value there
    rows = tuple((x, y, 400.0 - 1.0 * y) for x, y in ((200.0, 300.0), (210.0, 300.0), (200.0, 310.0), (210.0, 310.0)))
    result = compute_wedges(project.with_section("water", Water(PressureGrid("pore_pressure", "delaunay", rows))))
    [note] = result.notes
    assert note.code == "water.secondary" and int(note.fields["count"]) == int(note.fields["total"]) > 0
    # the secondary method (the spline of a linear field) gives the linear pressure: 400 − y on each face
    roof = result.wedge(8)
    assert all(j.water_force > 0.0 for j in roof.joints)
    # with the method that reaches everywhere nothing is said
    reached = compute_wedges(project.with_section("water", Water(PressureGrid("pore_pressure", "thin_plate_spline",
                                                                                rows))))
    assert reached.notes == ()
    for a, b in zip(result.wedges, reached.wedges):
        if a.valid:
            assert all(math.isclose(x.water_force, y.water_force, rel_tol=1e-6) for x, y in zip(a.joints, b.joints))
