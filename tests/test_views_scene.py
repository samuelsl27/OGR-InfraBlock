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


# ------------------------------------------------------------ change of 2026-12-11: spot bolts moved (RF-13)


def _with_spot_bolts(spot=(), end_spot=()):
    from ogr_infrablock.core.support.model import Support

    return quick_start().with_section("support", Support(spot_bolts=tuple(spot), end_spot_bolts=tuple(end_spot)))


def _apply(project, kind: str, index: int, changes: dict):
    """What ``support_edit`` does with ``changes`` (spec 009, RF-28), in the core."""

    from ogr_infrablock.core.support.model import read_item, write_item

    support = project.section("support")
    items = list(support.items(kind))
    data = write_item(items[index])
    for key, value in changes.items():
        data[key] = {**data[key], **value} if key == "orientation" else value
    items[index] = read_item(kind, data, "item")
    return project.with_section("support", support.with_items(kind, tuple(items)))


def test_change_the_local_trend_and_plunge_of_a_direction_undo_local_direction():
    from ogr_infrablock.core.support.layout import local_direction, local_trend_plunge

    for trend, plunge in ((0.0, 0.0), (30.0, 20.0), (135.0, -40.0), (300.0, 75.0), (210.0, 0.0)):
        t, p = local_trend_plunge(local_direction(trend, plunge))
        assert math.isclose(t, trend, abs_tol=1e-9) and math.isclose(p, plunge, abs_tol=1e-9), (trend, plunge)
    assert local_trend_plunge([0.0, -1.0, 0.0]) == (0.0, 90.0)
    assert local_trend_plunge(3.0 * local_direction(30.0, 20.0)) == local_trend_plunge(local_direction(30.0, 20.0))


def test_change_a_spot_bolt_moved_by_its_head_is_translated_and_keeps_its_direction_and_length():
    from _reference import SUPPORT_TUTORIAL_POINTS

    from ogr_infrablock.core.support.model import SpotBolt
    from ogr_infrablock.core.views.spot import moved_spot_bolt, spot_segments

    start, _ = SUPPORT_TUTORIAL_POINTS
    project = _with_spot_bolts([SpotBolt(length=4.0, point=start)])
    scene = _scene(project)
    (bolt,) = spot_segments(project, scene)
    assert bolt.kind == "spot_bolts" and math.isclose(np.linalg.norm(bolt.end - bolt.head), 4.0)
    # along the axis: only the offset changes, and the «normal» becomes the trend and plunge it had
    shift = 3.0 * scene.frame[2]
    changes = moved_spot_bolt(project, scene, "spot_bolts", 0, bolt.head + shift, bolt.end + shift, True)
    assert math.isclose(changes["offset"], 3.0) and changes["orientation"]["kind"] == "trend_plunge"
    assert "length" not in changes
    (moved,) = spot_segments(_apply(project, "spot_bolts", 0, changes), scene)
    assert np.allclose(moved.head, bolt.head + shift) and np.allclose(moved.end, bolt.end + shift)
    # to another segment of the perimeter: the bolt does not turn to its normal there
    a, b = (np.asarray(v, dtype=float) for v in QUICK_START_SECTION[:2])
    other = np.array([*(0.5 * (a + b)), 0.0]) @ scene.frame
    changes = moved_spot_bolt(project, scene, "spot_bolts", 0, other, other + (bolt.end - bolt.head), True)
    (moved,) = spot_segments(_apply(project, "spot_bolts", 0, changes), scene)
    assert np.allclose(moved.head, other, atol=1e-9) and np.allclose(moved.end - moved.head, bolt.end - bolt.head)


def test_change_a_spot_bolt_moved_by_its_end_takes_that_trend_plunge_and_length():
    from _reference import SUPPORT_TUTORIAL_POINTS

    from ogr_infrablock.core.support.layout import local_direction
    from ogr_infrablock.core.support.model import SpotBolt
    from ogr_infrablock.core.views.spot import moved_spot_bolt, spot_segments

    start, _ = SUPPORT_TUTORIAL_POINTS
    project = _with_spot_bolts([SpotBolt(length=4.0, point=start, out_of_plane_angle=10.0)])
    scene = _scene(project)
    (bolt,) = spot_segments(project, scene)
    end = bolt.head + 3.0 * (local_direction(30.0, 20.0) @ scene.frame)
    changes = moved_spot_bolt(project, scene, "spot_bolts", 0, bolt.head, end, False)
    assert math.isclose(changes["orientation"]["trend"], 30.0) and math.isclose(changes["orientation"]["plunge"], 20.0)
    assert math.isclose(changes["length"], 3.0) and changes["out_of_plane_angle"] == 0.0
    (moved,) = spot_segments(_apply(project, "spot_bolts", 0, changes), scene)
    assert np.allclose(moved.head, bolt.head) and np.allclose(moved.end, end)


def test_change_an_end_spot_bolt_moves_on_its_face_and_the_far_end_is_mirrored_back():
    from ogr_infrablock.core.support.model import EndSpotBolt
    from ogr_infrablock.core.views.spot import moved_spot_bolt, spot_segments

    centre = tuple(np.mean(np.asarray(QUICK_START_SECTION, dtype=float), axis=0))
    project = _with_spot_bolts(end_spot=[EndSpotBolt(end="near", point=centre), EndSpotBolt(end="far", point=centre)])
    scene = _scene(project)
    for bolt in spot_segments(project, scene):
        sideways = 0.5 * scene.frame[0]
        changes = moved_spot_bolt(project, scene, bolt.kind, bolt.index, bolt.head + sideways, bolt.end + sideways, True)
        assert set(changes) == {"point"} and np.allclose(changes["point"], [centre[0] + 0.5, centre[1]])
        end = bolt.head + np.array([1.0, -2.0, 0.5]) @ scene.frame + 1.5 * (bolt.end - bolt.head)
        changes = moved_spot_bolt(project, scene, bolt.kind, bolt.index, bolt.head, end, False)
        moved = spot_segments(_apply(project, bolt.kind, bolt.index, changes), scene)[bolt.index]
        assert np.allclose(moved.head, bolt.head) and np.allclose(moved.end, end), bolt.index
    # out of the section, or the end at the head: why, and nothing to change
    far = np.array([1000.0, 1000.0, 0.0]) @ scene.frame
    bolt = spot_segments(project, scene)[0]
    assert moved_spot_bolt(project, scene, bolt.kind, 0, far, far + bolt.end - bolt.head, True).code == "spot.outside"
    assert moved_spot_bolt(project, scene, bolt.kind, 0, bolt.head, bolt.head, False).code == "spot.no_length"


def test_change_a_measure_gives_the_components_along_the_local_axes_and_snaps_by_class():
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.views.scene import measure

    frame = axes(45.0, 0.0)
    a = np.array([1.0, 2.0, 3.0])
    step = np.array([2.0, -1.0, 4.0])  # local
    m = measure([a, a + step @ frame], frame)
    assert np.allclose(m["components"], step) and math.isclose(m["length"], float(np.linalg.norm(step)))
    scene = _scene(quick_start())
    wedges = sum(len(w.vertices) for w in scene.wedges if w.drawable)
    tube = len(scene.excavation[0])
    assert len(scene.snap_points()) == wedges + tube + 2 * len(scene.bolts)
    assert len(scene.snap_points({"wedges"})) == wedges and len(scene.snap_points({"excavation"})) == tube
    assert len(scene.snap_points(set())) == 0


# ------------------------------------------------------------ R01-08 (decisions 61 and 62 of spec 011)


def _supported(layers=(), patterns=()):
    from ogr_infrablock.core.support.model import Support

    return quick_start().with_section("support", Support(shotcrete_layers=tuple(layers), patterns=tuple(patterns)))


def test_decision62_a_bolt_that_acts_brings_its_length_in_the_wedge_anchorage_force_and_efficiency():
    from _reference import SUPPORT_TUTORIAL_POINTS

    from ogr_infrablock.core.support.model import Pattern

    start, end = SUPPORT_TUTORIAL_POINTS
    project = _supported(patterns=[Pattern(length=5.0, start=start, end=end)])
    data = compute_wedges(project).data()
    scene = _scene(project)
    by_key = {(b["source"], b["item"], b["position"], b["row"], b["wedge"]): b for b in data["bolts"]}
    acting = [b for b in scene.bolts if b.wedge is not None]
    assert acting
    for bolt in acting:
        datum = by_key[bolt.key[:4] + (bolt.wedge,)]
        assert (bolt.inside, bolt.anchored, bolt.force) == (datum["inside"], datum["anchored"], datum["force"])
        assert bolt.efficiency == datum["efficiency"]
    assert all(b.inside is None and b.force is None for b in scene.bolts if b.wedge is None)


def test_decision61_the_shotcrete_is_the_stretch_covered_with_the_innermost_layer_moved_into_the_opening():
    from ogr_infrablock.core.support import layout
    from ogr_infrablock.core.support.model import ShotcreteLayer
    from ogr_infrablock.core.views.scene import SHOTCRETE_GAP, shotcrete_spans

    section = [tuple(v) for v in QUICK_START_SECTION]
    contour = layout.Contour(section)
    a, b, c = (contour.at(s)[0] for s in (0.1 * contour.total, 0.3 * contour.total, 0.5 * contour.total))
    # the first layer from a to c, the second (inner) from b to c: a–b in the first, b–c in the second
    first, second = ShotcreteLayer(property="one", start=a, end=c), ShotcreteLayer(property="two", start=b, end=c)
    spans = shotcrete_spans(contour, [first, second])
    assert [k for k, _, _ in spans] == [0, 1]
    assert math.isclose(spans[0][1], 0.1 * contour.total, rel_tol=1e-9)
    assert math.isclose(spans[0][2], 0.2 * contour.total, rel_tol=1e-9)
    assert math.isclose(spans[1][2], 0.2 * contour.total, rel_tol=1e-9)
    # the inner one first in the list: it covers a–c alone (the help: only the colour of the innermost layer)
    assert [k for k, _, _ in shotcrete_spans(contour, [second, first])] == [1]
    # a layer round the whole perimeter, starting past the first vertex, is one stretch
    whole = ShotcreteLayer(property="one", start=b, end=b)
    (k, s0, length), = shotcrete_spans(contour, [whole])
    assert k == 0 and math.isclose(length, contour.total, rel_tol=1e-9)
    # in the scene: extruded along the tunnel drawn, a gap into the opening (inside the section), in its colour's key
    from ogr_infrablock.core.support.model import ShotcreteProperty, Support

    project = quick_start().with_section("support", Support(
        shotcrete_properties=(ShotcreteProperty(key="one"), ShotcreteProperty(key="two", name="Two")),
        shotcrete_layers=(first, second)))
    scene = _scene(project)
    assert [key for key, _, _ in scene.shotcrete] == ["one", "two"]
    frame = scene.frame
    size = float(np.linalg.norm(np.ptp(np.asarray(QUICK_START_SECTION), axis=0)))
    for _, vertices, faces in scene.shotcrete:
        local = vertices @ frame.T
        assert np.allclose(sorted(set(np.round(local[:, 2], 9))), scene.z_range)
        assert layout.inside_section(section, local[:, :2]).all()  # in the opening
        gaps = [np.linalg.norm(np.asarray(contour.nearest(p)) - p) for p in local[:, :2]]
        assert max(gaps) <= 4.0 * SHOTCRETE_GAP * size + 1e-9 and min(gaps) >= SHOTCRETE_GAP * size * 0.999
        assert all(len(f) == 4 for f in faces)
    assert _scene(quick_start()).shotcrete == ()
