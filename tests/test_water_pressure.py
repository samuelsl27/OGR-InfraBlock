# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007: the water pressure of each joint property at the points of a joint (``core.water.pressure``) and
the force on the joints of a wedge (``core.wedges.water``), without Qt.

T3: RF-2 to RF-5, RF-7, RF-8, RF-14, RF-16, RF-17 — the pressure of each type at points, and what is said when a
type cannot be applied. T4: RF-6 — the force, against closed solutions (rule 1)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _wedge_projects import joint_property, project_with, with_boundaries

from ogr_infrablock.core.section.boundaries import EndPlane, Surface
from ogr_infrablock.core.water.model import PressureGrid, Water, WaterPressure
from ogr_infrablock.core.water.pressure import PressureField, piezometric_line, water_context, water_notes

GW = 9.81
#: a box 10 m wide and 8 m high, floor at y = 0
BOX = ((0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0))
JOINTS = [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")]


def _project(water: WaterPressure, **settings):
    """The box with three joints of one property with ``water``; ``settings``: plunge, mode, …"""

    plunge = settings.pop("plunge", 0.0)
    prop = replace(joint_property("p1", 0.0, 35.0), water=water)
    return project_with(BOX, JOINTS, properties=(prop,), plunge=plunge, **settings)


def _field(project):
    return water_context(project).field(project.section("joints").properties[0])


def _with_length(project, length):
    excavation = replace(project.section("excavation"), length_on=True, length=length)
    return project.with_section("excavation", excavation)


#: points in the local axes (x, y, z): the third coordinate is along the axis
POINTS = np.array([[2.0, 3.0, 0.0], [5.0, 9.0, 4.0], [7.0, 12.0, -6.0]])


def test_rf2_a_constant_pressure_is_the_same_everywhere_and_takes_no_unit_weight():
    field = _field(_project(WaterPressure("constant", pressure=45.0)))
    assert isinstance(field, PressureField) and field.linear and not field.zero
    assert list(field.pressure(POINTS)) == [45.0, 45.0, 45.0]
    # «no water» has no field at all
    assert _field(_project(WaterPressure("none"))) is None


def test_rf3_rf16_by_elevation_the_pressure_is_the_unit_weight_by_the_depth_below_the_water_table():
    field = _field(_project(WaterPressure("elevation", elevation=10.0)))
    assert field.linear
    assert np.allclose(field.pressure(POINTS), GW * (10.0 - POINTS[:, 1]), rtol=0, atol=1e-12)
    # above the water table the nominal pressure is negative (OGR-CoreBlock cuts it at zero)
    assert field.pressure(POINTS)[2] < 0.0
    # RF-16: the unit weight of water of spec 003
    project = _project(WaterPressure("elevation", elevation=10.0))
    project = project.with_section("excavation", replace(project.section("excavation"), water_unit_weight=10.0))
    assert np.allclose(_field(project).pressure(POINTS), 10.0 * (10.0 - POINTS[:, 1]))
    # RF-5: with zero pressure on the boundary the pressure is no longer linear in the face
    zero = _field(_project(WaterPressure("elevation", elevation=10.0, zero_on_boundary=True)))
    assert zero.zero and not zero.linear


def test_rf4_the_piezometric_line_is_the_top_of_the_surface_and_horizontal_beyond_its_ends():
    line = ((-10.0, 12.0), (0.0, 14.0), (10.0, 12.0), (20.0, 13.0))
    got = piezometric_line(line, [-30.0, -5.0, 5.0, 15.0, 25.0])
    assert np.allclose(got, [12.0, 13.0, 13.0, 12.5, 13.0])
    # an overhang: two heights at the same X, the higher one counts
    overhang = ((-5.0, 10.0), (5.0, 10.0), (0.0, 20.0), (8.0, 20.0))
    assert np.allclose(piezometric_line(overhang, [2.0]), [20.0])
    # a closed truncation surface counts by its top
    ring = ((-5.0, -5.0), (15.0, -5.0), (15.0, 15.0), (-5.0, 15.0), (-5.0, -5.0))
    assert np.allclose(piezometric_line(ring, [5.0]), [15.0])


def test_rf4_the_ground_surface_and_without_it_the_truncation_surface_is_the_piezometric_line():
    project = with_boundaries(_project(WaterPressure("surface")),
                              ground=Surface(((-10.0, 12.0), (0.0, 14.0), (10.0, 12.0), (20.0, 13.0))))
    field = _field(project)
    assert not field.linear
    assert np.allclose(field.pressure(POINTS), GW * (piezometric_line(field.surface, POINTS[:, 0]) - POINTS[:, 1]))
    assert np.isclose(field.pressure(POINTS)[0], GW * (13.6 - 3.0))
    ring = Surface(((-5.0, -5.0), (15.0, -5.0), (15.0, 15.0), (-5.0, 15.0)), closed=True)
    only_truncation = with_boundaries(_project(WaterPressure("surface")), truncation=ring)
    assert np.isclose(_field(only_truncation).pressure(POINTS)[0], GW * (15.0 - 3.0))


def test_rf17_a_surface_type_without_a_surface_or_with_one_that_does_not_fit_has_no_water():
    said = _field(_project(WaterPressure("surface")))
    assert said.english == "The joint property «p1» takes the ground or the truncation surface as its " \
                           "piezometric line, and there is none: its joints have no water"
    # a ground surface the section moved into (spec 006, RF-26)
    cutting = with_boundaries(_project(WaterPressure("surface")), ground=Surface(((-5.0, 6.0), (15.0, 6.0))))
    assert _field(cutting).code == "water.surface_ignored"
    assert "ground surface" in _field(cutting).english


def test_rf14_the_grid_gives_pore_pressures_or_heads_converted_with_the_y_of_the_point():
    points = ((0.0, 0.0, 0.0), (20.0, 0.0, 0.0), (0.0, 20.0, 0.0), (20.0, 20.0, 0.0))

    def grid(kind, values):
        project = _project(WaterPressure("grid"))
        rows = tuple((x, y, v) for (x, y, _), v in zip(points, values))
        return _field(project.with_section("water", Water(PressureGrid(kind, "delaunay", rows))))

    # a linear field of each kind: v = 30 + 2x − y
    values = [30.0 + 2.0 * x - y for x, y, _ in points]
    xy = POINTS[:2]
    linear = 30.0 + 2.0 * xy[:, 0] - xy[:, 1]
    assert np.allclose(grid("pore_pressure", values).pressure(xy), linear)
    assert np.allclose(grid("total_head", values).pressure(xy), GW * (linear - xy[:, 1]))
    assert np.allclose(grid("pressure_head", values).pressure(xy), GW * linear)
    # RF-13: it counts the points evaluated and those that needed the secondary methods
    field = grid("pore_pressure", values)
    field.pressure(np.array([[5.0, 5.0, 0.0], [50.0, 5.0, 0.0], [np.nan, np.nan, np.nan]]))
    assert (field.evaluated, field.secondary) == (2, 1)
    # a grid without points: no water, said
    empty = _field(_project(WaterPressure("grid")))
    assert empty.code == "water.empty_grid"


def test_rf8_in_a_shaft_the_depth_is_measured_from_the_roof_end():
    project = _with_length(_project(WaterPressure("distance", distance=10.0), mode="shaft", end_wedges=True), 40.0)
    context = water_context(project)
    field = context.field(project.section("joints").properties[0])
    assert field.linear
    # decision 8: a perimeter wedge at half the length, the roof wedge [9] at the roof end, the floor one [10] at
    # the length; the local Z of a shaft is up
    assert context.depth_of_section("perimeter", None) == 20.0
    assert context.depth_of_section("end", "near") == 0.0 and context.depth_of_section("end", "far") == 40.0
    assert np.allclose(field.pressure(POINTS, 20.0), GW * (10.0 + 20.0 - POINTS[:, 2]))
    # without a length there is no roof end
    no_length = _project(WaterPressure("distance", distance=10.0), mode="shaft")
    assert _field(no_length).code == "water.no_length"


def test_rf8_by_plane_the_ground_plane_or_else_the_near_end_plane_is_the_phreatic_surface():
    base = _with_length(_project(WaterPressure("plane"), mode="shaft"), 20.0)
    assert _field(base).code == "water.no_plane"
    by_end = with_boundaries(base, near_end=EndPlane(True, 2.0))
    assert np.allclose(_field(by_end).pressure(POINTS, 10.0), GW * (2.0 + 10.0 - POINTS[:, 2]))
    both = with_boundaries(by_end, ground_plane=EndPlane(True, 5.0))
    assert np.allclose(_field(both).pressure(POINTS, 10.0), GW * (5.0 + 10.0 - POINTS[:, 2]))


def test_rf1_rf17_a_type_of_the_other_mode_gives_no_water_and_says_why():
    said = _field(_project(WaterPressure("elevation", elevation=3.0), mode="shaft"))
    assert said.code == "water.mode" and said.english == \
        "The water pressure «Elevation» of the joint property «p1» is for a tunnel: its joints have no water"
    said = _field(_project(WaterPressure("distance")))
    assert said.english == "The water pressure «Distance Above Roof End» of the joint property «p1» is for a " \
                           "vertical shaft: its joints have no water"
    # the constant one is for both
    assert isinstance(_field(_project(WaterPressure("constant", 5.0), mode="shaft")), PressureField)


def test_rf7_a_plunging_tunnel_says_the_water_is_taken_as_in_a_horizontal_one():
    def notes(water, **settings):
        project = _project(water, **settings)
        return [n.english for n in water_notes(project, water_context(project), project.section("joints").properties)]

    assert notes(WaterPressure("elevation", elevation=10.0), plunge=12.0) == [
        "The axis plunges 12°: the water pressure is taken in the section as in a horizontal tunnel, with the Y of "
        "the section as the elevation"]
    assert notes(WaterPressure("elevation", elevation=10.0), plunge=5.0) == []  # decision 7: above 5°
    assert notes(WaterPressure("constant", 10.0), plunge=12.0) == []  # it does not depend on the elevation
    assert notes(WaterPressure("none"), plunge=12.0) == []
    # RF-7: the plunge changes nothing in the pressure (the Y of the section is the elevation)
    flat = _field(_project(WaterPressure("elevation", elevation=10.0)))
    steep = _field(_project(WaterPressure("elevation", elevation=10.0), plunge=30.0))
    assert np.allclose(flat.pressure(POINTS), steep.pressure(POINTS))
    assert math.isfinite(steep.pressure(POINTS)[0])


# ------------------------------------------------------------ T4: the force on the joints (RF-5, RF-6)

from ogr_coreblock.orientation import plane_normal  # noqa: E402

from ogr_infrablock.core.excavation.frame import axes  # noqa: E402
from ogr_infrablock.core.wedges.perimeter import plane_cone, pyramid, region  # noqa: E402
from ogr_infrablock.core.wedges.solid import measures, perimeter_solid  # noqa: E402
from ogr_infrablock.core.wedges.water import distance_to_outline, wedge_water  # noqa: E402

#: a triangle of 12 m² in the plane of the section of a horizontal tunnel of trend 0 (local x, y = global x, z):
#: vertices (0, 0), (4, 0), (0, 6) in the section, its centroid at y = 2
TRIANGLE = np.array([[[0.0, 0.0, 0.0], [4.0, 0.0, 0.0], [0.0, 0.0, 6.0]]])


def _force(water, polygons=TRIANGLE, depth=0.0, **settings):
    project = _project(water, **settings)
    field = _field(project)
    frame = axes(0.0, 90.0 if settings.get("mode") == "shaft" else 0.0)
    return wedge_water(polygons, np.zeros(len(polygons), dtype=int), (field, None, None), frame, depth)


def test_rf6_the_force_of_a_linear_pressure_on_a_face_is_exact():
    # wholly below the water table: γw·(zw − y_c)·A
    whole = _force(WaterPressure("elevation", elevation=10.0))
    assert math.isclose(whole.per_joint[0], GW * (10.0 - 2.0) * 12.0, rel_tol=1e-12)
    assert whole.per_joint[1:] == (0.0, 0.0)
    # its direction is the normal of the face (the plane y = 0 of the global axes), its size the magnitude
    assert math.isclose(abs(whole.total[1]), whole.per_joint[0], rel_tol=1e-12)
    assert abs(whole.total[0]) < 1e-9 and abs(whole.total[2]) < 1e-9
    # cut by the water table at y = 3: only the part below carries, γw·4·∫₀³ (3 − y)(1 − y/6) dy = 15 γw
    cut = _force(WaterPressure("elevation", elevation=3.0))
    assert math.isclose(cut.per_joint[0], 15.0 * GW, rel_tol=1e-12)
    # wholly above: nothing
    assert _force(WaterPressure("elevation", elevation=-1.0)).per_joint[0] == 0.0
    # constant: u·A
    assert math.isclose(_force(WaterPressure("constant", 45.0)).per_joint[0], 45.0 * 12.0, rel_tol=1e-12)


def test_rf8_the_force_in_a_shaft_is_that_of_the_depth_of_the_centroid_below_the_roof_end():
    # in a shaft of trend 0 the local axes are the global ones: Z up; the triangle with its centroid at Z = −2
    shaft = np.array([[[0.0, 0.0, 0.0], [4.0, 0.0, 0.0], [0.0, 0.0, -6.0]]])
    project = _with_length(_project(WaterPressure("distance", distance=3.0), mode="shaft"), 10.0)
    field = _field(project)
    got = wedge_water(shaft, np.zeros(1, dtype=int), (field, None, None), axes(0.0, 90.0), 5.0)
    assert math.isclose(got.per_joint[0], GW * (3.0 + 5.0 + 2.0) * 12.0, rel_tol=1e-12)


def test_the_distance_to_the_section_is_that_to_its_nearest_side():
    square = ((0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0))
    got = distance_to_outline(np.array([[1.0, 5.0], [6.0, 7.0], [1.5, 1.0]]), square)
    assert np.allclose(got, [2.0, 5.0, 1.0])


def _plain_distance(points, outline):
    """The distance to every segment of the outline and the least of them, with none left out."""

    a = np.asarray(outline, dtype=float)
    step = np.roll(a, -1, axis=0) - a
    out = []
    for p in points:
        t = np.clip(((p - a) * step).sum(axis=1) / (step ** 2).sum(axis=1), 0.0, 1.0)
        out.append(np.sqrt(((p - (a + t[:, None] * step)) ** 2).sum(axis=1)).min())
    return np.array(out)


def test_decision32_leaving_out_the_far_segments_does_not_change_the_distance_in_the_last_bit():
    """Exactly equal, not nearly: points in order along lines (as the subdivision gives them) and scattered, on the
    outline, at its vertices, equidistant from two sides and far away; a circle, a concave section and one far from
    the origin."""

    turn = np.linspace(0.0, 2.0 * np.pi, 73)[:-1]
    circle = np.stack([5.0 * np.cos(turn), 5.0 * np.sin(turn)], axis=1)
    concave = np.array([(0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (7.0, 8.0), (7.0, 3.0), (3.0, 3.0), (3.0, 8.0), (0.0, 8.0)])
    rng = np.random.default_rng(7)
    for outline in (circle, concave, concave + (4.2e5, 4.1e6)):
        centre, size = outline.mean(axis=0), np.ptp(outline, axis=0).max()
        line = np.linspace(-1.5, 1.5, 1500)
        points = np.concatenate([centre + size * np.stack([line, 0.3 * line + 0.4], axis=1),
                                 centre + size * rng.uniform(-2.0, 2.0, (1500, 2)), outline,
                                 0.5 * (outline + np.roll(outline, -1, axis=0)),
                                 centre + size * np.stack([0.0 * line, line], axis=1),
                                 centre + 1e3 * size * rng.uniform(-1.0, 1.0, (200, 2))])
        assert np.array_equal(distance_to_outline(points, outline), _plain_distance(points, outline))
    assert distance_to_outline(np.empty((0, 2)), circle).shape == (0,)


#: the example of the theory manual of the reference program (§7): a square tunnel of 3 × 3 m, axis to the north
#: and horizontal, joints 45/000, 45/060 and 45/300; its roof wedge (code 011) is a tetrahedron on the flat roof
SQUARE_3 = ((-1.5, 0.0), (1.5, 0.0), (1.5, 3.0), (-1.5, 3.0))
MANUAL_JOINTS = plane_normal([45.0, 45.0, 45.0], [0.0, 60.0, 300.0]).vector


def _roof_wedge():
    frame = axes(0.0, 0.0)
    roof = pyramid(MANUAL_JOINTS, 3)
    where = region(SQUARE_3, plane_cone(roof, frame))
    return measures(perimeter_solid(where, roof, frame), frame), where.apex[1] - 3.0, frame


def test_rf5_zero_pressure_on_the_boundary_on_a_roof_wedge_is_the_closed_integral():
    size, h, frame = _roof_wedge()
    assert math.isclose(size.volume, 3.375, rel_tol=1e-12)
    # the polygons of each joint make up its face
    for j in range(3):
        area = sum(_polygon_area(p) for p in size.joint_polygons[size.polygon_joint == j])
        assert math.isclose(area, size.joint_area[j], rel_tol=1e-12)
    zw = 3.0 + h + 5.0  # the water table 5 m above the apex: every point below it
    a = zw - 3.0
    hydrostatic = _field(_project(WaterPressure("elevation", elevation=zw)))
    full = wedge_water(size.joint_polygons, size.polygon_joint, (hydrostatic,) * 3, frame, 0.0, section=SQUARE_3)
    # each face is a triangle with its base on the roof and its apex at h: its centroid at h/3 above the roof
    for j in range(3):
        assert math.isclose(full.per_joint[j], GW * (a - h / 3.0) * size.joint_area[j], rel_tol=1e-12)
    # zero on the boundary: u = γw (a − s)·s/h with s the height above the roof (d = s on this face, D = h), whose
    # integral over the triangle is A ∫₀¹ γw (a − hλ) λ · 2(1 − λ) dλ = γw A (a/3 − h/6)
    zero = _field(_project(WaterPressure("elevation", elevation=zw, zero_on_boundary=True)))
    drained = wedge_water(size.joint_polygons, size.polygon_joint, (zero,) * 3, frame, 0.0, section=SQUARE_3)
    for j in range(3):
        expected = GW * (a / 3.0 - h / 6.0) * size.joint_area[j]
        assert math.isclose(drained.per_joint[j], expected, rel_tol=2e-4), (j, drained.per_joint[j], expected)
    assert all(d < f for d, f in zip(drained.per_joint, full.per_joint))


def _polygon_area(polygon) -> float:
    points = polygon[~np.isnan(polygon).any(axis=1)]
    return 0.5 * float(np.linalg.norm(np.cross(points[1:-1] - points[0], points[2:] - points[0]).sum(axis=0)))
