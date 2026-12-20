# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, decision 31 (R01-36 of the review): the scaled wedge of a curved face is the largest that fits its limits
— against the batch calculation of the reference program (its quick-start tutorial with a length of 5 m, rule 1) and
a dense search along the face measured on the wedges given; the wedges set at the vertices of the section, the peaks
refined, the check on the wedge given and the fingerprint."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import QUICK_START_Z_LENGTH_FLOOR
from _wedge_projects import quick_start, scaling_tutorial

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import EXCAVATION, SCALE_SEARCH, axis_of
from ogr_infrablock.core.joints.calculation import wedge_joints
from ogr_infrablock.core.joints.model import JOINTS, Continuity
from ogr_infrablock.core.wedges import perimeter, scaling
from ogr_infrablock.core.wedges.compute import _sizes, compute_wedges, scale_context
from ogr_infrablock.core.wedges.options import SCALING, Limit, ScaleLimits, Scaling
from ogr_infrablock.core.wedges.solid import measures, perimeter_solid

#: the dense search of the tests: centres along the face, and how many of its largest are measured on the wedges given
DENSE = 241
CHECKED = 4


def _scaled(project, **limits):
    return project.with_section("scaling", Scaling(ScaleLimits(**limits)))


def _z_length_5():
    return _scaled(quick_start(), z_length=Limit(True, QUICK_START_Z_LENGTH_FLOOR["limit"]))


def _curved(project) -> list[dict]:
    """Each perimeter wedge on a curved face the scaling scales: what ``scale_perimeter`` takes."""

    section = np.asarray(project.section("section").vertices, dtype=float)
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    context = scale_context(project)
    out = []
    for code in range(8):
        shape = perimeter.pyramid(joints.normals, code)
        cone = perimeter.plane_cone(shape, frame)
        where = perimeter.region(section, cone) if cone is not None else None
        if where is None or len(where.outline) == 3:
            continue
        solid = perimeter_solid(where, shape, frame, joints.numbers)
        size = measures(solid, frame)
        candidates = context.candidates(code + 1, "perimeter")
        if size.code != 0 or not candidates:
            continue
        sizes = _sizes(size, perimeter.apex_height(section, where.apex), context.unit_weight, size.z_length)
        if not any(sizes.of(c) > c.limit for c in candidates):
            continue
        out.append(dict(code=code + 1, args=(where, shape, cone, solid, frame, section, candidates, sizes,
                                             context.unit_weight, joints.numbers)))
    return out


def _given(args, region) -> float:
    where, shape, cone, solid, frame, *_ , numbers = args
    return float(measures(perimeter_solid(region, shape, frame, numbers), frame).volume)


def _dense(args) -> float:
    """The largest wedge of a dense search along the face (:data:`DENSE` centres to 1e-9 in log s, none left), its
    :data:`CHECKED` largest measured on the wedge given (``_Exact``, as the program does with its own)."""

    where, shape, cone, solid, frame, section, candidates, sizes, unit_weight, numbers = args
    search = scaling._Curved(where, shape, solid, frame, section, candidates, unit_weight)
    start = min(math.log(c.limit / sizes.of(c)) / c.power for c in candidates if sizes.of(c) > c.limit)
    top = max(math.log(sizes.of(c) / c.limit) for c in candidates if sizes.of(c) > 0.0)
    u = np.linspace(0.0, 1.0, DENSE)
    low, volume, *_ = search.solve(u, np.full(DENSE, start), np.zeros(DENSE), np.full(DENSE, top),
                                   np.full(DENSE, sizes.volume), 1e-9, prune=False)
    best = 0.0
    local, _ = search.centres(u)
    for k in np.argsort(-volume)[:CHECKED]:
        if not math.isfinite(low[k]):
            continue
        s = math.exp(low[k])
        exact = scaling._Exact(where, shape, cone, frame, section, candidates, unit_weight, local[k], numbers)
        found = exact.refine(s)
        if found is not None:
            s = found[0]
        region = perimeter.region_from_apex(section, cone, local[k] + s * (search.apex2 - local[k]))
        if region is not None:
            best = max(best, _given(args, region))
    return best


def _fits(args, scaled) -> bool:
    where, shape, cone, solid, frame, section, candidates, sizes, unit_weight, numbers = args
    size = measures(perimeter_solid(scaled.region, shape, frame, numbers), frame)
    found = _sizes(size, perimeter.apex_height(section, scaled.region.apex), unit_weight, size.z_length)
    return not scaling._exceeded(candidates, found) and all(found.of(c) <= c.limit * (1 + 1e-9) for c in candidates)


# ------------------------------------------------------------ the reference (rule 1)


def test_decision31_the_floor_wedge_with_a_length_of_5_m_is_the_largest_and_not_below_the_reference():
    floor = compute_wedges(_z_length_5()).wedge(1)
    reference = QUICK_START_Z_LENGTH_FLOOR
    assert floor.scaled_by == {"parameter": "z_length", "joint": None}
    assert abs(floor.z_length - reference["limit"]) < 1e-6 and floor.z_length <= reference["limit"] * (1 + 1e-9)
    # the reference stops a little below its limit (decision 6) and gives 17.06 m³; here, on the limit, 17.32 (the search
    # before decision 31: 16.67, 2.3 % below it)
    assert floor.volume >= reference["volume"], floor.volume
    # and no centre of a dense search along the face gives a larger one, measured on the wedges given
    (args,) = [w["args"] for w in _curved(_z_length_5()) if w["code"] == 1]
    assert floor.volume >= _dense(args) * (1.0 - 1e-6), (floor.volume, _dense(args))


def test_decision31_the_search_before_it_fell_short_of_that_wedge():
    # what the review found (R01-36): 13 centres and the refinement of the best peak alone; rule 7, the change moves
    # the number
    saved = scaling.CORNERS, scaling.PEAKS
    try:
        scaling.CORNERS, scaling.PEAKS = False, 1
        before = compute_wedges(_z_length_5()).wedge(1).volume
    finally:
        scaling.CORNERS, scaling.PEAKS = saved
    now = compute_wedges(_z_length_5()).wedge(1).volume
    assert before < QUICK_START_Z_LENGTH_FLOOR["volume"] < now
    assert now / before - 1.0 > 0.03, (before, now)


# ------------------------------------------------------------ the search against a dense one (RF-6, RF-7)


def test_decision31_every_curved_wedge_is_within_half_a_percent_of_a_dense_search_and_fits_its_limits():
    projects = [
        _z_length_5(),
        _scaled(quick_start(), trace=(Limit(True, 5.0), Limit(), Limit())),
        _scaled(quick_start(), persistence=(Limit(True, 4.0), Limit(True, 4.0), Limit(True, 4.0))),
        _scaled(quick_start(), apex_height=Limit(True, 1.5)),
        _scaled(quick_start(), trace=(Limit(True, 8.0), Limit(), Limit())),
        scaling_tutorial(2),
        scaling_tutorial(4),
    ]
    checked = 0
    for project in projects:
        for w in _curved(project):
            scaled = scaling.scale_perimeter(*w["args"])
            assert scaled is not None
            assert _fits(w["args"], scaled), w["code"]
            volume, dense = _given(w["args"], scaled.region), _dense(w["args"])
            assert volume >= dense * (1.0 - 0.005), (w["code"], volume, dense)
            checked += 1
    assert checked >= 12, checked


def test_decision31_the_wedges_set_at_the_vertices_find_the_peaks_the_centres_miss():
    # RF-3 of R01-36: the floor wedge of the quick-start tutorial (a stepped floor) with a trace of 3 m of J2, or an apex
    # height of 1 m: its largest wedge is next to where a side passes a corner of the step, between two centres of the
    # grid; the wedges set at the vertices give that peak to the refinement
    for limits in ({"trace": (Limit(), Limit(True, 3.0), Limit())}, {"apex_height": Limit(True, 1.0)}):
        (args,) = [w["args"] for w in _curved(_scaled(quick_start(), **limits)) if w["code"] == 1]
        found = _given(args, scaling.scale_perimeter(*args).region)
        saved = scaling.CORNERS
        try:
            scaling.CORNERS = False
            without = _given(args, scaling.scale_perimeter(*args).region)
        finally:
            scaling.CORNERS = saved
        assert found >= _dense(args) * (1.0 - 0.005), (limits, found)
        assert found / without - 1.0 > 0.3, (limits, found, without)


def test_decision31_next_to_a_jump_of_its_measure_the_wedge_is_within_half_a_percent_of_the_largest():
    # the quick-start tutorial with a trace of 6 m of J1 (its stepped floor): R01-36 saw the trace of the roof wedge [8]
    # jump from 5.99973 to 6.00121 m within a factor 1e-10 (its side reaching past a corner of the step) and took the
    # 9.5856 m³ below the jump. Spec 005, decision 17 (R01-03 of the review): the jump was a thin part of the wedge lost to
    # the tolerance of the core; measured, the trace is 6.0012 m on both sides, so that wedge did not fit, and the
    # largest that fits is on its limit a little further along the face, 9.5759 m³
    project = quick_start()
    joints = project.section("joints")
    rough = replace(joints.properties[0], continuity=Continuity("trace_length", 6.0))
    project = project.with_section("joints", replace(joints, properties=(rough, joints.properties[1])))
    (args,) = [w["args"] for w in _curved(project) if w["code"] == 8]
    where, shape, cone, solid, frame, section, candidates, sizes, unit_weight, numbers = args
    scaled = scaling.scale_perimeter(*args)
    assert _fits(args, scaled)
    assert _given(args, scaled.region) >= 9.5759 * (1.0 - 1e-4)
    # no jump any more: the wedge that was taken below it does not fit, and a factor 1e-9 larger measures the same
    centre = scaling._Face(where.outline).at(np.array([0.5300925925925926]))[0]
    exact = scaling._Exact(where, shape, cone, frame, section, candidates, unit_weight, centre, numbers)
    s = 0.6401395908786524
    below, above = exact.excess(s)[0], exact.excess(s * (1.0 + 1e-9))[0]
    assert 0.0 < below and abs(above - below) < 1e-6, (below, above)


def test_decision31_a_wedge_the_search_measures_larger_is_kept_only_if_it_is_larger_as_given():
    # the quick-start tutorial with a trace of 5 m of J1: wedge [6] (two segments) is the same as [3] once scaled; a
    # wedge set at a vertex measures 17.578 m³ in the search but 17.493 as given (the trace of the search is short
    # next to a vertex: R01-02, decision 16), and is not taken
    wedges = compute_wedges(_scaled(quick_start(), trace=(Limit(True, 5.0), Limit(), Limit())))
    left, right = wedges.wedge(6), wedges.wedge(3)
    assert abs(left.volume - right.volume) <= 1e-6 * right.volume, (left.volume, right.volume)
    assert abs(left.joints[0].trace - 5.0) < 1e-8


def test_decision31_the_peaks_are_the_largest_local_ones_and_a_flat_stretch_is_none():
    u = np.array([0.0, 0.25, 0.5, 0.75, 1.0, 0.6])
    volume = np.array([1.0, 3.0, 2.0, 2.5, 4.0, 2.0])
    # in the order of u: 1, 3, 2, 2, 2.5, 4 — peaks at 0.25 and 1 (0.75 is below 1), refined between their neighbours
    assert scaling._peaks(u, volume, 3) == [(4, 0.75, 1.0), (1, 0.0, 0.5)]
    assert scaling._peaks(u, volume, 1) == [(4, 0.75, 1.0)]
    assert scaling._peaks(np.linspace(0.0, 1.0, 5), np.full(5, 2.0), 3) == []
    # a wedge set at a vertex (not a ray) is a peak against the rays on each side and bounds no interval; one whose
    # factor was not found (left by the search) is no peak
    ray = np.array([True, True, True, True, True, False])
    volume = np.array([1.0, 3.0, 2.0, 2.5, 4.0, 5.0])
    assert scaling._peaks(u, volume, 3, ray=ray)[:2] == [(5, 0.5, 0.75), (4, 0.75, 1.0)]
    settled = np.array([True, True, True, True, False, True])
    assert [k for k, *_ in scaling._peaks(u, volume, 3, settled, ray)] == [5, 1]


# ------------------------------------------------------------ results kept before (spec 001, RF-12)


def test_decision31_the_fingerprint_of_what_scales_a_wedge_carries_the_search_and_the_rest_does_not():
    project = quick_start()
    assert "scale_search" not in SCALING.fingerprint_data(project.section("scaling"))
    assert {"scale_search": SCALE_SEARCH} not in JOINTS.fingerprint_data(project.section("joints"))
    assert "scale_search" not in EXCAVATION.fingerprint_data(project.section("excavation"))
    scaled = _z_length_5().section("scaling")
    assert SCALING.fingerprint_data(scaled)["scale_search"] == SCALE_SEARCH
    joints = project.section("joints")
    finite = replace(joints, properties=tuple(replace(p, continuity=Continuity("persistence", 4.0))
                                              for p in joints.properties))
    assert JOINTS.fingerprint_data(finite)[-1] == {"scale_search": SCALE_SEARCH}
    excavation = replace(project.section("excavation"), length_on=True, length=10.0)
    assert EXCAVATION.fingerprint_data(excavation)["scale_search"] == SCALE_SEARCH
