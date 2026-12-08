# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The axes of the excavation and the points of the section in the global axes (spec 003, RF-2, RF-3,
RF-8; plan, «Los ejes son los de OGR-CoreBlock»).

The local axes are those of OGR-CoreBlock (spec 002, RF-18, ``orientation.local_axes``), written in the
global axes x East, y North, z up: X = (cos t, −sin t, 0), to the right of whoever looks towards the
trend; Y = (sin p·sin t, sin p·cos t, cos p), up with plunge 0 and towards the trend in a ramp or a
shaft; Z = (−cos p·sin t, −cos p·cos t, sin p), along the axis towards the viewer who looks at the
section. Right-handed: the theory manual of the reference program (§7) gives x East, y up, z South for
a tunnel of trend North.

The section lies in the plane z = 0 and its origin is the global origin (RF-3): a local point (x, y, z)
is x·X + y·Y + z·Z.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
from ogr_coreblock.orientation import local_axes, points_to_global

from ogr_infrablock.core.excavation.model import axis_of


def axes(trend: float, plunge: float) -> np.ndarray:
    """The local axes X, Y, Z as the rows of a (3, 3) array, for an axis of ``trend`` and ``plunge``
    in degrees (RF-2)."""

    return local_axes(float(trend), float(plunge)).axes[0]


def project_axes(project) -> np.ndarray:
    """The axes of a project: those of the axis the calculation uses, plunge 90° in a shaft (RF-8)."""

    return axes(*axis_of(project))


def to_global(frame: np.ndarray, points: Sequence[Sequence[float]]) -> np.ndarray:
    """Local points (x, y) of the section or (x, y, z) to the global axes, (N, 3), in metres (RF-3)."""

    local = np.zeros((len(points), 3))
    for row, point in enumerate(points):
        local[row, :len(point)] = point
    return points_to_global(np.broadcast_to(frame, (len(points), 3, 3)), np.zeros(3), local).point
