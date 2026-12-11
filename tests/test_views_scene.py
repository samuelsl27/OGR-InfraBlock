# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, RF-6, RF-10 to RF-14, RF-16, RF-24: the geometry the views draw, against the quick-start tutorial of
the reference program (the volume, the exposed area and the joint areas of each wedge come out of the polygons the
3D view draws) and closed solutions (placement, directions, measure, cursor coordinates)."""

from __future__ import annotations

import math

import numpy as np
from _reference import QUICK_START_SECTION, QUICK_START_WEDGES
from _wedge_projects import quick_start

from ogr_infrablock.core.wedges.compute import compute_wedges


def polygon_area_vector(points) -> np.ndarray:
    """½ Σ pᵢ × pᵢ₊₁: its length is the area, its direction the right-hand normal."""

    p = np.asarray(points, dtype=float)
    return 0.5 * np.cross(p, np.roll(p, -1, axis=0)).sum(axis=0)


def volume_of(faces) -> float:
    """The divergence theorem: V = ⅓ Σ (p₀ · A⃗) over the faces, their vertices anticlockwise seen from outside."""

    return sum(float(np.dot(np.asarray(f["points"][0]), polygon_area_vector(f["points"]))) for f in faces) / 3.0


def test_each_wedge_gives_its_faces_with_their_kind_and_the_quick_start_tutorial_comes_out_of_them():
    data = compute_wedges(quick_start()).data()
    for wedge in data["wedges"]:
        ref = QUICK_START_WEDGES[wedge["number"]]
        rel = 1e-9 if wedge["kind"] == "perimeter" else 1e-4  # the reference's end wedges: decision 6 of spec 005
        faces = wedge["faces"]
        assert faces and {f["kind"] for f in faces} == {"joint", "free"}, wedge["number"]
        for face in faces:
            assert len(face["points"]) >= 3 and all(len(p) == 3 for p in face["points"])
            assert (face["joint"] is not None) == (face["kind"] == "joint") and face["clip"] is None
        assert math.isclose(volume_of(faces), ref["volume"], rel_tol=rel), wedge["number"]
        free = sum(np.linalg.norm(polygon_area_vector(f["points"])) for f in faces if f["kind"] == "free")
        assert math.isclose(free, ref["exposed_area"], rel_tol=rel), wedge["number"]
        for k in range(3):
            area = sum(np.linalg.norm(polygon_area_vector(f["points"])) for f in faces if f["joint"] == k + 1)
            assert math.isclose(area, ref["area"][k], rel_tol=rel, abs_tol=1e-9), (wedge["number"], k)


def test_a_cut_wedge_gives_its_cut_faces_with_their_origin():
    from _wedge_projects import ground_tutorial
    from _reference import GROUND_TUTORIAL_LINE

    data = compute_wedges(ground_tutorial(GROUND_TUTORIAL_LINE)).data()
    cut = [w for w in data["wedges"] if w["truncated_by"]]
    assert cut
    for wedge in cut:
        clips = [f for f in wedge["faces"] if f["kind"] == "clip"]
        assert clips and {f["clip"] for f in clips} == set(wedge["truncated_by"])
        assert math.isclose(volume_of(wedge["faces"]), wedge["volume"], rel_tol=1e-9)


# ------------------------------------------------------------ the scene (T2)


def _scene(project):
    from ogr_infrablock.core.views.scene import build_scene

    return build_scene(project, compute_wedges(project).data())


def test_the_perimeter_wedges_have_their_apex_in_the_plane_of_the_section_and_the_ends_go_to_the_ends():
    scene = _scene(quick_start())
    frame = scene.frame
    z0, z1 = scene.z_range
    perimeter = [w for w in scene.wedges if w.kind == "perimeter"]
    zs = np.concatenate([w.vertices @ frame[2] for w in perimeter])
    size = float(np.linalg.norm(np.ptp(np.asarray(QUICK_START_SECTION), axis=0)))
    # decision 10: the tunnel drawn covers the perimeter wedges with a tenth of the size of the section each side
    assert math.isclose(z0, zs.min() - 0.1 * size, abs_tol=1e-9) and math.isclose(z1, zs.max() + 0.1 * size,
                                                                                    abs_tol=1e-9)
    for wedge in perimeter:
        apex = np.asarray(wedge.data["apex"][:2]) @ frame[:2]  # local x, y at z = 0 in the global axes
        assert np.linalg.norm(wedge.vertices - apex, axis=1).min() < 1e-9, wedge.number
    near, far = scene.wedge(9), scene.wedge(10)
    assert math.isclose((near.vertices @ frame[2]).min(), z1, abs_tol=1e-9)  # its face at the near end, rock beyond
    assert math.isclose((far.vertices @ frame[2]).max(), z0, abs_tol=1e-9)
    # the excavation is the tube of the section along the tunnel drawn, without ends (an opening)
    vertices, faces = scene.excavation
    assert len(faces) == len(QUICK_START_SECTION) and len(vertices) == 2 * len(QUICK_START_SECTION)
    assert np.allclose(sorted(set(np.round(vertices @ frame[2], 9))), [z0, z1])


def test_the_faces_of_a_half_space_are_joined_where_they_can_be_fanned_and_keep_the_volume():
    data = compute_wedges(quick_start()).data()
    scene = _scene(quick_start())
    for wedge in scene.wedges:
        faces = [{"points": wedge.vertices[list(face)].tolist()} for face in wedge.faces]
        before = len(data["wedges"][[w["number"] for w in data["wedges"]].index(wedge.number)]["faces"])
        assert len(faces) <= before
        assert math.isclose(volume_of(faces), wedge.data["volume"], rel_tol=1e-9), wedge.number
    # the roof wedge [8] lies on the arch: its joint faces were cut by the convex parts of its region; each joint is one
    # face again
    roof = scene.wedge(8)
    assert sorted(j for j, k in zip(roof.face_joints, roof.face_kinds) if k == "joint") == [1, 2, 3]


def test_each_wedge_separates_along_its_movement_or_from_its_face():
    scene = _scene(quick_start())
    # the roof wedge [8] falls: its direction is 0/90, straight down (the requirement of validation)
    assert np.allclose(scene.wedge(8).direction, [0.0, 0.0, -1.0], atol=1e-9)
    # the lower right [3] slides along the intersection 1-3: 330/41 (the result's direction)
    assert np.allclose(scene.wedge(3).direction, scene.wedge(3).data["direction"])
    # the floor [1] is stable without conditions: it leaves by the mean normal of its face, up into the opening
    floor = scene.wedge(1)
    assert floor.data["direction"] is None and floor.direction[2] > 0.5


def test_the_bolts_that_act_are_tied_to_their_wedge_and_all_the_others_are_drawn_along_the_tunnel():
    from _reference import SUPPORT_TUTORIAL_POINTS

    from ogr_infrablock.core.support.model import EndPattern, Pattern, Support

    start, end = SUPPORT_TUTORIAL_POINTS
    pattern = Pattern(length=5.0, in_plane_spacing=1.5, out_of_plane_spacing=2.5, start=start, end=end)
    project = quick_start().with_section("support", Support(patterns=(pattern,), end_patterns=(EndPattern(),)))
    scene = _scene(project)
    data = compute_wedges(project).data()
    acting = [b for b in scene.bolts if b.wedge is not None]
    assert len(acting) == len(data["bolts"]) > 0
    others = [b for b in scene.bolts if b.wedge is None]
    keys = [b.key for b in scene.bolts]
    assert len(keys) == len(set(keys)) + sum(1 for b in data["bolts"]) - len({tuple(b.key) for b in acting})
    z0, z1 = scene.z_range
    for bolt in others:
        assert math.isclose(np.linalg.norm(bolt.stop - bolt.start), bolt.length, rel_tol=1e-9)
        if bolt.key[0] == "pattern":
            assert z0 - 1e-9 <= float(bolt.start @ scene.frame[2]) <= z1 + 1e-9
        if bolt.key[0] == "end_pattern":  # at the face of its end
            face = z1 if bolt.key[4] == "near" else z0
            assert math.isclose(float(bolt.start @ scene.frame[2]), face, abs_tol=1e-9)
    # a bolt of an end wedge goes with it to its end
    for bolt in acting:
        if bolt.key[0] == "end_pattern":
            wedge = scene.wedge(bolt.wedge)
            assert math.isclose(float(bolt.start @ scene.frame[2]), float((wedge.vertices @ scene.frame[2]).min()
                                if wedge.end == "near" else (wedge.vertices @ scene.frame[2]).max()), abs_tol=1e-6)


def test_without_a_section_or_a_result_the_scene_has_no_wedges():
    from ogr_infrablock.core.views.scene import build_scene

    project = quick_start()
    assert build_scene(project.with_section("section", None), None).excavation is None
    scene = build_scene(project, None)
    assert scene.excavation is not None and scene.wedges == () and not scene.computed


def test_a_measure_gives_the_length_its_trend_and_plunge_the_local_coordinates_and_the_angle():
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.views.scene import measure

    frame = axes(45.0, 0.0)
    a, b, c = np.array([0.0, 0.0, 0.0]), np.array([3.0, 4.0, 0.0]), np.array([3.0, 4.0, -5.0])
    m = measure([a, b, c], frame)
    assert math.isclose(m["length"], 5.0)
    assert math.isclose(m["trend"], math.degrees(math.atan2(3.0, 4.0))) and m["plunge"] == 0.0
    assert math.isclose(m["angle"], 90.0)
    assert np.allclose(m["points"][1], frame @ b)
    down = measure([b, c], frame)
    assert math.isclose(down["plunge"], 90.0)


def test_the_axes_of_a_view_are_those_of_the_reference_program():
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.views.scene import view_axes

    frame = axes(30.0, 0.0)
    # plan: looking down (along −Y local in a level tunnel): X, Z; front: along −Z: X, Y; side: along X: Z, Y
    assert view_axes(frame, [0.0, 0.0, -1.0]) == (0, 2)
    assert view_axes(frame, -frame[2]) == (0, 1)
    assert view_axes(frame, frame[0]) == (2, 1)
