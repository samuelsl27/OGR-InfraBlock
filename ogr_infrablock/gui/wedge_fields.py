# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data of a wedge the window can show, and how each is written (spec 005, RF-10, RF-11, RF-16, RF-22; plan,
«Panel acoplable … y ventana “Wedge Information”»).

A field is a datum of the result «wedges» (``WedgeSet.data``), with its English name (a text of the interface)
and its quantity, so that its value is written in the units of the project with its unit (B12). The panel of
the wedges and the window «Wedge Information» show the same fields, those the user chose in «Filter Wedge
Info...», a preference of the user (decision 9 of the spec).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.wedges import mode_words
from ogr_infrablock.gui.joint_values import orientation_text


@dataclass(frozen=True)
class Field:
    """``key`` of the datum; ``text``, its English name; ``quantity`` of OGR-CoreBlock 012 (None: a number
    without unit, or words); ``per_joint``: one value for each of the three joints."""

    key: str
    text: str
    quantity: str | None = None
    per_joint: bool = False


#: RF-10, RF-11: in the order of the information of the reference program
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
    Field("apex_angle", "Apex Angle", "angle"),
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


def is_scaled(wedge: dict) -> bool:
    """Spec 010, RF-8: the wedge is smaller than the largest (a result written before spec 010 is not)."""

    return float(wedge.get("scale_factor", 1.0)) < 1.0


def wedge_number(wedge: dict) -> str:
    """«8», or «8s» for a scaled wedge (spec 010, RF-8, as the reference program marks it)."""

    return f"{wedge['number']}s" if is_scaled(wedge) else str(wedge["number"])


def wedge_title(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """«Roof [8]»: its name, translated, and its number (spec 003, RF-9 to RF-11); «Roof [8s]» when it is scaled
    (spec 010, RF-8)."""

    return f"{words(wedge['name'])} [{wedge_number(wedge)}]"


#: spec 010, RF-8: what scaled a wedge (English texts of the interface; {joint} its number, {orientation} «70/036»)
SCALED_BY_TEXTS = {"trace_length": "Trace length of J{joint} {orientation}",
                   "persistence": "Persistence of J{joint} {orientation}", "volume": "Volume", "weight": "Weight",
                   "exposed_area": "Excavation face area", "apex_height": "Apex height",
                   "z_length": "Out-of-plane length", "tunnel_length": "Tunnel length", "none": "Not scaled"}


def scaled_by_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """Spec 010, RF-8: «Trace length of J3 47/264», «Volume»…, or «Not scaled»."""

    by = wedge.get("scaled_by")
    if not by:
        return words(SCALED_BY_TEXTS["none"])
    joint = by.get("joint")
    orientation = ""
    if joint is not None:
        face = next((j for j in wedge["joints"] if j["number"] == joint), None)
        orientation = orientation_text(face["dip"], face["dip_direction"]) if face else ""
    return words(SCALED_BY_TEXTS[by["parameter"]]).format(joint=joint, orientation=orientation).strip()


def fs_text(value: float, words: Callable[[str], str] = tr) -> str:
    """RF-16: «Stable» for an infinitely stable wedge, never a large number; «—» for one that is not valid."""

    if math.isinf(value):
        return words("Stable")
    if math.isnan(value):
        return "—"
    return f"{value:.3f}"


def value_text(wedge: dict, item: Field, units: str, joint: int | None = None,
               words: Callable[[str], str] = tr) -> str:
    """The value of ``item`` for ``wedge`` (of joint ``joint``, 0 to 2, for a field per joint), in ``units``
    with its unit; «—» where there is none."""

    if item.per_joint:
        value = wedge["joints"][joint][item.key]
        return "—" if value is None or math.isnan(value) else unit_systems.write(value, item.quantity, units)
    key = item.key
    if key == "fs":
        return fs_text(wedge["fs"], words)
    if key == "mode":
        return mode_words(wedge["mode"], wedge["sliding_joints"], words)
    if key == "code":
        return wedge["code"]
    if key == "scale_factor":
        return f"{float(wedge.get('scale_factor', 1.0)):.4f}"
    if key == "scaled_by":
        return scaled_by_text(wedge, words)
    if key == "sliding_orientations":
        faces = [j for j in wedge["joints"] if j["number"] in wedge["sliding_joints"]]
        return ", ".join(f"J{j['number']} {orientation_text(j['dip'], j['dip_direction'])}" for j in faces) or "—"
    if key == "direction":
        direction = wedge["direction"]
        return "—" if direction is None else ", ".join(f"{v:.2f}" for v in direction)
    if key == "trend_plunge":
        if wedge["trend"] is None:
            return "—"
        return f"{wedge['trend']:06.2f}/{wedge['plunge']:05.2f}"
    value = wedge[key]
    if key == "required_pressure" and math.isnan(value) and wedge["valid"]:
        return words("Unreachable")
    if value is None or math.isnan(value):
        return "—"
    return unit_systems.write(value, item.quantity, units)


#: spec 006, RF-21: what each origin of a cut is called (``truncation.SOURCES``), English texts of the interface
CUT_TEXTS: dict[str, str] = {
    "ground_surface": "the ground surface",
    "truncation_surface": "the truncation surface",
    "near_end_plane": "the near end truncation plane",
    "far_end_plane": "the far end truncation plane",
    "ground_plane": "the ground plane at the roof end",
}


def truncated_text(wedge: dict, words: Callable[[str], str] = tr) -> str:
    """RF-21: what truncates ``wedge`` («the ground surface, …»), or "" when nothing does (a result written
    before spec 006 has no such datum)."""

    return ", ".join(words(CUT_TEXTS[source]) for source in wedge.get("truncated_by", ()) if source in CUT_TEXTS)


#: spec 008, RF-17, RF-18: what a wedge says of the field stress (English texts of the interface)
STRESS_TEXTS = {"end": "No field stress: end wedge",
                "both": "Field stress: FS {with_stress} with it, {without} without it",
                "cell_end": "Not applied: end wedge",
                "cell_both": "FS {with_stress} with it, {without} without it"}


def stress_text(wedge: dict, data: dict | None, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """Spec 008, RF-17, RF-18: the factors of safety of ``wedge`` with and without the field stress, or that it has
    none (an end wedge), when the field stress of the result ``data`` acts; "" otherwise (a result written before
    spec 008 has no such data). ``cell``: in a row «Field Stress» of a table, which already says what it is."""

    if not data or not (data.get("stress") or {}).get("acts") or not wedge.get("valid"):
        return ""
    if wedge.get("fs_with_stress") is None:
        return words(STRESS_TEXTS["cell_end" if cell else "end"])
    return words(STRESS_TEXTS["cell_both" if cell else "both"]).format(
        with_stress=fs_text(wedge["fs_with_stress"], words), without=fs_text(wedge["fs_without_stress"], words))


#: spec 009, RF-26: what a wedge says of its support (English texts of the interface)
SUPPORT_TEXTS = {"line": "Support: FS {with_support} with it, {without} without it",
                 "cell": "FS {with_support} with it, {without} without it"}


def support_text(wedge: dict, words: Callable[[str], str] = tr, cell: bool = False) -> str:
    """Spec 009, RF-26 (B11): the factors of safety of ``wedge`` with and without its support, when some support
    acts on it; "" otherwise (a result written before spec 009 has no such data)."""

    if not wedge.get("supported") or not wedge.get("valid") or wedge.get("fs_unsupported") is None:
        return ""
    return words(SUPPORT_TEXTS["cell" if cell else "line"]).format(
        with_support=fs_text(wedge["fs"], words), without=fs_text(wedge["fs_unsupported"], words))


def rows_of(fields: tuple[Field, ...], numbers=(1, 2, 3),
            words: Callable[[str], str] = tr) -> list[tuple[str, Field, int | None]]:
    """The rows of the table of the wedges: a field, or a field and each joint of the combination, whose
    ``numbers`` are given («Joint Area — J1»)."""

    rows = []
    for item in fields:
        if item.per_joint:
            rows += [(f"{words(item.text)} — J{numbers[k]}", item, k) for k in range(3)]
        else:
            rows.append((words(item.text), item, None))
    return rows
