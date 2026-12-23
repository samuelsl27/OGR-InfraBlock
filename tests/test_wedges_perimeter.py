# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-1 to RF-5: where the largest perimeter wedge of a code sits in the section."""

from __future__ import annotations

import math

import numpy as np
from _reference import QUICK_START_SECTION
from ogr_coreblock.orientation import plane_normal

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.section.geometry import area, canonical
from ogr_infrablock.core.wedges.perimeter import (
    PlaneCone,
    apex_angle,
    code_text,
    plane_cone,
    pyramid,
    region,
    triangulate,
)


def normals(*joints):
    return plane_normal([dip for dip, _ in joints], [direction for _, direction in joints]).vector


#: the example of the theory manual of the reference program (§7): a square tunnel of 3 × 3 m, axis to
#: the north and horizontal, joints 45/000, 45/060 and 45/300
SQUARE_3 = canonical([(-1.5, 0.0), (1.5, 0.0), (1.5, 3.0), (-1.5, 3.0)])
MANUAL_JOINTS = normals((45, 0), (45, 60), (45, 300))


def test_the_code_reads_joint_1_first_with_1_for_its_lower_half_space():
    assert [code_text(c) for c in (0, 3, 7)] == ["000", "011", "111"]
    # the roof wedge of the manual is below joints 2 and 3 and above joint 1 (code 011): its pyramid opens
    # downwards, every edge points down
    roof = pyramid(MANUAL_JOINTS, 3)
    assert (roof.edges[:, 2] < 0).all()
    for e, (i, j, k) in enumerate(((0, 1, 2), (0, 2, 1), (1, 2, 0))):
        assert abs(roof.edges[e] @ roof.normals[i]) < 1e-15 and abs(roof.edges[e] @ roof.normals[j]) < 1e-15
        assert roof.edges[e] @ roof.normals[k] < 0


def test_the_apex_of_the_roof_wedge_of_the_manual_is_where_its_sides_touch_the_corners():
    # the plane cone of the roof wedge is 60° wide and points down: its sides touch the two upper corners
    # and its apex is 1.5 / tan 30° above the roof (the manual: 3.375 m³, checked in the measures)
    cone = plane_cone(pyramid(MANUAL_JOINTS, 3), axes(0.0, 0.0))
    where = region(SQUARE_3, cone)
    assert np.allclose(where.apex, (0.0, 3.0 + 1.5 / math.tan(math.radians(30.0))), rtol=0, atol=1e-12)
    assert sorted(where.outline[1:]) == [(-1.5, 3.0), (1.5, 3.0)]
    assert where.segments == (3,)  # the roof: from vertex 3 (1.5, 3) to vertex 4 (−1.5, 3)
    assert where.edge_segments[0] == () and where.edge_segments[-1] == ()


def test_two_codes_of_the_default_joints_are_prismatic_in_a_horizontal_tunnel():
    # RF-3: a pyramid that holds the direction of the axis projects on a cone of 180° or more
    joints = normals((45, 180), (45, 60), (45, 300))
    prismatic = [c for c in range(8) if plane_cone(pyramid(joints, c), axes(0.0, 0.0)) is None]
    assert len(prismatic) == 2
    # the two are complementary: the pyramid of one is the other turned round
    assert prismatic[0] + prismatic[1] == 7


def test_a_corner_narrower_than_the_cone_holds_the_apex_and_there_is_no_wedge():
    square = canonical([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    wide = PlaneCone(np.array([math.cos(math.radians(-10)), math.sin(math.radians(-10))]),
                     np.array([math.cos(math.radians(100)), math.sin(math.radians(100))]))
    assert region(square, wide) is None
    narrow = PlaneCone(np.array([math.cos(math.radians(30)), math.sin(math.radians(30))]),
                       np.array([math.cos(math.radians(60)), math.sin(math.radians(60))]))
    assert region(square, narrow) is not None


def test_in_a_section_with_a_step_the_floor_wedge_takes_the_rock_of_the_recess():
    # RF-5: the quick-start section of the reference program has a stepped floor; its floor wedge (code 000)
    # rests on the lower floor, the riser and the upper floor, and its region holds the rock of the step
    joints = normals((60, 30), (60, 150), (60, 270))
    section = canonical(QUICK_START_SECTION)
    where = region(section, plane_cone(pyramid(joints, 0), axes(45.0, 0.0)))
    assert where.segments == (1, 2, 3)
    assert (273.0, 306.0) in where.outline  # the corner of the step, the rock of the recess inside


def test_the_triangles_of_a_polygon_cover_it():
    polygon = [(0.0, 0.0), (4.0, 0.0), (4.0, 3.0), (2.0, 1.0), (0.0, 3.0)]  # a notch at the top
    triangles = triangulate(polygon)
    assert len(triangles) == 3
    assert math.isclose(sum(area([polygon[i] for i in t]) for t in triangles), area(polygon), rel_tol=1e-12)


def test_the_apex_angle_of_the_quick_start_tutorial_is_that_of_the_reference():
    # RF-12: three joints of the quick-start tutorial (60° apart in dip, 120° in direction) give 79.1066°
    # for every wedge (the reference: 79.106605350868719)
    joints = normals((60, 30), (60, 150), (60, 270))
    assert {round(apex_angle(pyramid(joints, c), axes(45.0, 0.0)), 9) for c in range(8)} == {round(79.106605350868719, 9)}
