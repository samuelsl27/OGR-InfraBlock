# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006: the ground and truncation surfaces as values of the model and their check
(``core.section.boundaries``), without Qt.

T1: RF-4, RF-5, RF-31 (and what RF-1 and RF-9 accept) — every reason a surface is refused, with the points to
mark, and the note it is accepted with. T2: RF-8, RF-9, RF-14, RF-17, RF-27 — the part «boundaries» of the
model.
"""

from __future__ import annotations

import math

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.section.boundaries import GROUND, TRUNCATION, Surface, check_surface

#: a box 10 m wide and 8 m high with its floor at y = 0
BOX = ((0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0))


def test_an_open_ground_surface_above_the_section_is_accepted_as_it_is():
    checked = check_surface(GROUND, [(-5, 12), (5, 14), (15, 12)], section=BOX)
    assert checked.said is None and checked.notes == () and checked.crossings == ()
    assert checked.surface == Surface(((-5.0, 12.0), (5.0, 14.0), (15.0, 12.0)), closed=False)
    assert checked.surface.count == 3


def test_a_surface_needs_two_vertices_open_and_three_closed():
    assert check_surface(GROUND, [(0, 12)], section=BOX).said.english == \
        "The surface needs at least 2 vertices: it has 1"
    assert check_surface(TRUNCATION, [(-1, -1), (11, -1)], closed=True, section=BOX).said.english == \
        "The surface needs at least 3 vertices: it has 2"
    # RF-1, RF-9: the minimum of each, accepted
    assert check_surface(GROUND, [(-1, 9), (11, 9)], section=BOX).surface is not None
    assert check_surface(TRUNCATION, [(-10, -1), (20, -1), (5, 30)], closed=True, section=BOX).surface is not None


def test_a_ground_surface_is_always_open():
    checked = check_surface(GROUND, [(-1, 9), (11, 9), (5, 20)], closed=True, section=BOX)
    assert checked.surface is None and checked.said.code == "surface.ground_closed"


def test_repeated_consecutive_vertices_are_removed_and_said():
    checked = check_surface(GROUND, [(-1, 9), (-1, 9), (5, 10), (11, 9)], section=BOX)
    assert checked.surface.count == 3
    assert [n.english for n in checked.notes] == ["1 repeated vertices of the surface were removed"]
    # a closed one drawn back to its first vertex
    closed = check_surface(TRUNCATION, [(-1, -1), (11, -1), (11, 9), (-1, 9), (-1, -1)], closed=True, section=BOX)
    assert closed.surface.count == 4 and [n.code for n in closed.notes] == ["surface.repeated"]


def test_a_surface_that_crosses_itself_names_its_segments_and_gives_the_point():
    checked = check_surface(GROUND, [(0, 10), (4, 14), (4, 10), (0, 14)], section=BOX)
    assert checked.surface is None
    assert checked.said.english == "The surface crosses itself: segments 1 and 3 meet"
    assert checked.crossings == ((2.0, 12.0),)
    # a closed one, through its closing segment
    loop = check_surface(TRUNCATION, [(-2, -2), (12, 12), (12, -2), (-2, 12)], closed=True, section=BOX)
    assert loop.said.code == "surface.crosses_itself"


def test_rf4_rf31_a_surface_that_cuts_the_section_is_refused_with_the_points_where_it_does():
    for kind in (GROUND, TRUNCATION):
        checked = check_surface(kind, [(-2, 6), (12, 6)], section=BOX)
        assert checked.surface is None and checked.said.code == "surface.crosses_section", kind
        assert set(checked.crossings) == {(0.0, 6.0), (10.0, 6.0)}
    # wholly inside the section: it cuts it too, and the mark is its first vertex
    inside = check_surface(TRUNCATION, [(2, 2), (8, 2)], section=BOX)
    assert inside.said.code == "surface.crosses_section" and inside.crossings == ((2.0, 2.0),)
    # in through a vertex of the section
    corner = check_surface(GROUND, [(-2, 10), (10, 8), (5, 4)], section=BOX)
    assert corner.said.code == "surface.crosses_section"


def test_touching_the_section_at_a_point_or_along_a_side_is_accepted():
    # the edge case of no cover: the ground touches the roof at one point
    assert check_surface(GROUND, [(-5, 12), (5, 8), (15, 12)], section=BOX).surface is not None
    # a truncation surface along the roof
    assert check_surface(TRUNCATION, [(-5, 8), (15, 8)], section=BOX).surface is not None


def test_rf4_a_ground_surface_below_some_part_of_the_section_is_refused():
    below = check_surface(GROUND, [(-5, -3), (15, -3)], section=BOX)
    assert below.surface is None and below.said.code == "surface.below_section"
    assert below.crossings  # the points of the surface under the section, to mark
    # above at one end and below the section at the other side of it
    side = check_surface(GROUND, [(-5, 12), (4, 12), (4, 9), (12, 9), (12, -3), (20, -3)], section=BOX)
    assert side.said is None  # beside the section, never under it
    hook = check_surface(GROUND, [(-5, 12), (12, 12), (12, -3), (5, -3)], section=BOX)
    assert hook.said.code == "surface.below_section"
    # a truncation surface may go under the floor (it bounds the floor wedge)
    assert check_surface(TRUNCATION, [(-5, -3), (15, -3)], section=BOX).surface is not None


def test_rf31_a_closed_truncation_surface_must_go_round_the_section():
    ring = check_surface(TRUNCATION, [(-3, -3), (13, -3), (13, 11), (-3, 11)], closed=True, section=BOX)
    assert ring.said is None
    aside = check_surface(TRUNCATION, [(20, 0), (30, 0), (30, 8)], closed=True, section=BOX)
    assert aside.surface is None and aside.said.code == "surface.not_around"
    # touching the section from outside at a corner still goes round it
    touching = check_surface(TRUNCATION, [(0, -3), (13, -3), (13, 11), (-3, 11), (-3, 0), (0, 0)], closed=True,
                             section=BOX)
    assert touching.said is None


def test_rf5_a_ground_surface_that_does_not_span_the_section_is_accepted_with_a_note():
    short = check_surface(GROUND, [(2, 12), (20, 12)], section=BOX)
    assert short.surface is not None
    assert [n.code for n in short.notes] == ["surface.short"]
    assert short.notes[0].english == ("The surface does not span the section from side to side: the wedges that "
                                     "go out past its ends are not truncated")
    # a truncation surface is not said so (it bounds what it crosses, on any side)
    assert check_surface(TRUNCATION, [(2, 12), (20, 12)], section=BOX).notes == ()


def test_without_a_section_only_the_surface_itself_is_checked():
    assert check_surface(GROUND, [(-5, -3), (15, -3)]).surface is not None


def test_a_vertex_that_is_not_two_finite_numbers_is_named_by_its_path():
    for bad, path in (([(0, 0), (1, math.inf)], "vertices[1]"), ([(0, 0), (1,)], "vertices[1]")):
        try:
            check_surface(GROUND, bad)
        except FieldError as error:
            assert error.path == path
        else:
            raise AssertionError("accepted")


def test_more_than_2000_vertices_is_refused():
    many = [(float(i), 20.0 + (i % 2)) for i in range(2001)]
    assert check_surface(GROUND, many).said.english == "The surface has 2001 vertices: at most 2000 are allowed"


# ------------------------------------------------------------ T2: the part of the model (RF-8, RF-9, RF-14, RF-17, RF-27)


def _sample(name: str) -> bytes:
    from pathlib import Path

    return (Path(__file__).resolve().parent / "data" / name).read_bytes()


def test_the_part_follows_the_joints_and_a_new_project_has_none():
    from ogr_infrablock.core.project import fileformat
    from ogr_infrablock.core.project.model import default_project
    from ogr_infrablock.core.project.sections import SECTIONS
    from ogr_infrablock.core.section.boundaries import BOUNDARIES, Boundaries, EndPlane

    assert list(SECTIONS)[:6] == ["settings", "section", "analysis", "excavation", "joints", "boundaries"]
    assert SECTIONS["boundaries"].since == 6 and fileformat.CURRENT_VERSION >= 6
    value = default_project("metric_kpa").section("boundaries")
    assert value == Boundaries() == BOUNDARIES.default()
    assert value.ground is None and value.truncation is None
    # the default distance of a plane is 1 m, as the reference program's
    assert value.near_end == value.far_end == value.ground_plane == EndPlane(False, 1.0)


def test_rf27_the_sample_of_version_6_opens_and_version_5_opens_with_none():
    from _fakes import UNIT_KEYS

    from ogr_infrablock.core.project import fileformat
    from ogr_infrablock.core.section.boundaries import Boundaries

    # spec 007 raised the format to version 7 and spec 008 to 8: the sample of version 6 opens converted, with its boundaries, and is
    # saved as the current one
    loaded = fileformat.from_bytes(_sample("format_v6.ogrib"), UNIT_KEYS)
    assert loaded.converted_from == 6 and loaded.project.section("boundaries") == Boundaries()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == _sample("format_v15.ogrib")
    old = fileformat.from_bytes(_sample("format_v5.ogrib"), UNIT_KEYS)
    assert old.converted_from == 5 and old.project.section("boundaries") == Boundaries()


def _written() -> dict:
    from ogr_infrablock.core.section.boundaries import BOUNDARIES, Boundaries, EndPlane

    return BOUNDARIES.write(Boundaries(Surface(((-5.0, 12.0), (15.0, 12.0))),
                                       Surface(((-3.0, -3.0), (13.0, -3.0), (13.0, 11.0)), closed=True),
                                       EndPlane(True, 0.5), EndPlane(False, 2.0), EndPlane(True, 3.0)))


def test_a_project_with_surfaces_and_planes_goes_and_comes_back():
    from ogr_infrablock.core.section.boundaries import BOUNDARIES

    written = _written()
    assert written["ground_surface"] == {"vertices": [[-5.0, 12.0], [15.0, 12.0]]}
    assert written["truncation_surface"]["closed"] is True
    value = BOUNDARIES.read(written, "model.boundaries")
    assert BOUNDARIES.write(value) == written
    assert value.surface(GROUND).count == 2 and value.surface(TRUNCATION).closed
    assert value.near_end.on and value.near_end.distance == 0.5 and value.ground_plane.distance == 3.0


def test_a_bad_field_is_refused_by_its_path():
    from ogr_infrablock.core.section.boundaries import BOUNDARIES

    for change, path in ((lambda w: w["near_end_plane"].update(distance=-1.0), "model.boundaries.near_end_plane.distance"),
                         (lambda w: w["far_end_plane"].update(on="yes"), "model.boundaries.far_end_plane.on"),
                         (lambda w: w["ground_surface"].update(vertices=[[0, 0]]),
                          "model.boundaries.ground_surface.vertices"),
                         (lambda w: w["ground_surface"].update(closed=True), "model.boundaries.ground_surface.closed"),
                         (lambda w: w["truncation_surface"].pop("closed"), "model.boundaries.truncation_surface.closed"),
                         (lambda w: w.update(other=1), "model.boundaries.other")):
        written = _written()
        change(written)
        try:
            BOUNDARIES.read(written, "model.boundaries")
        except FieldError as error:
            assert error.path == path, (error.path, path)
        else:
            raise AssertionError(f"accepted: {path}")


def test_the_fingerprint_leaves_out_the_distance_of_a_plane_that_is_off():
    from dataclasses import replace

    from ogr_infrablock.core.section.boundaries import BOUNDARIES

    value = BOUNDARIES.read(_written(), "model.boundaries")
    moved_off = replace(value, far_end=replace(value.far_end, distance=7.0))
    assert BOUNDARIES.fingerprint_data(moved_off) == BOUNDARIES.fingerprint_data(value)
    moved_on = replace(value, near_end=replace(value.near_end, distance=7.0))
    assert BOUNDARIES.fingerprint_data(moved_on) != BOUNDARIES.fingerprint_data(value)
