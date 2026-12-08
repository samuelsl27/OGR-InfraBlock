# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006, RF-3, RF-10, RF-12, RF-15, RF-18, RF-20, RF-21, RF-22, RF-23, RF-26, RF-29: the wedges cut by the
surfaces and planes, against the tutorials of the ground surface and of truncation of the reference program
(the weights its captures give, three decimals in MN) and the closed solutions of ``test_truncation.py``."""

from __future__ import annotations

import math
from dataclasses import replace

from _reference import (
    GROUND_TUTORIAL_DXF,
    GROUND_TUTORIAL_LINE,
    GROUND_TUTORIAL_WEIGHTS,
    TRUNCATION_TUTORIAL_LINE,
    TRUNCATION_TUTORIAL_PLANES,
    TRUNCATION_TUTORIAL_WEIGHTS,
)
from _wedge_projects import MEGA, ground_tutorial, quick_start, with_boundaries

from ogr_infrablock.core.section.boundaries import EndPlane, Surface
from ogr_infrablock.core.wedges.compute import compute_wedges

#: half a unit of the last figure the reference gives (MN)
HALF = 0.0005


def _weights(wedges) -> dict[int, float]:
    return {w.number: w.weight / MEGA for w in wedges.wedges}


def test_the_ground_surface_of_the_tutorial_cuts_only_the_roof_wedge():
    for case, surface in (("none", None), ("line", GROUND_TUTORIAL_LINE), ("dxf", GROUND_TUTORIAL_DXF)):
        wedges = compute_wedges(ground_tutorial(surface))
        weights = _weights(wedges)
        for number, expected in GROUND_TUTORIAL_WEIGHTS[case].items():
            assert abs(weights[number] - expected) <= HALF, (case, number, weights[number])
        cut = {w.number: w.truncated_by for w in wedges.wedges}
        assert cut == {n: (("ground_surface",) if n == 8 and surface is not None else ()) for n in cut}, case


def test_rf20_a_cut_wedge_keeps_its_number_name_and_apex_angle_and_its_height_falls():
    whole = compute_wedges(ground_tutorial()).wedge(8)
    cut = compute_wedges(ground_tutorial(GROUND_TUTORIAL_LINE)).wedge(8)
    assert (cut.number, cut.name, cut.code) == (whole.number, whole.name, whole.code) == (8, "Roof", 7)
    assert cut.apex_angle == whole.apex_angle
    assert cut.apex == whole.apex and cut.outline == whole.outline  # the wedge before the cut (plan)
    # decision 6: the apex height is the largest distance from a point of the cut region to the contour; the
    # line is at y = 65, the top of the arch at y = 57.659 and the springing of the arch at y = 56
    assert cut.apex_height < whole.apex_height
    assert 65.0 - 57.659 < cut.apex_height < 65.0 - 56.0
    assert cut.volume < whole.volume and cut.weight < whole.weight
    assert all(c.area <= w.area for c, w in zip(cut.joints, whole.joints))
    # the exposed face on the excavation does not change: the cut is far from it
    assert math.isclose(cut.exposed_area, whole.exposed_area, rel_tol=1e-9)
    assert cut.segments == whole.segments


def test_rf21_rf22_the_data_of_a_cut_wedge_say_what_cuts_it_and_its_pieces():
    data = compute_wedges(ground_tutorial(GROUND_TUTORIAL_LINE)).data()
    roof = next(w for w in data["wedges"] if w["number"] == 8)
    assert roof["truncated_by"] == ["ground_surface"] and roof["cut_distance"] is None
    assert len(roof["pieces"]) == 1
    kinds = {edge["kind"] for edge in roof["pieces"][0]["edges"]}
    assert kinds == {"joint", "excavation", "clip"}
    assert {edge.get("source") for edge in roof["pieces"][0]["edges"] if edge["kind"] == "clip"} == {"ground_surface"}
    floor = next(w for w in data["wedges"] if w["number"] == 1)
    assert floor["truncated_by"] == [] and floor["pieces"] == [] and floor["cut_distance"] is None


def test_rf12_the_face_of_a_cut_gives_no_strength():
    # the roof wedge of the tutorial falls: no joint holds it, and the cut face does not either
    cut = compute_wedges(ground_tutorial(GROUND_TUTORIAL_LINE)).wedge(8)
    assert cut.fs == 0.0 and cut.resisting_force == 0.0 and len(cut.joints) == 3
    assert math.isclose(cut.driving_force, cut.weight, rel_tol=1e-12)


def test_the_truncation_tutorial_surface_and_end_planes():
    whole = compute_wedges(quick_start())
    before = _weights(whole)
    # the end wedges of this program are the exact largest, up to 1e-4 larger than the reference's (decision 6
    # of spec 005): 1.18755 MN against its 1.187
    for number, expected in TRUNCATION_TUTORIAL_WEIGHTS["before"].items():
        assert abs(before[number] - expected) <= (HALF if number == 8 else 1e-3), number
    planes = EndPlane(True, TRUNCATION_TUTORIAL_PLANES)
    project = with_boundaries(quick_start(), truncation=Surface(TRUNCATION_TUTORIAL_LINE), near_end=planes,
                              far_end=planes)
    wedges = compute_wedges(project)
    after = _weights(wedges)
    for number, expected in TRUNCATION_TUTORIAL_WEIGHTS["after"].items():
        assert abs(after[number] - expected) <= HALF, (number, after[number])
    # decision 9: the two end wedges are the same before the cut; cut at the same distance, they are the same
    assert math.isclose(after[9], after[10], rel_tol=1e-9)
    assert wedges.wedge(8).truncated_by == ("truncation_surface",)
    assert wedges.wedge(9).truncated_by == ("near_end_plane",) and wedges.wedge(10).truncated_by == ("far_end_plane",)
    assert wedges.wedge(9).cut_distance == TRUNCATION_TUTORIAL_PLANES
    assert wedges.wedge(9).apex_height == TRUNCATION_TUTORIAL_PLANES
    # the other perimeter wedges are not cut
    assert all(w.truncated_by == () for w in wedges.wedges if w.number in (1, 3, 6))


def test_rf15_a_plane_beyond_the_apex_cuts_nothing_and_one_at_the_face_removes_the_wedge():
    beyond = with_boundaries(quick_start(), near_end=EndPlane(True, 10.0))
    wedge = compute_wedges(beyond).wedge(9)
    assert wedge.truncated_by == () and wedge.cut_distance is None and wedge.valid
    at_face = compute_wedges(with_boundaries(quick_start(), near_end=EndPlane(True, 0.0))).wedge(9)
    assert not at_face.valid and at_face.truncated_by == ("near_end_plane",)
    assert at_face.reason.english == "A truncation plane at the face removes it entirely"
    # a plane that is off does nothing
    off = compute_wedges(with_boundaries(quick_start(), near_end=EndPlane(False, 0.5))).wedge(9)
    assert off.truncated_by == () and off.weight == compute_wedges(quick_start()).wedge(9).weight


def test_rf17_rf18_the_ground_plane_cuts_the_roof_wedge_of_a_shaft_only():
    plane = EndPlane(True, TRUNCATION_TUTORIAL_PLANES)
    tunnel = compute_wedges(with_boundaries(quick_start(), ground_plane=plane)).wedge(9)
    assert tunnel.truncated_by == ()  # in a tunnel it is kept, and does nothing
    shaft_project = with_boundaries(quick_start(mode="shaft"), ground_plane=plane)
    shaft = compute_wedges(shaft_project).wedge(9)
    assert shaft.truncated_by == ("ground_plane",) and shaft.apex_height == TRUNCATION_TUTORIAL_PLANES
    # with the truncation plane of the near end too, the nearer the face cuts
    both = compute_wedges(with_boundaries(shaft_project, near_end=EndPlane(True, 0.2))).wedge(9)
    assert both.truncated_by == ("near_end_plane",) and both.cut_distance == 0.2


def test_rf26_a_surface_that_no_longer_fits_the_section_does_not_cut_and_is_said():
    project = ground_tutorial(GROUND_TUTORIAL_LINE)
    # the section is moved up 10 m: the line now cuts it
    section = project.section("section")
    from ogr_infrablock.core.section.model import section_of

    moved = project.with_section("section", section_of([(x, y + 10.0) for x, y in section.vertices]))
    wedges = compute_wedges(moved)
    assert all(w.truncated_by == () for w in wedges.wedges)
    assert [n.code for n in wedges.notes] == ["boundaries.ground_ignored"]
    assert wedges.notes[0].english.startswith("The ground surface does not truncate the wedges: The surface goes "
                                              "into the section")


def test_rf29_in_a_shaft_the_ground_surface_does_not_cut_and_is_said():
    project = replace_mode(ground_tutorial(GROUND_TUTORIAL_LINE), "shaft")
    wedges = compute_wedges(project)
    assert all(w.truncated_by == () for w in wedges.wedges)
    assert "boundaries.ground_in_shaft" in [n.code for n in wedges.notes]


def replace_mode(project, mode: str):
    return project.with_section("analysis", replace(project.section("analysis"), mode=mode))


def test_rf10_both_surfaces_the_wedge_is_inside_both():
    lower = Surface(((25.0, 62.0), (70.0, 62.0)))
    project = with_boundaries(ground_tutorial(GROUND_TUTORIAL_LINE), truncation=lower)
    roof = compute_wedges(project).wedge(8)
    assert roof.truncated_by == ("truncation_surface",)  # the ground surface, above, cuts nothing left
    only_lower = compute_wedges(with_boundaries(ground_tutorial(), truncation=lower)).wedge(8)
    assert math.isclose(roof.volume, only_lower.volume, rel_tol=1e-12)
