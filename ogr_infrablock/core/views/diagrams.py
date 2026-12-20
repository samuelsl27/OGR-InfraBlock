# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The force diagrams of the bolts and where they cross the wedges, as the 3D views draw them (spec 011, decision 60:
R01-08 of the Revision 01, RF-3). No Qt here.

The help of the reference program, «Bolt Force Diagrams»: the diagram is «the available tensile force which a bolt can
apply to a wedge, at any point along the length of the bolt», «displayed directly on the bolts in the model», each mode
of failure in its colour; «If the bolt failure mode is Shear … a constant (shear) support force for the length of the
bolt». The capacity at a distance x from the head is OGR-CoreBlock's (spec 008, RF-8, ``force_diagram``: a joint at x
leaves x inside the wedge and L − x anchored), with the design properties of the standard the equilibrium uses
(``support_context``, spec 009, decision 24).

How it is drawn has no source [SIN FUENTE]: the diagram rises from the bolt square to it, in the plane of the bolt and
the axis of the tunnel (in that of the local X when the bolt runs along the axis), as high as its capacity, the largest
capacity of the bolts drawn a fifth of the longest bolt; a line from the head and one from the end close it, as the
figures of the help. A bolt that acts with the mode «compression» keeps its diagram, all in the colour of that mode
(the help gives the colour, not the drawing). Where a bolt that acts leaves its wedge (its head plus its length inside,
along it) a small cross of three strokes along the local axes marks the «bolt-joint intersection», 4 % of the bolt
long.

Lengths in metres, forces in kN, points in the global axes x East, y North, z up.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ogr_coreblock.support import force_diagram

from ogr_infrablock.core.wedges.support import FAILURE_KEYS, support_context

#: the points along a bolt where its diagram is evaluated
SAMPLES = 41
#: the largest capacity drawn is this fraction of the longest bolt drawn [SIN FUENTE]
HEIGHT = 0.2
#: the arms of the cross of an intersection, as a fraction of the length of its bolt [SIN FUENTE]
CROSS = 0.04
#: the last point of a diagram is this fraction short of the end of the bolt: at the end the anchorage is nil and every
#: capacity is 0, which is not a point of the diagram of the help (a mechanically anchored bolt: «a horizontal line»)
END_BACK = 1e-6


@dataclass(frozen=True)
class Diagram:
    """The diagram of one bolt: ``base`` (K, 3), the points of the bolt where it is evaluated; ``points`` (K, 3), the
    diagram over them; ``capacity`` (K,) in kN; ``modes`` (K − 1,), the mode of failure of each stretch (the keys of
    the result «bolts»)."""

    bolt: object
    base: np.ndarray
    points: np.ndarray
    capacity: np.ndarray
    modes: tuple

    def segments(self) -> tuple[np.ndarray, np.ndarray, tuple]:
        """(starts, ends, modes) of its strokes: the line from the head up to the diagram, the diagram, and the line
        from it down to the end."""

        starts = np.vstack([self.base[:1], self.points[:-1], self.points[-1:]])
        ends = np.vstack([self.points[:1], self.points[1:], self.base[-1:]])
        modes = (self.modes[0],) + tuple(self.modes) + (self.modes[-1],)
        return starts, ends, modes


def square_to(direction, frame: np.ndarray) -> np.ndarray:
    """The unit direction square to ``direction`` in the plane it makes with the axis of the tunnel (the local Z), or
    with the local X when it runs along the axis [SIN FUENTE]."""

    b = np.asarray(direction, dtype=float)
    b = b / np.linalg.norm(b)
    frame = np.asarray(frame, dtype=float)
    for axis in (frame[2], frame[0]):
        u = axis - float(axis @ b) * b
        size = float(np.linalg.norm(u))
        if size > 1e-6:
            return u / size
    return frame[1] - float(frame[1] @ b) * b


def _capacities(context, key: str, length: float, distances: np.ndarray):
    """The capacity (kN) and the mode of failure along a bolt of property ``key`` and ``length`` (OGR-CoreBlock)."""

    kind, params, table, _method, _shear = context.bolts[key]
    got = force_diagram(np.array([kind]), np.asarray(params, dtype=float)[None], np.array([length]),
                        distances[None], np.asarray(table, dtype=float)[None])
    return np.nan_to_num(np.asarray(got.capacity, dtype=float)[0]), np.asarray(got.failure)[0]


def bolt_diagrams(project, bolts, frame: np.ndarray, samples: int = SAMPLES) -> list[Diagram]:
    """Decision 60 (R01-08, RF-3): the diagram of each of ``bolts`` (``BoltSegment`` of the scene, where they are
    drawn) of ``project``; none for a bolt of a property it does not have."""

    context = support_context(project)
    if context is None or not bolts:
        return []
    raw = []
    for bolt in bolts:
        start, stop = np.asarray(bolt.start, dtype=float), np.asarray(bolt.stop, dtype=float)
        length = float(np.linalg.norm(stop - start))
        if length <= 0.0 or bolt.property not in context.bolts:
            continue
        t = np.linspace(0.0, 1.0 - END_BACK, samples)
        middle = 0.5 * (t[:-1] + t[1:])
        if bolt.wedge is not None and bolt.failure == "shear":
            # the help: «a constant (shear) support force for the length of the bolt»
            force = float(bolt.force or 0.0)
            capacity, modes = np.full(samples, force), ("shear",) * (samples - 1)
        else:
            capacity, _ = _capacities(context, bolt.property, length, t * length)
            _, failure = _capacities(context, bolt.property, length, middle * length)
            modes = tuple(FAILURE_KEYS.get(int(f), "none") for f in failure)
            if bolt.wedge is not None and bolt.failure == "compression":
                modes = ("compression",) * (samples - 1)
        base = start + t[:, None] * (stop - start)
        raw.append((bolt, base, capacity, modes, (stop - start) / length, length))
    if not raw:
        return []
    largest = max(float(capacity.max()) for _, _, capacity, _, _, _ in raw)
    longest = max(length for *_, length in raw)
    scale = HEIGHT * longest / largest if largest > 0.0 else 0.0
    out = []
    for bolt, base, capacity, modes, direction, _ in raw:
        up = square_to(direction, frame)
        out.append(Diagram(bolt, base, base + (scale * capacity)[:, None] * up, capacity, modes))
    return out


def intersection_marks(bolts, frame: np.ndarray) -> list[tuple]:
    """Decision 60 (R01-08, RF-3): for each of ``bolts`` that acts, where it leaves its wedge (its head plus its length
    inside, along it) and the cross that marks it: (bolt, point, starts (3, 3), ends (3, 3))."""

    frame = np.asarray(frame, dtype=float)
    out = []
    for bolt in bolts:
        if bolt.wedge is None or bolt.inside is None:
            continue
        start, stop = np.asarray(bolt.start, dtype=float), np.asarray(bolt.stop, dtype=float)
        length = float(np.linalg.norm(stop - start))
        if length <= 0.0:
            continue
        point = start + (stop - start) * (float(bolt.inside) / length)
        arm = 0.5 * CROSS * length
        out.append((bolt, point, point - arm * frame, point + arm * frame))
    return out


__all__ = ["CROSS", "Diagram", "HEIGHT", "SAMPLES", "bolt_diagrams", "intersection_marks", "square_to"]
