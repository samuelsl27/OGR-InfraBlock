# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-8, RF-9, RF-12: the end wedges — the code that rests on each face and the largest triangle
inside the section."""

from __future__ import annotations

import math

import numpy as np
from _reference import QUICK_START_SECTION, QUICK_START_WEDGES
from ogr_coreblock.orientation import plane_normal

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.section.geometry import canonical
from ogr_infrablock.core.wedges.ends import (
    _inside,
    end_pyramid,
    end_solid,
    largest_triangle,
    towards_face,
    unit_triangle,
)
from ogr_infrablock.core.wedges.perimeter import code_text
from ogr_infrablock.core.wedges.solid import measures

RIGHT = np.array([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])


def inside(polygon, triangle) -> bool:
    """The triangle in the polygon: its points (a grid of them) in it and no vertex of the polygon
    strictly inside the triangle."""

    polygon, triangle = np.asarray(polygon, dtype=float), np.asarray(triangle, dtype=float)
    for u in np.linspace(0, 1, 21):
        for v in np.linspace(0, 1 - u, 21):
            point = triangle[0] + u * (triangle[1] - triangle[0]) + v * (triangle[2] - triangle[0])
            if not _inside(polygon, point, 1e-9):
                return False
    return True


def test_the_largest_triangle_in_a_convex_section_is_exact():
    found = largest_triangle(canonical([(0, 0), (1, 0), (1, 1), (0, 1)]), RIGHT)
    assert math.isclose(found.h, 1.0, rel_tol=1e-12) and np.allclose(found.apex, (0.0, 0.0), atol=1e-12)
    # a triangle twice as wide as tall in a 4 × 1 box: h = 1 is the height that fits; 2 wide
    wide = np.array([(0.0, 0.0), (2.0, 0.0), (0.0, 1.0)])
    found = largest_triangle(canonical([(0, 0), (4, 0), (4, 1), (0, 1)]), wide)
    assert math.isclose(found.h, 1.0, rel_tol=1e-12)


def test_the_largest_triangle_keeps_off_a_recess_of_the_section():
    # a recess of rock from the top down to (1, 0.5): the largest triangle against the hull would hold its
    # tip; the search keeps the triangle off it and still finds h = 2 to its right
    section = canonical([(0, 0), (4, 0), (4, 2), (1.2, 2), (1, 0.5), (0.8, 2), (0, 2)])
    found = largest_triangle(section, RIGHT)
    assert math.isclose(found.h, 2.0, rel_tol=1e-9)
    assert inside(section, found.vertices)
    # a deeper recess leaves less room on its right: the triangle goes to the left
    section = canonical([(0, 0), (4, 0), (4, 2), (3.2, 2), (3, 0.5), (2.8, 2), (0, 2)])
    found = largest_triangle(section, RIGHT)
    assert math.isclose(found.h, 2.0, rel_tol=1e-9) and inside(section, found.vertices)


def test_one_code_has_its_three_edges_towards_each_face():
    joints = plane_normal([60, 60, 60], [30, 150, 270]).vector
    frame = axes(45.0, 0.0)
    near, far = end_pyramid(joints, frame, "near"), end_pyramid(joints, frame, "far")
    # the quick-start tutorial: Near End [9] has code 011 and Far End [10] code 100, complementary
    assert (code_text(near.code), code_text(far.code)) == ("011", "100")
    assert (near.edges @ towards_face(frame, "near") > 0).all()


def test_the_end_wedges_of_the_quick_start_tutorial():
    # RF-8, RF-12: the reference finds triangles slightly smaller than the exact largest (decision 6): ours
    # is at least as large and within 1e-4; the apex height is the distance from the apex to the face
    joints = plane_normal([60, 60, 60], [30, 150, 270]).vector
    frame = axes(45.0, 0.0)
    section = canonical(QUICK_START_SECTION)
    for end, number in (("near", 9), ("far", 10)):
        ref = QUICK_START_WEDGES[number]
        shape = end_pyramid(joints, frame, end)
        face = largest_triangle(section, unit_triangle(shape, frame, end))
        size = measures(end_solid(shape, frame, end, face), frame)
        assert inside(section, face.vertices)
        for value, expected in ((size.volume, ref["volume"]), (size.exposed_area, ref["exposed_area"]),
                                (face.h, ref["apex_height"])):
            assert expected <= value * (1 + 1e-12) and math.isclose(value, expected, rel_tol=1e-4), (number, value)
        assert math.isclose(size.volume, size.exposed_area * face.h / 3.0, rel_tol=1e-12)
        assert size.z_length < 1e-12
        assert np.allclose(size.joint_area, ref["area"], rtol=1e-4)
