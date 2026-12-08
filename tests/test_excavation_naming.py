# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-9 to RF-11: the name of a wedge by its position.

Validated against the table of sectors of the help of the reference program («Wedge Naming»: Upper
Right 30–90, Lower Right 90–150, Floor 150–210, Lower Left 210–270, Upper Left 270–330, Roof 330–30,
clockwise from the Y axis of the section; North, North West… with a plunge of 70° to 90°; Near End
and Far End, or Roof and the bottom, for the end wedges). A direction on a boundary goes to the sector
that starts there."""

from __future__ import annotations

import math

from ogr_infrablock.core.excavation.naming import COMPASS, SECTORS, end_name, perimeter_name


def _towards(angle: float) -> tuple[float, float]:
    """The direction in the plane of the section at ``angle`` degrees clockwise from Y."""

    return math.sin(math.radians(angle)), math.cos(math.radians(angle))


def test_each_sector_of_the_help_and_its_boundaries():
    table = {0: "Roof", 29.9: "Roof", 30: "Upper Right", 89.99: "Upper Right", 90: "Lower Right", 150: "Floor",
             180: "Floor", 210: "Lower Left", 270: "Upper Left", 329.99: "Upper Left", 330: "Roof", 359: "Roof"}
    for angle, name in table.items():
        assert perimeter_name(_towards(angle), 45.0, 0.0) == name, angle
    assert perimeter_name((2.0, 0.0), 0.0, 69.999) == "Lower Right"  # the size of the direction does not count
    assert {name for name, _ in SECTORS} == set(table.values())


def test_with_a_plunge_of_70_or_more_the_name_is_the_compass_point_of_the_horizontal_direction():
    # a shaft of trend 0: Y is North and X is East
    for angle, name in ((0, "North"), (22.5, "North East"), (90, "East"), (135, "South East"), (180, "South"),
                        (225, "South West"), (270, "West"), (315, "North West"), (337.5, "North"),
                        (337.4, "North West")):
        assert perimeter_name(_towards(angle), 0.0, 90.0) == name, angle
    # trend 30: the compass point of the direction is the angle from Y plus 30°
    assert perimeter_name(_towards(0.0), 30.0, 90.0) == "North East"
    assert perimeter_name(_towards(150.0), 30.0, 90.0) == "South"
    # plunge exactly 70 is «nearly vertical»: Y leans towards the trend and keeps its horizontal part
    assert perimeter_name(_towards(0.0), 270.0, 70.0) == "West"
    assert perimeter_name(_towards(90.0), 270.0, 70.0) == "North"
    assert len(COMPASS) == 8


def test_a_null_direction_is_taken_as_y():
    assert perimeter_name((0.0, 0.0), 120.0, 10.0) == "Roof"
    assert perimeter_name((0.0, 0.0), 100.0, 80.0) == "East"


def test_the_end_wedges_are_9_near_and_10_far_or_the_roof_and_the_bottom():
    assert end_name("near", 0.0) == ("Near End", 9) and end_name("far", 69.0) == ("Far End", 10)
    assert end_name("near", 70.0) == ("Roof", 9) and end_name("far", 90.0) == ("Bottom", 10)
