# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The combinations of three joints (spec 004, RF-12, RF-13, RF-29; plan, «Ternas»).

With n joints there are C(n, 3) = n! / (3!·(n − 3)!) combinations of three (the help of the reference
program, «Multiple Joint Combinations»). They are gone through in lexicographic order of the combination
sorted: 1-2-3, 1-2-4 … (n−2)-(n−1)-n, and round again. Joint numbers start at 1 (RF-5).
"""

from __future__ import annotations

import itertools
import math

import numpy as np
from ogr_coreblock.orientation import Code, intersection_line, plane_normal

from ogr_infrablock.core.messages import Said, say


def count(n: int) -> int:
    """RF-13: the number of combinations of three of ``n`` joints."""

    return math.comb(n, 3) if n >= 3 else 0


def all_combinations(n: int) -> tuple[tuple[int, int, int], ...]:
    """RF-13: every combination of three of ``n`` joints, in lexicographic order."""

    return tuple(itertools.combinations(range(1, n + 1), 3))


def position(combination, n: int) -> int:
    """Where ``combination`` (sorted) is in :func:`all_combinations`, from 1: «combination k of N»."""

    chosen = tuple(sorted(combination))
    # the rank of a combination in lexicographic order, without listing them all
    rank, previous = 0, 0
    for place, number in enumerate(chosen):
        for skipped in range(previous + 1, number):
            rank += math.comb(n - skipped, 2 - place)
        previous = number
    return rank + 1


def stepped(combination, n: int, step: int) -> tuple[int, int, int]:
    """RF-13: the combination ``step`` places after (or before, ``step`` < 0) ``combination`` sorted, round
    the end. With a single combination (three joints) it is ``combination`` as it is: there is no other,
    and its roles stay."""

    total = count(n)
    if total <= 1:
        return tuple(combination)
    rank = (position(combination, n) - 1 + step) % total
    return all_combinations(n)[rank]


def parallel_pairs(joints) -> list[Said]:
    """RF-29: «Joints 2 and 5 are parallel: they form no wedge» for each pair of joints of the combination
    of ``joints`` (a :class:`~ogr_infrablock.core.joints.model.Joints`) that are parallel for OGR-CoreBlock:
    ``intersection_line`` finds no line (``PARALLEL``, within 1e-4°, spec 002). The pairs go in the order of
    the roles; the numbers are those of the joints."""

    numbers = joints.combination
    chosen = joints.chosen()
    normals = plane_normal([j.dip for j in chosen], [j.dip_direction for j in chosen]).vector
    pairs = list(itertools.combinations(range(3), 2))
    found = intersection_line(np.array([normals[a] for a, _ in pairs]), np.array([normals[b] for _, b in pairs]))
    return [say("joints.parallel", first=numbers[a], second=numbers[b])
            for (a, b), code in zip(pairs, found.code) if int(code) == Code.PARALLEL]
