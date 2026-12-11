# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The spot bolts moved by their handles in the 3D view (spec 011, change of 2026-12-11, RF-13; decision 42). No Qt.

A spot bolt (spec 009) is drawn from its model: a bolt of the perimeter at the point of the perimeter nearest its
point, at its offset z, in its direction; a bolt of an end at its point, on the face of its end drawn (decision 10).
Its head handle translates it: the help of the reference program, «the entire bolt will be translated (ie. the length
and orientation of the bolt will not change, only the installation point on the surface of the excavation will
change)»; its end handle turns and stretches it («to change the orientation and / or length of the bolt»).

What the bolt becomes is given as the fields of ``support_edit`` (spec 009, RF-28) that change: the head gives the
point (the nearest of the perimeter, as ``spot_position`` does) and the offset, or the point inside the section of an
end bolt; the end gives the direction as a local trend and plunge (decision 6 of spec 009, the mirror in Z of the far
end undone) and the length. A translation keeps every orientation but «normal», which would turn on another segment
of the perimeter: it becomes the trend and plunge of the direction drawn.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ogr_infrablock.core.messages import Said, say

#: the kinds of item of the support that are spot bolts (spec 009)
SPOT_KINDS = ("spot_bolts", "end_spot_bolts")
#: the least length of a bolt moved by its end, in metres: below it the end is at the head
LEAST_LENGTH = 1e-6


@dataclass(frozen=True)
class SpotSegment:
    """A spot bolt drawn: its ``kind`` (``spot_bolts`` or ``end_spot_bolts``), its ``index`` in that kind, its
    ``property`` and its ``head`` and ``end`` (3,) in the global axes."""

    kind: str
    index: int
    property: str
    head: np.ndarray
    end: np.ndarray


def spot_segments(project, scene) -> list[SpotSegment]:
    """Every spot bolt of ``project`` where ``scene`` (its :class:`~ogr_infrablock.core.views.scene.Scene3D`) draws it,
    with its nominal length, whether it acts on a wedge or not."""

    from ogr_infrablock.core.support import layout

    section = project.section("section")
    if section is None:
        return []
    support = project.section("support")
    frame = np.asarray(scene.frame, dtype=float)
    contour = layout.Contour(section.vertices)
    out = []
    for index, bolt in enumerate(support.spot_bolts):
        p = layout.spot_position(contour, bolt)
        head = np.array([p.xy[0], p.xy[1], bolt.offset])
        end = head + bolt.length * np.asarray(p.direction, dtype=float)
        out.append(SpotSegment("spot_bolts", index, bolt.property, head @ frame, end @ frame))
    for index, bolt in enumerate(support.end_spot_bolts):
        head = np.array([bolt.point[0], bolt.point[1], 0.0])
        end = head + bolt.length * layout.end_direction(bolt.orientation, bolt.end)
        shift = scene.end_shift(bolt.end)
        out.append(SpotSegment("end_spot_bolts", index, bolt.property, head @ frame + shift, end @ frame + shift))
    return out


def moved_spot_bolt(project, scene, kind: str, index: int, head, end, translated: bool) -> dict | Said:
    """The fields of spot bolt ``index`` of ``kind`` that change when it is drawn from ``head`` to ``end`` (global);
    ``translated``: moved by its head handle (its direction and length kept), else by its end handle. A
    :class:`Said` says why it cannot be: the head of an end bolt out of the section, the end at the head."""

    from ogr_infrablock.core.support import layout

    support = project.section("support")
    bolt = support.items(kind)[index]
    frame = np.asarray(scene.frame, dtype=float)
    head_local = frame @ np.asarray(head, dtype=float)
    end_local = frame @ np.asarray(end, dtype=float)
    section = project.section("section")
    contour = layout.Contour(section.vertices)
    changes: dict = {}
    if kind == "spot_bolts":
        xy, _ = contour.at(contour.project(head_local[:2]))
        changes["point"] = [float(xy[0]), float(xy[1])]
        changes["offset"] = float(head_local[2])
    else:
        xy = head_local[:2]
        if not layout.inside_section(section.vertices, xy[None], contour.tol)[0]:
            return say("spot.outside")
        changes["point"] = [float(xy[0]), float(xy[1])]
    if translated:
        if kind == "spot_bolts" and bolt.orientation.kind == "normal":
            direction = (end_local - head_local) / np.linalg.norm(end_local - head_local)
            trend, plunge = layout.local_trend_plunge(direction)
            changes["orientation"] = {"kind": "trend_plunge", "trend": trend, "plunge": plunge}
            changes["out_of_plane_angle"] = 0.0
        return changes
    step = end_local - head_local
    length = float(np.linalg.norm(step))
    if length < LEAST_LENGTH:
        return say("spot.no_length")
    direction = step / length
    if kind == "end_spot_bolts" and bolt.end == "far":
        direction = direction * np.array([1.0, 1.0, -1.0])  # end_direction mirrors the far end in Z
    trend, plunge = layout.local_trend_plunge(direction)
    changes["orientation"] = {"kind": "trend_plunge", "trend": trend, "plunge": plunge}
    if kind == "spot_bolts":
        changes["out_of_plane_angle"] = 0.0
    changes["length"] = length
    return changes


__all__ = ["SPOT_KINDS", "SpotSegment", "spot_segments", "moved_spot_bolt"]
