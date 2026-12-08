# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: circles and the section templates (``core.section.templates``), without Qt.

T4 (RF-8, RF-31, RF-32). References: the inscribed regular polygon (area ½·n·R²·sin(2π/n)); the
area of a disc above a chord at distance h below its centre, πR² − (R²·acos(h/R) − h·√(R² − h²));
a half disc on a rectangle, B·H + π·B²/8; the chord 2·√(R² − h²).
"""

from __future__ import annotations

import math

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.section import geometry as g
from ogr_infrablock.core.section import templates as t
from ogr_infrablock.core.section.model import Section, check


def _rel(a, b):
    return abs(a - b) / abs(b)


# ------------------------------------------------------------ circles (RF-8)


def test_a_circle_is_cut_into_the_segments_asked_or_into_those_of_the_length_asked():
    assert t.circle_segments(5.0, segments=40) == (40, None)
    # 2·π·5 / 0.1 = 314.16 → 315 segments (the default approximate length of the reference program)
    assert t.circle_segments(5.0, length=0.1) == (315, None)
    assert t.CIRCLE_SEGMENTS == 40 and t.SEGMENT_LENGTH == 0.1


def test_fewer_than_eight_segments_make_eight_and_say_so():
    for asked in ({"segments": 3}, {"length": 6.0}):
        n, note = t.circle_segments(5.0, **asked)
        assert n == 8 and note.english == "The circle was made with 8 segments, the fewest allowed"


def test_a_circle_has_its_vertices_on_the_circle_anticlockwise():
    points = t.circle((10.0, -2.0), 5.0, 40)
    assert len(points) == 40
    assert all(abs(math.hypot(x - 10.0, y + 2.0) - 5.0) < 1e-12 for x, y in points)
    assert g.signed_area(points) > 0
    assert _rel(g.area(points), 0.5 * 40 * 25 * math.sin(2 * math.pi / 40)) < 1e-12


# ------------------------------------------------------------ templates (RF-31)


def test_the_circular_template_is_the_circle_of_its_radius():
    section = t.template("circular", centre=(1.0, 2.0), radius=3.0, segments=40)
    assert isinstance(section, Section) and section.count == 40
    assert _rel(section.area, 0.5 * 40 * 9 * math.sin(2 * math.pi / 40)) < 1e-12


def test_the_horseshoe_is_an_arc_closed_by_a_floor_at_its_depth():
    r, h = 5.0, 3.0
    section = t.template("horseshoe", radius=r, depth=h, segments=40)
    # the floor: two vertices at y = −h, 2·√(R² − h²) apart
    floor = [p for p in section.vertices if abs(p[1] + h) < 1e-12]
    assert len(floor) == 2 and abs(abs(floor[0][0] - floor[1][0]) - 2 * math.sqrt(r * r - h * h)) < 1e-12
    # the arc: ⌈40·θ/2π⌉ segments for its sweep θ = π + 2·asin(h/R), so one vertex more
    sweep = math.pi + 2 * math.asin(h / r)
    assert section.count == math.ceil(40 * sweep / (2 * math.pi)) + 1
    exact = math.pi * r * r - (r * r * math.acos(h / r) - h * math.sqrt(r * r - h * h))
    assert _rel(t.template("horseshoe", radius=r, depth=h, segments=400).area, exact) < 1e-3


def test_the_d_shape_is_a_half_circle_on_straight_walls():
    b, w = 10.0, 4.0
    section = t.template("d_shaped", width=b, wall=w, segments=40)
    assert section.count == 20 + 1 + 2  # a half circle of 20 segments, and the two corners of the floor
    assert g.bounds(section.vertices) == (-5.0, -4.0, 5.0, 5.0)
    exact = b * w + math.pi * b * b / 8
    assert _rel(t.template("d_shaped", width=b, wall=w, segments=400).area, exact) < 1e-3


def test_templates_give_valid_sections_in_canonical_form():
    for kind in t.KINDS:
        section = t.template(kind)
        assert check(section.vertices).section == section


def test_impossible_dimensions_are_refused_by_their_name():
    for kind, dims, path in (("circular", {"radius": 0.0}, "radius"),
                             ("horseshoe", {"radius": 5.0, "depth": 5.0}, "depth"),
                             ("horseshoe", {"depth": -1.0}, "depth"),
                             ("d_shaped", {"width": -2.0}, "width"),
                             ("d_shaped", {"wall": 0.0}, "wall")):
        try:
            t.template(kind, **dims)
        except FieldError as error:
            assert error.path == path, (kind, dims, error.path)
        else:
            raise AssertionError(f"{kind} {dims} accepted")
    try:
        t.template("oval")
    except FieldError as error:
        assert error.said.code == "field.choice"
    else:
        raise AssertionError("an unknown template was accepted")


# ------------------------------------------------------------ the section of a new project (RF-32)


def test_a_new_project_opens_a_circle_of_radius_5_centred_at_the_origin_with_40_segments():
    section = t.default_section()
    assert section.count == 40
    assert all(abs(math.hypot(x, y) - 5.0) < 1e-12 for x, y in section.vertices)
    assert section.vertices[0] == (-5.0, section.vertices[0][1])  # the least X first (RF-22)
    assert t.DEFAULTS == {"centre": (0.0, 0.0), "radius": 5.0, "depth": 3.0, "width": 10.0, "wall": 4.0,
                          "segments": 40}


# ------------------------------------------------------------ T5: arcs (RF-9)


def _on_circle(points, centre, radius):
    return all(abs(math.hypot(x - centre[0], y - centre[1]) - radius) / radius < 1e-12 for x, y in points)


def test_an_arc_by_three_points_runs_from_the_last_vertex_through_the_second_to_the_third():
    start, through, end = (5.0, 0.0), (0.0, 5.0), (-5.0, 0.0)
    points = t.arc_three_points(start, through, end, segments=10)
    assert len(points) == 10 and points[-1] == end
    assert _on_circle(points, (0.0, 0.0), 5.0)
    assert all(y > 0 for _, y in points[:-1])  # over the top, through the second point
    # clockwise when the second point is below
    below = t.arc_three_points(start, (0.0, -5.0), end, segments=10)
    assert all(y < 0 for _, y in below[:-1])


def test_an_arc_by_centre_and_angle_turns_anticlockwise_for_a_positive_angle():
    points = t.arc_centre_angle((2.0, 0.0), (0.0, 0.0), 90.0, segments=4)
    assert len(points) == 4 and _on_circle(points, (0.0, 0.0), 2.0)
    assert abs(points[-1][0]) < 1e-15 and abs(points[-1][1] - 2.0) < 1e-15
    back = t.arc_centre_angle((2.0, 0.0), (0.0, 0.0), -90.0, segments=4)
    assert abs(back[-1][1] + 2.0) < 1e-15


def test_an_arc_by_end_and_radius_is_the_minor_arc_and_the_sign_gives_the_sense():
    start, end = (1.0, 0.0), (0.0, 1.0)
    left = t.arc_end_radius(start, end, 1.0, segments=8)
    assert left[-1] == end and _on_circle(left, (0.0, 0.0), 1.0)  # anticlockwise: centre at the origin
    right = t.arc_end_radius(start, end, -1.0, segments=8)
    assert right[-1] == end and _on_circle(right, (1.0, 1.0), 1.0)  # clockwise: centre at (1, 1)


def test_an_arc_by_length_takes_as_many_segments_as_give_that_length():
    # a quarter of a circle of radius 2 is π long: segments of about 0.1 make ⌈31.4⌉ = 32
    assert len(t.arc_centre_angle((2.0, 0.0), (0.0, 0.0), 90.0, length=0.1)) == 32
    assert t.ARC_SEGMENTS == 10


def test_an_arc_that_cannot_be_made_says_why():
    for make, code in ((lambda: t.arc_three_points((0, 0), (1, 1), (2, 2), segments=4), "section.arc_line"),
                       (lambda: t.arc_end_radius((0, 0), (4, 0), 1.0, segments=4), "section.arc_radius"),
                       (lambda: t.arc_centre_angle((0, 0), (0, 0), 90.0, segments=4), "section.arc_centre")):
        try:
            make()
        except FieldError as error:
            assert error.said.code == code
        else:
            raise AssertionError(code)
