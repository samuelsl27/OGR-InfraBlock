# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data of a wedge the program can show or write (spec 005, RF-10, RF-11, RF-22; spec 014, RF-4, RF-10; plan
of spec 014, «Los campos de cuña bajan al núcleo»).

A field is a datum of the result «wedges» (``WedgeSet.data``) with its English name (a text of the interface) and its
quantity of OGR-CoreBlock 012, so that the API and the window write its value in the units of the project with its
unit (B12). Here only what a field is; how a value is written is the API's (``api/report/fields.py``). The part
``report`` of spec 014 checks the fields it keeps against :data:`FIELD_KEYS`.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    """``key`` of the datum; ``text``, its English name; ``quantity`` of OGR-CoreBlock 012 (None: a number
    without unit, or words); ``per_joint``: one value for each of the three joints; ``tip``, what its name does not
    say, for the tip of the window (spec 005, decision 24)."""

    key: str
    text: str
    quantity: str | None = None
    per_joint: bool = False
    tip: str = ""


#: spec 005, decision 25 (R01-37): the definition of RF-12
APEX_ANGLE_TIP = ("The smallest angle between the line of intersection of two joints and the third joint, or 180° minus "
                  "it when the line leans away from the next edge of the wedge. Two wedges of the same three joints may "
                  "have different ones")

#: spec 005, RF-10, RF-11: in the order of the information of the reference program
FIELDS: tuple[Field, ...] = (
    Field("fs", "Factor of Safety"),
    Field("volume", "Wedge Volume", "volume"),
    Field("weight", "Wedge Weight", "force"),
    Field("z_length", "Wedge z-Length", "length"),
    Field("exposed_area", "Excavation Face Area", "area"),
    Field("required_pressure", "Required Support Pressure", "stress"),
    Field("resisting_force", "Resisting Force", "force"),
    Field("driving_force", "Driving Force", "force"),
    Field("shear_force", "Shear Force", "force"),
    Field("apex_height", "Apex Height", "length"),
    Field("apex_angle", "Apex Angle", "angle", tip=APEX_ANGLE_TIP),
    # spec 010, RF-8: after the apex angle, as the information of the reference program
    Field("scale_factor", "Scaling Parameter"),
    Field("scaled_by", "Scaled By"),
    Field("mode", "Failure Mode"),
    Field("sliding_orientations", "Sliding Joint Orientations"),
    Field("direction", "Sliding Direction (East, North, Up)"),
    Field("trend_plunge", "Sliding Direction (Trend, Plunge)"),
    Field("code", "Joint Code"),
    Field("area", "Joint Area", "area", True),
    Field("persistence", "Joint Persistence", "length", True),
    Field("trace", "Joint Trace Length", "length", True),
    Field("normal_force", "Joint Normal Force", "force", True),
    Field("water_force", "Joint Water Force", "force", True),
    Field("shear_strength", "Joint Shear Strength", "force", True),
)
#: spec 005, decision 27 (R01-24): what the value of a field is with a design standard: characteristic, multiplied in the
#: calculation by the factor of the ``weight`` or of the ``water`` (``excavation.calculation.shown_factors``), from the
#: ``design`` values, or with something of its own to say
DESIGN_VALUES: dict[str, str] = {
    "weight": "weight", "water_force": "water", "required_pressure": "pressure", "resisting_force": "design",
    "driving_force": "design", "shear_force": "design", "shear_strength": "design", "normal_force": "normal"}
FIELD_KEYS: tuple[str, ...] = tuple(f.key for f in FIELDS)
#: what the panel and the table show until the user chooses (the information of the reference program shows
#: the factor of safety and the weight; the required pressure and the mode are what a designer looks at next)
DEFAULT_FIELDS: tuple[str, ...] = ("fs", "weight", "required_pressure", "mode")


def field(key: str) -> Field:
    return next(f for f in FIELDS if f.key == key)


def chosen(keys) -> tuple[Field, ...]:
    """The fields of ``keys`` that exist, in the order of :data:`FIELDS` (a preference written by another
    version may name fields this one does not have: they are left out, not trusted)."""

    wanted = {str(k) for k in keys or ()}
    return tuple(f for f in FIELDS if f.key in wanted)
