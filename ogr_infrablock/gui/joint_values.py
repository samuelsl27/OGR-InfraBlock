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

import math

from ogr_coreblock.statistics import Distribution
from ogr_coreblock.strength import StrengthModel
from ogr_coreblock.ui.colours import block_colour
from ogr_coreblock.ui.editors import DistributionValue, JointProperty, JointRow

from ogr_infrablock.core.joints.model import MODEL_KEYS, MODELS_BY_KEY
from ogr_infrablock.core.probabilistic.model import KIND_KEYS, KINDS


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


def distribution_value(dist: dict | None, mean: float) -> DistributionValue:
    """Spec 012: a distribution as the API writes it ({kind, std, relative limits}) for the editors of OGR-CoreBlock,
    with ``mean`` (the datum)."""

    if not dist:
        return DistributionValue(Distribution.NONE, float(mean))
    return DistributionValue(KINDS[dist["kind"]], float(mean), float(dist["std"]), float(dist["relative_minimum"]),
                             float(dist["relative_maximum"]))


def distribution_data(value: DistributionValue) -> dict:
    """Spec 012: a distribution of the editors of OGR-CoreBlock as the API takes it (its mean is the datum's)."""

    return {"kind": KIND_KEYS[Distribution(value.kind)], "std": float(value.std),
            "relative_minimum": float(value.relative_minimum), "relative_maximum": float(value.relative_maximum)}


def rows_of(data: dict) -> tuple[JointRow, ...]:
    """The rows of the table of OGR-CoreBlock from the joints the API gives (spec 012: with their distributions)."""

    rows = []
    for j in data["joints"]:
        dip, direction = float(j["dip"]), float(j["dip_direction"])
        dispersion = j.get("dispersion")
        rows.append(JointRow(dip, direction, j["property"], dip_stats=distribution_value(j.get("dip_stats"), dip),
                             dip_direction_stats=distribution_value(j.get("dip_direction_stats"), direction),
                             dispersion=math.nan if dispersion is None else float(dispersion)))
    return tuple(rows)


def joints_of(rows) -> list[dict]:
    """The joints the API takes from the rows of the table (spec 012: with their distributions)."""

    return [{"dip": row.dip, "dip_direction": row.dip_direction % 360.0, "property": row.property,
             "dispersion": None if math.isnan(row.dispersion) else float(row.dispersion),
             "dip_stats": distribution_data(row.dip_stats), "dip_direction_stats": distribution_data(row.dip_direction_stats)}
            for row in rows]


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
        # spec 012: the distributions with their datum as the mean (the editor shows it fixed)
        distributions = {key: distribution_value(dist, _datum(item, key)) for key, dist in
                         (item.get("distributions") or {}).items()}
        out.append(JointProperty(item["key"], item["name"], item["colour"], MODELS_BY_KEY[item["model"]],
                                 parameters, float(item["waviness"]), distributions=distributions,
                                 correlate=bool(item.get("correlate", False)),
                                 correlation=float(item.get("correlation", -0.5)), extra=extra))
    return tuple(out)


def _datum(item: dict, key: str) -> float:
    """The value of datum ``key`` of a property as the API writes it (0 for one that does not act)."""

    from ogr_coreblock.strength import MODELS

    names = [p.key for p in MODELS[MODELS_BY_KEY[item["model"]]].parameters]
    if key in names:
        return float(item["parameters"][item["model"]][names.index(key)])
    if key == "waviness_angle":
        return float(item["waviness"])
    if key == "water_pressure":
        return float(item.get("water", {}).get("pressure", 0.0))
    if key == "continuity_value":
        return float(item.get("continuity", {}).get("value", 0.0))
    return 0.0


def property_data(prop: JointProperty) -> dict:
    """A property of the editor as the API takes it, with its distributions (spec 012); its water
    (spec 007) and its continuity (spec 010), when the editor has them, from its «extra»."""

    data = {"key": prop.key, "name": prop.name.strip(), "colour": prop.colour,
            "model": MODEL_KEYS[StrengthModel(prop.model)],
            "parameters": {key: list(prop.parameters[model]) for model, key in MODEL_KEYS.items()},
            "waviness": float(prop.waviness)}
    if prop.extra.get("water") is not None:
        data["water"] = dict(prop.extra["water"])
    if prop.extra.get("continuity") is not None:
        data["continuity"] = dict(prop.extra["continuity"])
    # spec 012, RF-5: the distributions that are some (a «none» is no distribution) and the correlation of c and φ
    data["distributions"] = {key: distribution_data(value) for key, value in prop.distributions.items()
                             if Distribution(value.kind) != Distribution.NONE}
    data["correlate"] = bool(prop.correlate)
    data["correlation"] = float(prop.correlation)
    return data
