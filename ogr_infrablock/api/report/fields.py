# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""How each datum of a wedge is written (spec 005, RF-10, RF-11, RF-16; spec 010, RF-8; spec 014, decision 3; plan of
spec 014, «El formato de un valor pasa a la API»).

The panel of the wedges, the window «Wedge Information», the data tips, the report and the exports write a value
with these functions, so the same wedge reads the same everywhere. ``tr`` translates the words (English by default:
the API; the window passes its own). Values in the units of the project with their unit (B12), or without it
(:func:`number_text`) where the unit is in a header.
"""

from __future__ import annotations

import math
from typing import Callable

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.wedges import mode_words
from ogr_infrablock.core.excavation.calculation import shown_factors
from ogr_infrablock.core.joints.calculation import BARTON_BANDIS_MAX_ANGLE
from ogr_infrablock.core.wedges.fields import (DEFAULT_FIELDS, DESIGN_VALUES, FIELD_KEYS, FIELDS, Field,  # noqa: F401
                                               chosen, field)

Words = Callable[[str], str]


def _same(text: str) -> str:
    return text


def orientation_text(dip: float, dip_direction: float) -> str:
    """«45/060»: the dip and the dip direction of three figures, as the reference program writes them; a
    decimal only when there is one."""

    def written(value: float, width: int) -> str:
        rounded = round(value, 1)
        if rounded == int(rounded):
            return f"{int(rounded):0{width}d}"
        return f"{rounded:0{width + 2}.1f}"

    return written(dip, 1) + "/" + written(dip_direction % 360.0, 3)


def is_scaled(wedge: dict) -> bool:
    """Spec 010, RF-8: the wedge is smaller than the largest (a result written before spec 010 is not)."""

    return float(wedge.get("scale_factor", 1.0)) < 1.0


def wedge_number(wedge: dict) -> str:
    """«8», or «8s» for a scaled wedge (spec 010, RF-8, as the reference program marks it)."""

    return f"{wedge['number']}s" if is_scaled(wedge) else str(wedge["number"])


def wedge_title(wedge: dict, tr: Words = _same) -> str:
    """«Roof [8]»: its name, translated, and its number (spec 003, RF-9 to RF-11); «Roof [8s]» when it is scaled
    (spec 010, RF-8)."""

    return f"{tr(wedge['name'])} [{wedge_number(wedge)}]"


#: spec 010, RF-8: what scaled a wedge (English texts of the interface; {joint} its number, {orientation} «70/036»)
SCALED_BY_TEXTS = {"trace_length": "Trace length of J{joint} {orientation}",
                   "persistence": "Persistence of J{joint} {orientation}", "volume": "Volume", "weight": "Weight",
                   "exposed_area": "Excavation face area", "apex_height": "Apex height",
                   "z_length": "Out-of-plane length", "tunnel_length": "Tunnel length", "none": "Not scaled"}


def scaled_by_text(wedge: dict, tr: Words = _same) -> str:
    """Spec 010, RF-8: «Trace length of J3 47/264», «Volume»…, or «Not scaled»."""

    by = wedge.get("scaled_by")
    if not by:
        return tr(SCALED_BY_TEXTS["none"])
    joint = by.get("joint")
    orientation = ""
    if joint is not None:
        face = next((j for j in wedge["joints"] if j["number"] == joint), None)
        orientation = orientation_text(face["dip"], face["dip_direction"]) if face else ""
    return tr(SCALED_BY_TEXTS[by["parameter"]]).format(joint=joint, orientation=orientation).strip()


def fs_text(value: float, tr: Words = _same) -> str:
    """RF-16: «Stable» for an infinitely stable wedge, never a large number; «—» for one that is not valid."""

    if math.isinf(value):
        return tr("Stable")
    if math.isnan(value):
        return "—"
    return f"{value:.3f}"


def _raw(wedge: dict, item: Field, joint: int | None):
    return wedge["joints"][joint][item.key] if item.per_joint else wedge[item.key]


def value_text(wedge: dict, item: Field, units: str, joint: int | None = None, tr: Words = _same) -> str:
    """The value of ``item`` for ``wedge`` (of joint ``joint``, 0 to 2, for a field per joint), in ``units``
    with its unit; «—» where there is none."""

    if item.per_joint:
        value = _raw(wedge, item, joint)
        return "—" if value is None or math.isnan(value) else unit_systems.write(value, item.quantity, units)
    key = item.key
    if key == "fs":
        return fs_text(wedge["fs"], tr)
    if key == "mode":
        return mode_words(wedge["mode"], wedge["sliding_joints"], tr)
    if key == "code":
        return wedge["code"]
    if key == "scale_factor":
        return f"{float(wedge.get('scale_factor', 1.0)):.4f}"
    if key == "scaled_by":
        return scaled_by_text(wedge, tr)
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
        return tr("Unreachable")
    if value is None or math.isnan(value):
        return "—"
    return unit_systems.write(value, item.quantity, units)


def number_text(wedge: dict, item: Field, units: str, joint: int | None = None, tr: Words = _same) -> str:
    """Spec 014, decision 3: :func:`value_text` without the unit (a cell of a CSV whose header has it); words and
    values without unit as :func:`value_text` writes them."""

    text = value_text(wedge, item, units, joint, tr)
    if item.quantity is None:
        return text
    unit = unit_systems.symbol(item.quantity, units)
    if unit and text.endswith(unit):
        text = text[: -len(unit)].rstrip()
    return text


def header_text(item: Field, units: str, joint_number: int | None = None, tr: Words = _same) -> str:
    """Spec 014, RF-10 (B12): the header of the column of a field, «Wedge Weight (kN)», «Joint Area — J2 (m²)»."""

    text = tr(item.text)
    if joint_number is not None:
        text = f"{text} — J{joint_number}"
    unit = unit_systems.symbol(item.quantity, units) if item.quantity else ""
    return f"{text} ({unit})" if unit else text


#: spec 006, RF-21: what each origin of a cut is called (``truncation.SOURCES``), English texts of the interface
CUT_TEXTS: dict[str, str] = {
    "ground_surface": "the ground surface",
    "truncation_surface": "the truncation surface",
    "near_end_plane": "the near end truncation plane",
    "far_end_plane": "the far end truncation plane",
    "ground_plane": "the ground plane at the roof end",
}


def truncated_text(wedge: dict, tr: Words = _same) -> str:
    """RF-21: what truncates ``wedge`` («the ground surface, …»), or "" when nothing does (a result written
    before spec 006 has no such datum)."""

    return ", ".join(tr(CUT_TEXTS[source]) for source in wedge.get("truncated_by", ()) if source in CUT_TEXTS)


#: spec 008, RF-17, RF-18: what a wedge says of the field stress (English texts of the interface)
STRESS_TEXTS = {"end": "No field stress: end wedge",
                "both": "Field stress: FS {with_stress} with it, {without} without it",
                "cell_end": "Not applied: end wedge",
                "cell_both": "FS {with_stress} with it, {without} without it"}


def stress_text(wedge: dict, data: dict | None, tr: Words = _same, cell: bool = False) -> str:
    """Spec 008, RF-17, RF-18: the factors of safety of ``wedge`` with and without the field stress, or that it has
    none (an end wedge), when the field stress of the result ``data`` acts; "" otherwise (a result written before
    spec 008 has no such data). ``cell``: in a row «Field Stress» of a table, which already says what it is."""

    if not data or not (data.get("stress") or {}).get("acts") or not wedge.get("valid"):
        return ""
    if wedge.get("fs_with_stress") is None:
        return tr(STRESS_TEXTS["cell_end" if cell else "end"])
    return tr(STRESS_TEXTS["cell_both" if cell else "both"]).format(
        with_stress=fs_text(wedge["fs_with_stress"], tr), without=fs_text(wedge["fs_without_stress"], tr))


#: spec 008, RF-25, RF-26 (decision 31): the part of the joints that opens with the field stress (English texts)
OPEN_TEXTS = {
    "line": "{percent} % of its joint area opens in tension: its factor of safety with field stress may be too high.",
    "line_design": "{percent} % of its joint area opens in tension: its factor of safety with field stress may be too "
                   "high. Design with the one without field stress, {fs}.",
    "cell": "{percent} %: FS may be too high",
    "cell_design": "{percent} %: FS may be too high; design with {fs}"}


def _open_warning(wedge: dict, tr: Words, kind: str) -> str:
    """The warning of RF-26 of ``wedge`` in the text ``kind`` («line», «cell»), "" when it has none."""

    if not wedge.get("open_joint_warning") or not wedge.get("valid"):
        return ""
    percent = f"{wedge['open_joint_area']:.0f}"
    if not wedge.get("lower_without_stress"):
        return tr(OPEN_TEXTS[kind]).format(percent=percent)
    return tr(OPEN_TEXTS[kind + "_design"]).format(percent=percent, fs=fs_text(wedge["fs_without_stress"], tr))


def open_warning_text(wedge: dict, tr: Words = _same) -> str:
    """Spec 008, RF-26 (decision 31, B11): that so much of the joints of ``wedge`` opens that its factor of safety with
    the field stress may be too high, and the one without it where it is lower; "" otherwise (a result written before
    the change has no such datum)."""

    return _open_warning(wedge, tr, "line")


def open_area_text(wedge: dict, tr: Words = _same) -> str:
    """Spec 008, RF-25: the part of the joints of ``wedge`` that opens, for a row of a table: «12 %», «< 1 %» for a little
    that is not 0, and the warning of RF-26 where it has it; "" without the datum."""

    area = wedge.get("open_joint_area")
    if area is None or not wedge.get("valid"):
        return ""
    little = area > 0.0 and round(area) == 0
    return _open_warning(wedge, tr, "cell") or ("< 1 %" if little else f"{area:.0f} %")


#: spec 009, RF-26: what a wedge says of its support (English texts of the interface)
SUPPORT_TEXTS = {"line": "Support: FS {with_support} with it, {without} without it",
                 "cell": "FS {with_support} with it, {without} without it"}


def support_text(wedge: dict, tr: Words = _same, cell: bool = False) -> str:
    """Spec 009, RF-26 (B11): the factors of safety of ``wedge`` with and without its support, when some support
    acts on it; "" otherwise (a result written before spec 009 has no such data)."""

    if not wedge.get("supported") or not wedge.get("valid") or wedge.get("fs_unsupported") is None:
        return ""
    return tr(SUPPORT_TEXTS["cell" if cell else "line"]).format(
        with_support=fs_text(wedge["fs"], tr), without=fs_text(wedge["fs_unsupported"], tr))


#: spec 005, change of 2026-12-17 (decision 12): the joints whose angle of Barton-Bandis was limited
LIMITED_TEXTS = {"line": "Barton-Bandis angle limited to {angle}° on {joints}",
                 "cell": "Limited to {angle}° on {joints}"}


def angle_limited_text(wedge: dict, tr: Words = _same, cell: bool = False) -> str:
    """Spec 005, change of 2026-12-17 (decision 12, B11): the joints of ``wedge`` whose angle of Barton-Bandis the
    limit cut («J1, J3»); "" when it cut none (and in a result written before the change, which has no such datum)."""

    joints = wedge.get("angle_limited") or ()
    if not joints or not wedge.get("valid"):
        return ""
    return tr(LIMITED_TEXTS["cell" if cell else "line"]).format(
        angle=f"{BARTON_BANDIS_MAX_ANGLE:g}", joints=", ".join(f"J{number}" for number in joints))


#: R01-06 (spec 005, decision 20; spec 010, decision 32): where else a wedge is as large (English texts of the interface;
#: {length} with its unit, {start} and {end} the centre of its face at the limits, «(x, y)»)
POSITION_TEXTS = {
    "line": "Position not unique: as large anywhere along {length}, its centre from {start} to {end}; given in the "
            "middle",
    "face": "Position not unique: the same volume, with another shape, along about {length} of its face, its centre "
            "from {start} to {end}; given nearest the middle of the face",
    "area": "Position not unique: as large anywhere in the face of the largest wedge, up to {length} from here; given "
            "at its centre",
    "bolts": "Its factor of safety depends on where it is: a spot bolt reaches it in that range",
    "cell_line": "Not unique: along {length}",
    "cell_face": "Not unique: along about {length} of its face",
    "cell_area": "Not unique: up to {length} away",
    "cell_bolts": "{text}; its FS depends on it (spot bolt)",
}


def position_text(wedge: dict, units: str, tr: Words = _same, cell: bool = False) -> str:
    """R01-06, RF-2 (spec 005, decision 20, B11): that the place of ``wedge`` is not unique and between which limits it
    may be, in ``units``; with ``cell``, short, and with RF-3 (a spot bolt reaches it in that range) in it. "" when its
    place is unique (and in a result written before the change, which has no such datum)."""

    room = wedge.get("position_range")
    if not room or not wedge.get("valid"):
        return ""
    length = unit_systems.write(float(room["length"]), "length", units)
    if cell:
        text = tr(POSITION_TEXTS["cell_" + room["kind"]]).format(length=length)
        return tr(POSITION_TEXTS["cell_bolts"]).format(text=text) if wedge.get("position_bolts") else text
    points = [f"({unit_systems.number(float(x), 'length', units)}, {unit_systems.number(float(y), 'length', units)})"
              for x, y in room["points"]]
    return tr(POSITION_TEXTS[room["kind"]]).format(length=length, start=points[0], end=points[-1])


def position_bolts_text(wedge: dict, tr: Words = _same) -> str:
    """R01-06, RF-3 (B11): that the factor of safety of ``wedge`` depends on where it is, a spot bolt reaching it
    somewhere in its range; "" otherwise."""

    if not wedge.get("position_bolts") or not wedge.get("position_range") or not wedge.get("valid"):
        return ""
    return tr(POSITION_TEXTS["bolts"])


#: spec 005, decision 27 (R01-24): what the value of a field is with a design standard (``fields.DESIGN_VALUES``;
#: English texts of the interface)
DESIGN_TEXTS = {
    "characteristic": "Characteristic value: with the design standard, the calculation takes it ×{factor}",
    "design": "Design value: from the calculation with the partial factors of the design standard",
    "normal": "Design value: from the calculation with the partial factors of the design standard. Where the field stress "
              "governs, it is the force of the stresses, which take no partial factor",
    "pressure": "The one that brings the design values of the design standard to the design factor of safety; no partial "
                "factor is applied to the pressure itself"}


def design_text(key: str, options, tr: Words = _same) -> str:
    """R01-24, RF-1: whether the field ``key`` is a characteristic or a design value with the standard of ``options``
    (the part «analysis» of a project; None: not known); "" without a standard, and for a field that takes no factor."""

    kind = DESIGN_VALUES.get(key)
    if kind is None or options is None or not options.standard.over_design:
        return ""
    if kind in ("weight", "water"):
        return tr(DESIGN_TEXTS["characteristic"]).format(factor=f"{shown_factors(options)[kind]:g}")
    return tr(DESIGN_TEXTS[kind])


def rows_of(fields: tuple[Field, ...], numbers=(1, 2, 3), tr: Words = _same) -> list[tuple[str, Field, int | None]]:
    """The rows of the table of the wedges: a field, or a field and each joint of the combination, whose
    ``numbers`` are given («Joint Area — J1»)."""

    rows = []
    for item in fields:
        if item.per_joint:
            rows += [(f"{tr(item.text)} — J{numbers[k]}", item, k) for k in range(3)]
        else:
            rows.append((tr(item.text), item, None))
    return rows
