# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006: how a wedge is cut (``core.wedges.truncation`` and ``core.wedges.solid``), without Qt.

T3: RF-3, RF-10 — the region of a wedge cut by polylines in the plane of the section: the pieces that touch
the excavation, each side with its kind, against areas worked out by hand. T4: RF-15, RF-20 — the cut wedge
as a block of OGR-CoreBlock, against closed solutions (1 − (1 − t)³ of the volume, apex height t·h).
"""

from __future__ import annotations

import math

from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.wedges.truncation import EXCAVATION, JOINT, Side, cut_region

#: a square region whose floor (segment 1 of a section) is the excavation; its other sides are joints
SQUARE = ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
SIDES = (Side(EXCAVATION, (1,)), Side(JOINT), Side(JOINT), Side(JOINT))


def _areas(pieces) -> list[float]:
    return sorted(round(geometry.area(piece.points), 12) for piece in pieces)


def test_a_line_across_the_region_keeps_the_side_of_the_excavation():
    pieces = cut_region(SQUARE, SIDES, [(((-5.0, 4.0), (15.0, 4.0)), False, "ground_surface")])
    assert len(pieces) == 1 and _areas(pieces) == [40.0]
    piece = pieces[0]
    assert geometry.signed_area(piece.points) > 0.0  # anticlockwise, as the region
    kinds = {(side.kind, side.source) for side in piece.sides}
    assert kinds == {(EXCAVATION, None), (JOINT, None), ("clip", "ground_surface")}
    excavation = [side for side in piece.sides if side.kind == EXCAVATION]
    assert excavation == [Side(EXCAVATION, (1,))]


def test_rf5_a_surface_that_ends_inside_the_region_does_not_cut_it():
    assert cut_region(SQUARE, SIDES, [(((-5.0, 4.0), (5.0, 4.0)), False, "ground_surface")]) is None
    # nor one that does not reach it
    assert cut_region(SQUARE, SIDES, [(((-5.0, 14.0), (15.0, 14.0)), False, "ground_surface")]) is None


def test_two_surfaces_the_wedge_is_what_is_inside_both():
    cuts = [(((-5.0, 6.0), (15.0, 6.0)), False, "ground_surface"),
            (((-5.0, 4.0), (15.0, 4.0)), False, "truncation_surface")]
    pieces = cut_region(SQUARE, SIDES, cuts)
    assert _areas(pieces) == [40.0]
    assert {side.source for side in pieces[0].sides if side.kind == "clip"} == {"truncation_surface"}
    # crossing each other inside the region: below both
    crossing = [(((-5.0, 2.0), (15.0, 8.0)), False, "ground_surface"),
                (((-5.0, 8.0), (15.0, 2.0)), False, "truncation_surface")]
    pieces = cut_region(SQUARE, SIDES, crossing)
    # below the lower of the two lines: y ≤ 3.5 + 0.3 x up to x = 5, then y ≤ 6.5 − 0.3 x
    assert _areas(pieces) == [round(2 * (3.5 * 5 + 0.15 * 25), 12)]
    assert {side.source for side in pieces[0].sides if side.kind == "clip"} == {"ground_surface",
                                                                                 "truncation_surface"}


def test_a_closed_surface_round_the_excavation_keeps_what_is_inside_it():
    ring = ((-1.0, -1.0), (11.0, -1.0), (11.0, 5.0), (-1.0, 5.0))
    pieces = cut_region(SQUARE, SIDES, [(ring, True, "truncation_surface")])
    assert _areas(pieces) == [50.0]


def test_a_surface_that_touches_the_excavation_leaves_a_piece_on_each_side():
    vee = ((-5.0, 10.0), (5.0, 0.0), (15.0, 10.0))
    pieces = cut_region(SQUARE, SIDES, [(vee, False, "ground_surface")])
    assert _areas(pieces) == [12.5, 12.5]
    for piece in pieces:
        assert any(side.kind == EXCAVATION for side in piece.sides)


def test_a_surface_along_a_side_of_the_region_does_not_cut_it():
    assert cut_region(SQUARE, SIDES, [(((0.0, -5.0), (0.0, 15.0)), False, "truncation_surface")]) is None


def test_collinear_sides_of_one_kind_are_one_side_and_the_segments_are_kept():
    # a region whose excavation is two segments on one line (3 and 4), cut above them
    region = ((0.0, 0.0), (5.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
    sides = (Side(EXCAVATION, (3,)), Side(EXCAVATION, (4,)), Side(JOINT), Side(JOINT), Side(JOINT))
    pieces = cut_region(region, sides, [(((-5.0, 4.0), (15.0, 4.0)), False, "ground_surface")])
    assert _areas(pieces) == [40.0]
    excavation = [side for side in pieces[0].sides if side.kind == EXCAVATION]
    assert [side.segments for side in excavation] == [(3, 4)]
    assert len(pieces[0].points) == 4


# ------------------------------------------------------------ T4: the cut wedge as a block (RF-15, RF-20)

from ogr_coreblock.orientation import plane_normal  # noqa: E402

from ogr_infrablock.core.excavation.frame import axes  # noqa: E402
from ogr_infrablock.core.section.geometry import canonical  # noqa: E402
from ogr_infrablock.core.wedges import ends  # noqa: E402
from ogr_infrablock.core.wedges.perimeter import apex_height, plane_cone, pyramid, region  # noqa: E402
from ogr_infrablock.core.wedges.solid import cut_solid, measures, perimeter_solid  # noqa: E402
from ogr_infrablock.core.wedges.truncation import region_sides  # noqa: E402

#: the example of the theory manual of the reference program (§7): a square tunnel of 3 × 3 m, axis to the
#: north and horizontal, joints 45/000, 45/060 and 45/300; its roof wedge (code 011) is 3.375 m³
SQUARE_3 = canonical([(-1.5, 0.0), (1.5, 0.0), (1.5, 3.0), (-1.5, 3.0)])
MANUAL_JOINTS = plane_normal([45.0, 45.0, 45.0], [0.0, 60.0, 300.0]).vector


def test_the_roof_wedge_cut_at_a_fraction_t_of_its_height_keeps_1_minus_1_minus_t_cubed():
    frame = axes(0.0, 0.0)
    roof = pyramid(MANUAL_JOINTS, 3)
    where = region(SQUARE_3, plane_cone(roof, frame))
    whole = measures(perimeter_solid(where, roof, frame), frame)
    assert math.isclose(whole.volume, 3.375, rel_tol=1e-12)
    h = where.apex[1] - 3.0
    for t in (0.5, 0.3, 0.9):
        line = (((-10.0, 3.0 + t * h), (10.0, 3.0 + t * h)), False, "ground_surface")
        pieces = cut_region(where.outline, region_sides(where.edge_segments), [line])
        size = measures(cut_solid(pieces, roof, where.apex, frame), frame)
        assert math.isclose(size.volume, whole.volume * (1.0 - (1.0 - t) ** 3), rel_tol=1e-12), t
        # RF-20, decision 6: the apex height is that of the highest point of the cut region
        height = max(apex_height(SQUARE_3, point) for piece in pieces for point in piece.points)
        assert math.isclose(height, t * h, rel_tol=1e-12), t
        # the face of the cut is a clip, not a joint nor exposed: the exposed area does not change
        assert size.clip_area["ground_surface"] > 0.0
        assert math.isclose(size.exposed_area, whole.exposed_area, rel_tol=1e-12)
        assert (size.joint_area < whole.joint_area).all()
    # 7/8 at half the height, the case of the spec
    pieces = cut_region(where.outline, region_sides(where.edge_segments),
                        [(((-10.0, 3.0 + h / 2), (10.0, 3.0 + h / 2)), False, "truncation_surface")])
    assert math.isclose(measures(cut_solid(pieces, roof, where.apex, frame), frame).volume, 3.375 * 7 / 8,
                        rel_tol=1e-12)


def test_an_end_wedge_cut_by_a_plane_at_a_distance_d_keeps_1_minus_1_minus_d_over_h_cubed():
    frame = axes(0.0, 0.0)
    for end in ("near", "far"):
        shape = ends.end_pyramid(MANUAL_JOINTS, frame, end)
        face = ends.largest_triangle(SQUARE_3, ends.unit_triangle(shape, frame, end))
        whole = measures(ends.end_solid(shape, frame, end, face), frame)
        source = "near_end_plane" if end == "near" else "far_end_plane"
        for d in (face.h / 2, 0.3 * face.h):
            size = measures(ends.end_solid(shape, frame, end, face, cut=(d, source)), frame)
            assert math.isclose(size.volume, whole.volume * (1.0 - (1.0 - d / face.h) ** 3), rel_tol=1e-12)
            assert size.clip_area[source] > 0.0
            assert math.isclose(size.exposed_area, whole.exposed_area, rel_tol=1e-12)
        # a plane beyond the apex cuts nothing: its face has no area
        beyond = measures(ends.end_solid(shape, frame, end, face, cut=(2 * face.h, source)), frame)
        assert math.isclose(beyond.volume, whole.volume, rel_tol=1e-12) and beyond.clip_area[source] == 0.0
