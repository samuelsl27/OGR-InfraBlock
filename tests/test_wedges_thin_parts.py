# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 17 (R01-03 of the review): the thin parts of a wedge — a tail along an edge of its pyramid almost
parallel to the axis, a joint parallel to the axis that ends at a vertex of the section, a spike of its region — measured
as the reference program's batch calculation gives them (rule 1), the trace limit acting on them, a part too thin to
measure left out and said, and the true reason when a wedge is not formed."""

from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import replace

import numpy as np
from _reference import CAVERN_WEDGES, SPIKE_SAMPLE, TAIL_WEDGES
from _wedge_projects import cavern, spike_sample, tail_project
from ogr_coreblock.geometry import block

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.joints.calculation import wedge_joints
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.section.model import SECTION, WEDGE_MEASURE
from ogr_infrablock.core.wedges import compute, perimeter, solid as solid_module
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling
from ogr_infrablock.core.wedges.solid import FINE_TOL, THIN_SHARE, measures, perimeter_solid
from ogr_infrablock.i18n import words


def _largest(project, number: int):
    """The largest perimeter wedge ``number`` of ``project``: its solid as built and its measures."""

    section = np.asarray(project.section("section").vertices, dtype=float)
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    shape = perimeter.pyramid(joints.normals, number - 1)
    where = perimeter.region(section, perimeter.plane_cone(shape, frame))
    built = perimeter_solid(where, shape, frame, joints.numbers)
    return built, measures(built, frame), frame


def _close(a, b, rel) -> bool:
    return all(math.isclose(float(x), float(y), rel_tol=rel) for x, y in zip(np.atleast_1d(a), np.atleast_1d(b)))


# ------------------------------------------------------------ the tails (RF-1)


def test_decision17_the_tails_of_eight_wedges_are_measured_as_the_reference():
    for (trend, combination, number), ref in TAIL_WEDGES.items():
        what = (trend, combination, number)
        wedge = compute_wedges(tail_project(trend, combination)).wedge(number)
        assert wedge is not None and wedge.valid, what
        assert math.isclose(wedge.volume, ref["volume"], rel_tol=1e-6), (what, wedge.volume)
        assert math.isclose(wedge.z_length, ref["z_length"], rel_tol=1e-3), (what, wedge.z_length)
        assert _close([j.persistence for j in wedge.joints], ref["persistence"], 1e-3), what
        assert _close([j.trace for j in wedge.joints], ref["trace"], 1e-3), what


def test_decision17_the_core_measures_those_tails_with_its_default_tolerance():
    # the change of 2026-12-21 (OGR-CoreBlock v0.1.23, its spec 004, RF-15 to RF-17: a part is flat by its thickness,
    # not by L³): with the default tolerance no part of a tail is lost any more, so the fine step is not needed for them
    # and the wedge is measured as built; the reference is still met (the test above)
    for trend, combination, number in TAIL_WEDGES:
        what = (trend, combination, number)
        built, size, _ = _largest(tail_project(trend, combination), number)
        first = block(built.normals[None], built.ds[None], built.layout)
        dead = np.isnan(np.asarray(first.vertices[0], dtype=float)).all(axis=(1, 2))
        assert bool(first.valid[0]) and not dead.any(), what
        assert size.solid is built and size.solid.tol == solid_module.REL_TOL, what
        assert size.dropped == 0.0 and not size.failed, what


def test_decision17_the_fine_step_stays_for_what_the_core_still_cannot_measure():
    # the spike of sample 936 is still unbounded for the core with its default angular tolerance: the fine step and the
    # thin part left out are still what form the wedge (the test above: its volume and factor of safety)
    built, size, _ = _largest(spike_sample(), SPIKE_SAMPLE["wedge"])
    assert size.solid.tol == FINE_TOL and 0.0 < size.dropped <= THIN_SHARE and not size.failed


def test_decision17_a_wedge_that_needs_nothing_is_measured_as_before():
    built, size, _ = _largest(cavern(), 2)
    assert size.solid is built and size.solid.tol == solid_module.REL_TOL and size.dropped == 0.0


# ------------------------------------------------------------ a joint parallel to the axis (RF-2, RF-3)


def test_decision17_the_trace_of_a_joint_parallel_to_the_axis_is_its_edge_at_the_vertex():
    wedges = compute_wedges(cavern())
    for number, ref in CAVERN_WEDGES.items():
        wedge = wedges.wedge(number)
        assert wedge is not None and wedge.valid, number
        assert math.isclose(wedge.volume, ref["volume"], rel_tol=1e-9), number
        assert math.isclose(wedge.z_length, ref["z_length"], rel_tol=1e-9), number
        assert _close([j.trace for j in wedge.joints], ref["trace"], 1e-9), (number, [j.trace for j in wedge.joints])
        assert _close([j.persistence for j in wedge.joints], ref["persistence"], 1e-9), number


def test_decision17_that_trace_is_the_limit_of_turning_the_joint():
    for turn in (1e-3, -1e-3, 1e-6, -1e-6):
        wedges = compute_wedges(cavern(turn))
        for number in (1, 7):
            trace = wedges.wedge(number).joints[2].trace
            assert math.isclose(trace, CAVERN_WEDGES[number]["trace"][2], rel_tol=1e-3), (turn, number, trace)


def test_decision17_a_trace_limit_acts_on_a_joint_parallel_to_the_axis():
    limit = 2.0

    def limited(project):
        trace = [Limit(), Limit(), Limit(True, limit)]
        return compute_wedges(project.with_section("scaling", Scaling(ScaleLimits(trace=tuple(trace)))))

    exact, turned = limited(cavern()), limited(cavern(1e-3))
    for number in (1, 2, 7, 8):
        wedge, other = exact.wedge(number), turned.wedge(number)
        assert wedge.valid and wedge.reason is None, (number, wedge.reason)
        assert wedge.scaled_by == {"parameter": "trace_length", "joint": 3}, number
        assert wedge.joints[2].trace <= limit * (1.0 + 1e-9), number
        assert math.isclose(wedge.volume, other.volume, rel_tol=1e-2), (number, wedge.volume, other.volume)


# ------------------------------------------------------------ a part too thin to measure (RF-4, RF-5)


def test_decision17_the_wedge_with_a_spike_forms_without_it_and_says_so():
    number = SPIKE_SAMPLE["wedge"]
    wedges = compute_wedges(spike_sample())
    wedge = wedges.wedge(number)
    assert wedge is not None and wedge.valid, wedges.not_formed
    assert math.isclose(wedge.volume, SPIKE_SAMPLE["volume"], rel_tol=1e-4), wedge.volume
    assert math.isclose(wedge.fs, SPIKE_SAMPLE["fs"], rel_tol=1e-3), wedge.fs
    notes = [n for n in wedges.notes if n.code == "wedge.thin_part"]
    assert [n.fields["number"] for n in notes] == [number]
    _, size, _ = _largest(spike_sample(), number)
    assert 0.0 < size.dropped <= THIN_SHARE and not size.failed
    # the spike is what the reference adds to the lengths: without it they are shorter, never longer
    assert wedge.z_length < SPIKE_SAMPLE["z_length"]
    assert all(j.trace <= t * (1.0 + 1e-9) for j, t in zip(wedge.joints, SPIKE_SAMPLE["trace"]))


def test_decision17_turned_so_that_the_core_measures_the_spike_it_gives_the_reference_lengths():
    # the spike widens when the second joint turns 0.001° in dip: then the fine tolerance measures it
    wedge = compute_wedges(spike_sample((1, 0, 1e-3))).wedge(SPIKE_SAMPLE["wedge"])
    assert math.isclose(wedge.z_length, SPIKE_SAMPLE["z_length"], rel_tol=1e-3), wedge.z_length
    assert _close([j.trace for j in wedge.joints], SPIKE_SAMPLE["trace"], 1e-3)
    assert _close([j.persistence for j in wedge.joints], SPIKE_SAMPLE["persistence"], 1e-3)


@contextmanager
def _thin_share(value: float):
    saved = solid_module.THIN_SHARE
    solid_module.THIN_SHARE = value
    try:
        yield
    finally:
        solid_module.THIN_SHARE = saved


def test_decision17_a_part_that_fails_and_is_not_thin_makes_the_wedge_unmeasurable():
    with _thin_share(0.0):
        wedges = compute_wedges(spike_sample())
    code = perimeter.code_text(SPIKE_SAMPLE["wedge"] - 1)
    reasons = dict(wedges.not_formed)
    assert reasons[code].code == "wedge.unmeasurable", reasons
    assert wedges.wedge(SPIKE_SAMPLE["wedge"]) is None


def test_decision17_no_room_is_only_for_a_region_without_area():
    # sample 936 said «no room» for its wedge [2]; now only the codes whose pyramid touches the section at one point do
    wedges = compute_wedges(spike_sample())
    assert all(reason.code != "wedge.no_room" for code, reason in wedges.not_formed
               if code == perimeter.code_text(SPIKE_SAMPLE["wedge"] - 1))


def test_decision17_the_reason_of_a_wedge_that_cannot_be_used():
    assert compute._invalid_reason(1e-10, np.ones(3), 0.0).code == "wedge.too_small"
    assert compute._invalid_reason(0.5, np.array([1.0, 0.0, 1.0]), 0.0).code == "wedge.joint_without_face"
    assert compute._invalid_reason(0.5, np.array([1.0, 0.0, 1.0]), 0.0, (4, 2, 5)).fields["joint"] == 2
    assert compute._invalid_reason(0.5, np.array([1.0, 0.0, 0.0]), 1e-6).code == "wedge.unmeasurable"
    assert compute._invalid_reason(0.5, np.ones(3), 0.0).code == "wedge.too_small"  # the equilibrium failed


def test_decision17_the_new_messages_in_spanish():
    assert say("wedge.unmeasurable").render(words("es")).startswith("Sus partes son demasiado finas")
    assert "J2" in say("wedge.joint_without_face", joint=2).render(words("es"))
    assert "[2]" in say("wedge.thin_part", number=2).render(words("es"))


# ------------------------------------------------------------ results kept before (decision 7 of R01-03)


def test_decision17_the_fingerprint_of_a_section_carries_the_measure():
    project = cavern()
    assert SECTION.fingerprint_data(project.section("section"))["wedge_measure"] == WEDGE_MEASURE == 2
    assert SECTION.fingerprint_data(None) is None
    same = replace(project.section("section"))
    assert SECTION.fingerprint_data(same) == SECTION.fingerprint_data(project.section("section"))
