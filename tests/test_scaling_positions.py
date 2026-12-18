# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, decision 46 (the change of 2026-12-18; RF-12): the largest scaled wedge that rests on each segment
(``scaling.place``) — against the weights per segment of three variants of the scaling tutorial of the reference
program (rule 1), a dense grid of centres, the limits and a flat face of several segments."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import POSITION_PERSISTENCE_WEIGHTS
from _wedge_projects import project_with, scaling_tutorial

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.joints.calculation import wedge_joints
from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.core.wedges import perimeter, scaling
from ogr_infrablock.core.wedges.compute import _sizes, scale_context
from ogr_infrablock.core.wedges.solid import measures, perimeter_solid

UNIT_WEIGHT = 27.0


def _persistence(project, value: float):
    joints = project.section("joints")
    props = tuple(replace(p, continuity=Continuity("persistence", value)) for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=props))


def _wedges(project):
    """For each perimeter wedge the scaling scales: what ``place`` needs, as ``compute._perimeter_shapes`` gives it."""

    section = np.asarray(project.section("section").vertices, dtype=float)
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    context = scale_context(project)
    out = []
    for code in range(8):
        shape = perimeter.pyramid(joints.normals, code)
        cone = perimeter.plane_cone(shape, frame)
        where = perimeter.region(section, cone) if cone is not None else None
        if where is None:
            continue
        solid = perimeter_solid(where, shape, frame, joints.numbers)
        size = measures(solid, frame)
        candidates = context.candidates(code + 1, "perimeter")
        if size.code != 0 or not candidates:
            continue
        sizes = _sizes(size, perimeter.apex_height(section, where.apex), context.unit_weight, size.z_length)
        scaled = scaling.scale_perimeter(where, shape, cone, solid, frame, section, candidates, sizes,
                                         context.unit_weight, joints.numbers)
        if scaled is not None:
            out.append(dict(code=code + 1, where=where, shape=shape, cone=cone, solid=solid, frame=frame,
                            section=section, candidates=candidates, sizes=sizes, numbers=joints.numbers,
                            scaled=scaled))
    return out


def _place(w, continuous=True):
    return scaling.place(w["where"], w["shape"], w["cone"], w["solid"], w["frame"], w["section"], w["candidates"],
                         w["sizes"], UNIT_WEIGHT, w["numbers"], w["scaled"], continuous)


def _volume(w, region) -> float:
    return float(measures(perimeter_solid(region, w["shape"], w["frame"], w["numbers"]), w["frame"]).volume)


def _per_segment(wedges, continuous=True) -> dict[int, float]:
    """The weight (kN) of each segment: the largest of the wedges placed on it (decision 21 of spec 012)."""

    out: dict[int, float] = {}
    for w in wedges:
        for placed in _place(w, continuous):
            weight = UNIT_WEIGHT * _volume(w, placed.scaled.region)
            for segment in placed.segments:
                out[segment] = max(out.get(segment, 0.0), weight)
    return out


def test_rf2_the_thirty_fixed_centres_give_the_weights_of_the_reference_and_the_search_at_least_them():
    """Validation (rule 1): the reference places 30 centres at equal distances along the face and gives each segment the
    largest wedge that touches it; with that rule alone the 45 weights agree within 1.5 %. The continuous search gives
    every segment at least as much (RF-2), and never less than the reference beyond that 1.5 %."""

    for value, reference in POSITION_PERSISTENCE_WEIGHTS.items():
        wedges = _wedges(_persistence(scaling_tutorial(0), value))
        fixed = _per_segment(wedges, continuous=False)
        found = _per_segment(wedges)
        assert set(fixed) == set(found) == set(reference), (value, sorted(fixed), sorted(found))
        for segment, weight in reference.items():
            assert abs(fixed[segment] / weight - 1.0) <= 0.015, (value, segment, fixed[segment], weight)
            # (two wedges within PLACE_TIE are the same size: the one centred on the segment is kept)
            assert found[segment] >= fixed[segment] * (1.0 - scaling.PLACE_TIE), (value, segment, found[segment],
                                                                                   fixed[segment])
            assert found[segment] >= weight * (1.0 - 0.015), (value, segment, found[segment], weight)
    # the edge of a segment: segment 4 of 3 m, 14.75 kN in the reference and 24.1 kN where it is still touched
    wedges = _wedges(_persistence(scaling_tutorial(0), 3.0))
    assert _per_segment(wedges)[4] > 1.6 * POSITION_PERSISTENCE_WEIGHTS[3.0][4]


def _dense(w, count: int, limit: float) -> dict[int, float]:
    """The largest volume on each segment over ``count`` centres at equal distances, each solved on its own, of the
    wedges whose persistence, measured on the wedge given, is within ``limit`` (the search's measure jumps where an end
    of the footprint is at a vertex: decision 46)."""

    search = scaling._Curved(w["where"], w["shape"], w["solid"], w["frame"], w["section"], w["candidates"], UNIT_WEIGHT)
    sizes = w["sizes"]
    exceed = [math.log(c.limit / sizes.of(c)) / c.power for c in w["candidates"] if sizes.of(c) > c.limit]
    top = max(math.log(sizes.of(c) / c.limit) for c in w["candidates"] if sizes.of(c) > 0.0)
    u = np.linspace(0.0, 1.0, count)
    low, volume, *_ = search.solve(u, np.full(count, min(exceed)), np.zeros(count), np.full(count, top),
                                   np.full(count, float(sizes.volume)), 1e-10, prune=False)
    local, _ = search.centres(u)
    out: dict[int, float] = {}
    for k in range(count):
        if not math.isfinite(low[k]):
            continue
        region = perimeter.region_from_apex(w["section"], w["cone"], local[k] + math.exp(low[k]) * (search.apex2 -
                                                                                                    local[k]))
        if region is None:
            continue
        size = measures(perimeter_solid(region, w["shape"], w["frame"], w["numbers"]), w["frame"])
        if max(size.persistence) > limit * (1.0 + 1e-9):
            continue
        for segment in region.segments:
            out[segment] = max(out.get(segment, 0.0), float(size.volume))
    return out


def test_rf2_no_dense_grid_finds_a_larger_wedge_on_a_segment():
    """RF-2, continuous: 481 centres at equal distances find no wedge on a segment larger than the search's."""

    for value in (3.0, 1.5):
        for w in _wedges(_persistence(scaling_tutorial(0), value)):
            if len(w["where"].outline) == 3:
                continue
            dense = _dense(w, 481, value)
            placed = {s: p for p in _place(w) for s in p.segments}
            assert set(dense) <= set(placed), (value, w["code"])
            for segment, volume in dense.items():
                assert placed[segment].volume >= volume * (1.0 - 1e-4), (value, w["code"], segment,
                                                                          placed[segment].volume, volume)


def test_rf1_every_placed_wedge_fits_its_limits_and_rests_on_its_segments():
    for value in (3.0, 1.5, 6.0):
        for w in _wedges(_persistence(scaling_tutorial(0), value)):
            largest = set(w["where"].segments)
            for placed in _place(w):
                region = placed.scaled.region
                assert set(placed.segments) <= set(region.segments) and set(placed.segments) <= largest
                assert 0.0 < placed.scaled.factor < 1.0
                size = measures(perimeter_solid(region, w["shape"], w["frame"], w["numbers"]), w["frame"])
                assert max(size.persistence) <= value * (1.0 + 1e-6), (value, w["code"], max(size.persistence))
            # every segment of the largest wedge has its wedge, once
            covered = [s for p in _place(w) for s in p.segments]
            assert sorted(covered) == sorted(set(covered)) and set(covered) == largest


def test_rf1_the_deterministic_wedge_is_the_one_where_it_rests_and_largest():
    """The wedge of the deterministic analysis is the largest of all: on the segments where it rests, no placed wedge
    is smaller; where it is chosen, it is the same object."""

    for w in _wedges(_persistence(scaling_tutorial(0), 3.0)):
        if len(w["where"].outline) == 3:
            continue
        deterministic = _volume(w, w["scaled"].region)
        for placed in _place(w):
            volume = _volume(w, placed.scaled.region)
            if set(placed.segments) & set(w["scaled"].region.segments):
                assert volume >= deterministic * (1.0 - 1e-4), (w["code"], placed.segments, volume, deterministic)
            if placed.scaled is w["scaled"]:
                assert placed.scaled.position == w["scaled"].position


def test_rf1_on_a_flat_face_of_several_segments_each_takes_the_wedge_centred_on_it():
    """A square tunnel whose roof is three aligned segments: the roof wedge scaled by its persistence is the same on any
    of them (a homothety about a point of a straight face); each segment takes the one centred on it."""

    section = [(0.0, 0.0), (6.0, 0.0), (6.0, 6.0), (4.0, 6.0), (2.0, 6.0), (0.0, 6.0)]
    project = project_with(section, [(45.0, 0.0, "p1"), (45.0, 120.0, "p1"), (45.0, 240.0, "p1")])
    wedges = _wedges(_persistence(project, 2.0))
    roof = next(w for w in wedges if set(w["where"].segments) == {3, 4, 5})
    placed = _place(roof)
    assert [p.segments for p in placed] == [(3,), (4,), (5,)]
    volumes = [_volume(roof, p.scaled.region) for p in placed]
    assert np.allclose(volumes, _volume(roof, roof["scaled"].region), rtol=1e-9)
    for p in placed:
        (segment,) = p.segments
        a, b = np.asarray(project.section("section").vertices[segment - 1]), np.asarray(
            project.section("section").vertices[segment % 6])
        outline = p.scaled.region.outline
        middle = 0.5 * (np.asarray(outline[1]) + np.asarray(outline[-1]))
        width = abs(outline[1][0] - outline[-1][0])
        centre = 0.5 * (a + b)
        # centred on it, unless the face ends first
        assert abs(middle[0] - centre[0]) < 1e-9 or abs(middle[0] - width / 2) < 1e-9 or \
            abs(middle[0] - (6.0 - width / 2)) < 1e-9
    assert placed[1].scaled is roof["scaled"]  # the middle segment: the wedge of the deterministic analysis


# ------------------------------------------------------------ T2: in the wedges of a project (compute_wedges)


def _roof_bolts(project, spacing: float = 1.5):
    from ogr_infrablock.core.support.model import Pattern, Support

    pattern = Pattern(length=3.0, in_plane_spacing=spacing, out_of_plane_spacing=spacing, start=(51.0, 56.0),
                      end=(44.0, 56.0))
    return project.with_section("support", Support(patterns=(pattern,)))


def test_the_deterministic_wedges_do_not_change_with_the_positions():
    """Decision 46: the placed wedges are computed only when asked, and the wedges of the deterministic analysis, their
    data per segment, critical wedges and bolts are the same with them."""

    from ogr_infrablock.core.wedges.compute import compute_wedges

    project = _roof_bolts(_persistence(scaling_tutorial(0), 1.5))
    plain = compute_wedges(project)
    placed = compute_wedges(project, positions=True)
    assert plain.positions == () and placed.positions
    assert [w.data() for w in plain.wedges] == [w.data() for w in placed.wedges]
    assert plain.data() == placed.data()


def test_rf3_each_placed_wedge_is_held_by_the_bolts_that_cross_it_where_it_is():
    """RF-3 of the change: the bolts of a pattern on the roof cross the roof wedge of the deterministic analysis but not
    the one placed on segment 14, which falls (FS 0); each placed wedge without bolts has its factor of safety without
    support."""

    from ogr_infrablock.core.wedges.compute import compute_wedges

    bare = compute_wedges(_persistence(scaling_tutorial(0), 1.5), positions=True)
    held = compute_wedges(_roof_bolts(_persistence(scaling_tutorial(0), 1.5)), positions=True)
    assert held.wedge(8).supported and held.wedge(8).fs > 1.0
    roof = {w.placed_on: w for w in held.positions if w.number == 8}
    assert not roof[(14,)].supported and roof[(14,)].fs == 0.0
    assert any(w.supported for w in roof.values())
    unsupported = {(w.number, w.placed_on): w for w in bare.positions}
    for w in held.positions:
        assert w.apex == unsupported[(w.number, w.placed_on)].apex  # the same places: the support does not move them
        if w.supported:
            assert w.fs_unsupported == unsupported[(w.number, w.placed_on)].fs
        else:
            assert w.fs == unsupported[(w.number, w.placed_on)].fs
    # every segment of the scaled wedges has one wedge of each of their codes
    for number in (1, 4, 5, 8):
        on = [s for w in held.positions if w.number == number for s in w.placed_on]
        assert sorted(on) == sorted(set(on)) and set(on) == set(held.wedge(number).extent_segments)


def test_rf4_the_wedges_on_a_segment_are_those_placed_on_it():
    from ogr_infrablock.core.wedges.compute import compute_wedges, wedges_on_segment

    wedges = compute_wedges(_roof_bolts(_persistence(scaling_tutorial(0), 1.5)), positions=True)
    shown = wedges_on_segment(wedges, 14)
    roof = shown.wedge(8)
    assert 14 in roof.placed_on and roof.fs == 0.0 and roof.apex != wedges.wedge(8).apex
    assert shown.wedge(1) == wedges.wedge(1)  # a wedge with none placed on that segment stays
    assert shown.critical["min_fs"] == 8 and 8 in shown.segments[13]["wedges"]
    assert wedges_on_segment(compute_wedges(_persistence(scaling_tutorial(0), 1.5)), 14).wedges == \
        compute_wedges(_persistence(scaling_tutorial(0), 1.5)).wedges  # without positions: nothing to show
