# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The name of a wedge by its position (spec 003, RF-9 to RF-11), as the help of the reference program
defines it («Wedge Naming»); spec 005 gives each of its wedges its name.

A perimeter wedge is named by the direction, in the plane of the section, from the centroid of the
section to that of the wedge: with a plunge below 70°, by the sector of 60° it falls in, measured
clockwise from the Y axis of the section; with a plunge of 70° or more, by the compass point of its
horizontal direction in the global axes (eight sectors of 45°). A direction on a boundary goes to the
sector that starts there. The end wedges are «Near End» [9], on the side +Z (towards the viewer, who
faces the section), and «Far End» [10]; with a plunge of 70° or more, «Roof» [9] and «Bottom» [10].

The names are English texts of the interface: the window translates them.
"""

from __future__ import annotations

import math
from typing import Sequence

from ogr_infrablock.core.excavation.frame import axes

#: RF-9, RF-10, RF-11: from this plunge (degrees) the excavation is named as nearly vertical
NEARLY_VERTICAL = 70.0
#: RF-9: (name, angle where the sector starts), clockwise from Y, sectors of 60°
SECTORS: tuple[tuple[str, float], ...] = (
    ("Roof", 330.0), ("Upper Right", 30.0), ("Lower Right", 90.0), ("Floor", 150.0), ("Lower Left", 210.0),
    ("Upper Left", 270.0),
)
#: RF-10: the eight compass points, sectors of 45° centred on each, from North clockwise
COMPASS: tuple[str, ...] = ("North", "North East", "East", "South East", "South", "South West", "West",
                            "North West")
#: RF-11: the names of the end wedges, (near [9], far [10]), below and from 70° of plunge
END_NAMES = {False: ("Near End", "Far End"), True: ("Roof", "Bottom")}
#: an angle is rounded to this many decimals of a degree before it is classified: a direction built at
#: exactly 30° must fall on the boundary, not 4e-15° before it
DECIMALS = 9


def _classified(angle: float) -> float:
    return round(angle % 360.0, DECIMALS) % 360.0


def _sector(angle: float) -> str:
    return SECTORS[int(((_classified(angle) - SECTORS[0][1]) % 360.0) // 60.0)][0]


def _compass(azimuth: float) -> str:
    return COMPASS[int(((_classified(azimuth) + 22.5) % 360.0) // 45.0)]


def perimeter_name(direction: Sequence[float], trend: float, plunge: float) -> str:
    """The name of a perimeter wedge (RF-9, RF-10). ``direction``: (dx, dy) in the axes of the
    section, from the centroid of the section to that of the wedge (any length; a null one is taken as
    +Y); ``trend`` and ``plunge`` of the axis the calculation uses, in degrees."""

    dx, dy = float(direction[0]), float(direction[1])
    if dx == 0.0 and dy == 0.0:
        dx, dy = 0.0, 1.0
    if plunge < NEARLY_VERTICAL:
        return _sector(math.degrees(math.atan2(dx, dy)))
    x, y, _ = axes(trend, plunge)
    east, north = dx * x[0] + dy * y[0], dx * x[1] + dy * y[1]
    return _compass(math.degrees(math.atan2(east, north)))


def end_name(end: str, plunge: float) -> tuple[str, int]:
    """The name and the number of an end wedge (RF-11): ``end`` is ``"near"`` (+Z) or ``"far"``."""

    near, far = END_NAMES[plunge >= NEARLY_VERTICAL]
    return (near, 9) if end == "near" else (far, 10)


#: every name this module gives (the test of texts reads them: they are keys of tr())
NAMES: tuple[str, ...] = tuple(name for name, _ in SECTORS) + COMPASS + END_NAMES[False] + END_NAMES[True][1:]
