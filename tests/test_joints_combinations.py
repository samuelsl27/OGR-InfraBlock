# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-12, RF-13, RF-29: the combinations of three joints, the step from one to the next, and the
joints of a combination that are parallel.

The number of combinations is C(n, 3) = n! / (3!·(n − 3)!) (the help of the reference program, «Multiple
Joint Combinations»: 5 joints, 10 combinations; its Tutorial 15). Two joints are parallel when
OGR-CoreBlock finds no line of intersection (``intersection_line``, ``PARALLEL`` within 1e-4°: spec 002)."""

from __future__ import annotations

import math

from ogr_infrablock.core.joints.combinations import (
    all_combinations,
    count,
    parallel_pairs,
    position,
    stepped,
)
from ogr_infrablock.core.joints.model import Joint, Joints, default_property


def _joints(*orientations, combination=(1, 2, 3)) -> Joints:
    return Joints(tuple(Joint(dip, direction) for dip, direction in orientations), combination,
                  (default_property(),))


def test_the_number_of_combinations_is_n_choose_3():
    assert count(5) == 10 == math.factorial(5) // (math.factorial(3) * math.factorial(2))
    assert count(10) == 120 and count(3) == 1 and count(30) == 4060


def test_the_combinations_of_five_joints_in_lexicographic_order():
    assert all_combinations(5) == ((1, 2, 3), (1, 2, 4), (1, 2, 5), (1, 3, 4), (1, 3, 5), (1, 4, 5), (2, 3, 4),
                                   (2, 3, 5), (2, 4, 5), (3, 4, 5))
    assert len(all_combinations(10)) == 120 and len(set(all_combinations(10))) == 120


def test_a_step_goes_from_the_combination_sorted_to_the_next_or_the_previous_and_round():
    assert stepped((1, 2, 3), 5, 1) == (1, 2, 4)
    assert stepped((3, 1, 2), 5, 1) == (1, 2, 4)  # the roles of the selectors do not change the order
    assert stepped((2, 4, 5), 5, 1) == (3, 4, 5)
    assert stepped((3, 4, 5), 5, 1) == (1, 2, 3)
    assert stepped((1, 2, 3), 5, -1) == (3, 4, 5)
    assert stepped((5, 1, 3), 5, -1) == (1, 3, 4)
    combination, seen = (1, 2, 3), []
    for _ in range(10):
        seen.append(combination)
        combination = stepped(combination, 5, 1)
    assert tuple(seen) == all_combinations(5) and combination == (1, 2, 3)


def test_with_three_joints_there_is_no_other_combination():
    assert stepped((2, 1, 3), 3, 1) == (2, 1, 3) and stepped((1, 2, 3), 3, -1) == (1, 2, 3)


def test_the_position_of_a_combination_counts_from_1():
    assert position((1, 2, 3), 5) == 1 and position((3, 5, 2), 5) == 8 and position((3, 4, 5), 5) == 10
    for n in (3, 4, 7):
        assert [position(c, n) for c in all_combinations(n)] == list(range(1, count(n) + 1))


def test_two_joints_of_the_combination_are_parallel_within_the_tolerance_of_the_core():
    parallel = parallel_pairs(_joints((45.0, 180.0), (45.0, 180.00005), (45.0, 300.0)))
    assert [(s.code, s.fields["first"], s.fields["second"]) for s in parallel] == [("joints.parallel", 1, 2)]
    assert parallel[0].english == "Joints 1 and 2 are parallel: they form no wedge"
    assert parallel_pairs(_joints((45.0, 180.0), (45.0, 180.001), (45.0, 300.0))) == []
    # a vertical plane written with either of its two dip directions is the same plane
    vertical = _joints((60.0, 10.0), (90.0, 30.0), (45.0, 300.0), (90.0, 210.0), combination=(4, 1, 2))
    assert [(s.fields["first"], s.fields["second"]) for s in parallel_pairs(vertical)] == [(4, 2)]


def test_joints_out_of_the_combination_are_not_looked_at():
    joints = _joints((45.0, 180.0), (45.0, 60.0), (45.0, 300.0), (45.0, 180.0))
    assert parallel_pairs(joints) == []
    assert len(parallel_pairs(Joints(joints.joints, (1, 4, 2), joints.properties))) == 1


def test_three_joints_all_parallel_give_the_three_pairs():
    joints = _joints((30.0, 90.0), (30.0, 90.0), (30.0, 90.0))
    assert [(s.fields["first"], s.fields["second"]) for s in parallel_pairs(joints)] == [(1, 2), (1, 3), (2, 3)]
