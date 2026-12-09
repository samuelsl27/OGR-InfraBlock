# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The joints between the API and the common editors of OGR-CoreBlock (spec 004, RF-6, RF-7; plan,
«Conversión editor ↔ API» and «Color por número»).

The API gives and takes the part ``joints`` as the file writes it (the model of a property by its key,
``mohr_coulomb``…); the table and the editor of OGR-CoreBlock 016a take ``JointRow`` and ``JointProperty``
(the model as ``StrengthModel``). The colour of a joint is that of its number in the palette of Okabe and
Ito of OGR-CoreBlock (decision 4 of the owner): it is not saved.
"""

from __future__ import annotations

from ogr_coreblock.strength import StrengthModel
from ogr_coreblock.ui.colours import block_colour
from ogr_coreblock.ui.editors import JointProperty, JointRow

from ogr_infrablock.core.joints.model import MODEL_KEYS, MODELS_BY_KEY


def joint_colour(number: int) -> str:
    """RF-6: the colour of joint ``number`` (from 1): J1 the first of ``BLOCK_PALETTE``, round and round."""

    return block_colour(number - 1)


def orientation_text(dip: float, dip_direction: float) -> str:
    """«45/060»: the dip and the dip direction of three figures, as the reference program writes them; a
    decimal only when there is one."""

    def written(value: float, width: int) -> str:
        rounded = round(value, 1)
        if rounded == int(rounded):
            return f"{int(rounded):0{width}d}"
        return f"{rounded:0{width + 2}.1f}"

    return written(dip, 1) + "/" + written(dip_direction % 360.0, 3)


def rows_of(data: dict) -> tuple[JointRow, ...]:
    """The rows of the table of OGR-CoreBlock from the joints the API gives."""

    return tuple(JointRow(float(j["dip"]), float(j["dip_direction"]), j["property"]) for j in data["joints"])


def joints_of(rows) -> list[dict]:
    """The joints the API takes from the rows of the table."""

    return [{"dip": row.dip, "dip_direction": row.dip_direction % 360.0, "property": row.property} for row in rows]


def properties_of(data: dict) -> tuple[JointProperty, ...]:
    """The properties of the editor of OGR-CoreBlock from those the API gives."""

    out = []
    for item in data["properties"]:
        parameters = {model: tuple(item["parameters"][key]) for model, key in MODEL_KEYS.items()}
        # spec 007: the water, in the «extra» of the property, as the API writes it (gui.water_page)
        extra = {"water": dict(item["water"])} if "water" in item else {}
        # spec 010: the continuity too (gui.continuity_page)
        if "continuity" in item:
            extra["continuity"] = dict(item["continuity"])
        out.append(JointProperty(item["key"], item["name"], item["colour"], MODELS_BY_KEY[item["model"]],
                                 parameters, float(item["waviness"]), extra=extra))
    return tuple(out)


def property_data(prop: JointProperty) -> dict:
    """A property of the editor as the API takes it (the probabilistic distributions are of spec 012); its water
    (spec 007) and its continuity (spec 010), when the editor has them, from its «extra»."""

    data = {"key": prop.key, "name": prop.name.strip(), "colour": prop.colour,
            "model": MODEL_KEYS[StrengthModel(prop.model)],
            "parameters": {key: list(prop.parameters[model]) for model, key in MODEL_KEYS.items()},
            "waviness": float(prop.waviness)}
    if prop.extra.get("water") is not None:
        data["water"] = dict(prop.extra["water"])
    if prop.extra.get("continuity") is not None:
        data["continuity"] = dict(prop.extra["continuity"])
    return data
