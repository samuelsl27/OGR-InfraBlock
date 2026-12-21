# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data of a project a spreadsheet can vary (spec 015, RF-17, RF-20; decisions 23, 24; plan, «Datos variables»).

A datum is a path in the model as the project file writes it (``excavation.trend``, ``joints.joints[0].dip``,
``joints.properties[1].parameters.mohr_coulomb[1]``): the same paths the readers of the file name in their errors,
so a value refused is said by the cell that gave it. :func:`variables` lists those of a project, with their English
names (texts of the interface), their quantity of OGR-CoreBlock 012 (the API converts: the core does not), their
value in internal units and whether the project uses them now: a value it does not use moves no number, so a row
that changes one is not computed, and the datum says why and what to turn on (Revision 01, R01-29; decisions 53 to
56). :func:`apply` puts values in a project: the part written, the value at its path and the part read again with
its reader, so the validation is the one of the window and of the file (RF-3).

Not here, as in the reference program: the geometry (section, surfaces), the grid of water pressures and the
choices (types, boxes); they are prepared in the project. Nor the data the mode of the excavation never uses (the
plunge, the water by elevation and the gravitational field stress of a shaft, the water by distance of a tunnel):
nothing could turn them on (decision 55).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Mapping

from ogr_coreblock.strength import MODELS as STRENGTH_MODELS
from ogr_coreblock.support import BOLT_PARAMETERS, BOLT_TYPES

from ogr_infrablock.core.messages import FieldError, Said, Term, say
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.stress.model import CONSTANT as CONSTANT_STRESS
from ogr_infrablock.core.stress.model import GRAVITATIONAL
from ogr_infrablock.core.stress.model import TYPE_TEXTS as STRESS_TYPE_TEXTS
from ogr_infrablock.core.water.model import (
    CONSTANT,
    DISTANCE,
    ELEVATION,
    GRID,
    PLANE,
    PRESSURE_HEAD,
    SHAFT_TYPES,
    SURFACE,
    TOTAL_HEAD,
    TUNNEL_TYPES,
)
from ogr_infrablock.core.water.model import TYPE_TEXTS as WATER_TYPE_TEXTS


@dataclass(frozen=True)
class Variable:
    """``key``: its path; ``group`` and ``text``: English templates (texts of the interface) and ``names``, their
    fields (the name of a property: never translated); ``quantity``: of OGR-CoreBlock 012, or None (a number without
    unit, or one whose unit the core cannot convert: ``internal`` says so); ``value``: internal units, or None;
    ``used``: whether it moves a number now, ``reason``, why not (an English text of the interface), and ``action``,
    what to turn on so that it does (a message of the catalogue; None while it is used: R01-29, decision 53)."""

    key: str
    group: str
    text: str
    quantity: str | None
    value: float | None
    used: bool = True
    reason: str = ""
    names: Mapping[str, str] = field(default_factory=dict)
    internal: bool = False
    action: Said | None = None

    def title(self, words=lambda text: text) -> str:
        """«Joint 1 — Dip», in the language of ``words``."""

        return f"{words(self.group).format(**self.names)} — {words(self.text).format(**self.names)}"


#: the English names of the parameters of OGR-CoreBlock (texts of the interface)
PARAMETER_TEXTS = {
    "cohesion": "Cohesion", "friction_angle": "Friction Angle", "tensile_strength": "Tensile Strength",
    "jrc": "JRC", "jcs": "JCS", "residual_friction_angle": "Residual Friction Angle", "a": "Power Curve a",
    "b": "Power Curve b", "d": "Power Curve d",
    "tensile_capacity": "Tensile Capacity", "plate_capacity": "Plate Capacity", "anchor_capacity": "Anchor Capacity",
    "bond_strength": "Bond Strength", "bonded_length": "Bonded Length", "shear_capacity": "Shear Capacity",
}
#: the unit of a parameter of OGR-CoreBlock → its quantity (OGR-CoreBlock 012)
_UNIT_QUANTITIES = {"kPa": "stress", "°": "angle", "kN": "force", "kN/m": "force_per_length", "m": "length", "": None}
#: why a datum moves no number (English texts of the interface)
REASONS = {
    "length": "The tunnel length is not ticked",
    "seismic": "The seismic force is not applied",
    "direction": "The seismic force takes another direction",
    "minimum": "The minimum wedge size is not applied",
    "combination": "The joint is not in the combination in use",
    "property": "No joint of the combination in use has this property",
    "no_joint": "No joint has this property",
    "water": "The water pressure of the property is of another type",
    "water_weight": "No joint of the combination in use has water that depends on its unit weight",
    "continuity": "The continuity of the property is infinite",
    "stress": "The field stress is not used",
    "stress_type": "The field stress is of the other type",
    "limit": "The limit is not ticked",
    "bolt": "No bolt has this property",
    "shotcrete": "No shotcrete layer has this property",
    "end_pressure": "The pressure on the ends is not applied",
}
#: the English templates of the groups (texts of the interface)
GROUPS = {
    "tunnel": "Tunnel", "seismic": "Seismic Force", "minimum": "Minimum Wedge Size", "joint": "Joint {number}",
    "property": "Joint Property «{name}»", "stress": "Field Stress", "scaling": "Scale Wedges (All Wedges)",
    "bolt": "Bolt Property «{name}»", "shotcrete": "Shotcrete Property «{name}»", "pattern": "Bolt Pattern {number}",
    "end_pattern": "End Bolt Pattern {number}", "pressure": "Support Pressure {number}",
    "end_support": "End Support",
}
#: the English names of the components of the seismic coefficient (texts of the interface)
SEISMIC_TEXTS = ("Coefficient X", "Coefficient Y", "Coefficient Z", "Coefficient North", "Coefficient East",
                 "Coefficient Down")
#: the English names of the data (texts of the interface)
TEXTS = {
    "trend": "Trend", "plunge": "Plunge", "length": "Length", "design_fs": "Design Factor of Safety",
    "rock": "Rock Unit Weight", "water": "Water Unit Weight", "coefficient": "Seismic Coefficient",
    "seismic_trend": "Trend", "seismic_plunge": "Plunge",
    "weight": "Weight", "apex_angle": "Apex Angle", "dip": "Dip", "dip_direction": "Dip Direction",
    "waviness": "Waviness Angle", "pressure": "Water Pressure", "elevation": "Water Elevation",
    "distance": "Distance Above Roof End", "continuity": "Continuity Length",
    "sigma1": "Sigma 1", "sigma2": "Sigma 2", "sigma3": "Sigma 3", "sigma1_trend": "Sigma 1 Trend",
    "sigma1_plunge": "Sigma 1 Plunge", "sigma3_trend": "Sigma 3 Trend", "sigma3_plunge": "Sigma 3 Plunge",
    "ground_elevation": "Ground Surface Elevation", "major_trend": "Major Horizontal Stress Trend",
    "major_ratio": "Major Horizontal Stress Ratio", "minor_ratio": "Minor Horizontal Stress Ratio",
    "poisson": "Poisson's Ratio", "volume": "Wedge Volume", "scaling_weight": "Wedge Weight",
    "negligible_volume": "Negligible Wedge Volume",
    "exposed_area": "Excavation Face Area", "apex_height": "Apex Height", "z_length": "Wedge z-Length",
    "trace": "Trace Length of J{number}", "persistence": "Persistence of J{number}",
    "thickness": "Thickness", "strength": "Strength", "unit_weight": "Unit Weight", "bolt_length": "Bolt Length",
    "in_plane": "In-Plane Spacing", "out_of_plane": "Out-of-Plane Spacing", "horizontal": "Horizontal Spacing",
    "vertical": "Vertical Spacing", "magnitude": "Pressure",
}


#: R01-29, decision 53: what to turn on so that a datum not used moves the number, by its reason (codes of the
#: catalogue; those with a choice take it from the key)
ACTIONS = {
    "length": "automation.use.length", "seismic": "automation.use.seismic", "minimum": "automation.use.minimum",
    "combination": "automation.use.joint", "property": "automation.use.property",
    "no_joint": "automation.use.property_any",
    "water_weight": "automation.use.water_weight", "continuity": "automation.use.continuity",
    "stress": "automation.use.stress", "limit": "automation.use.limit", "bolt": "automation.use.bolt",
    "shotcrete": "automation.use.shotcrete", "end_pressure": "automation.use.end_pressure",
}
#: the water a key of a property names (decision 53)
_WATER_OF_KEY = {"pressure": CONSTANT, "elevation": ELEVATION, "distance": DISTANCE}
#: decision 55: the types of water that take the unit weight of the water (a level or a head)
_WATER_BY_LEVEL = (ELEVATION, SURFACE, DISTANCE, PLANE)


def action_of(reason: str, key: str) -> Said:
    """What to turn on so that the datum ``key``, not used for ``reason`` (a key of :data:`REASONS`), moves the
    number (decision 53)."""

    tail = key.rsplit(".", 1)[-1]
    if reason == "direction":
        if tail == "coefficient":
            return say("automation.use.seismic_coefficient")
        if tail in ("trend", "plunge"):
            return say("automation.use.seismic_trend_plunge")
        return say("automation.use.seismic_local" if tail.startswith("local")
                   else "automation.use.seismic_north_east_down")
    if reason == "water":
        return say("automation.use.water", type=Term(WATER_TYPE_TEXTS[_WATER_OF_KEY[tail]]))
    if reason == "stress_type":
        kind = GRAVITATIONAL if key.startswith("stress.gravitational.") else CONSTANT_STRESS
        return say("automation.use.stress_type", type=Term(STRESS_TYPE_TEXTS[kind]))
    return say(ACTIONS[reason])


def _v(key, group, text, quantity, value, used=True, reason="", names=None, internal=False) -> Variable:
    gone = not used and reason
    return Variable(key, GROUPS[group], text, quantity, None if value is None else float(value), used,
                    REASONS[reason] if gone else "", dict(names or {}), internal,
                    action_of(reason, key) if gone else None)


def variables(project, every_combination: bool = False) -> list[Variable]:
    """RF-17: every datum of ``project`` a spreadsheet can vary, in the order of the input of the program.
    ``every_combination``: the run computes every combination of three joints (RF-23), so that each joint is used
    (decision 56)."""

    out: list[Variable] = []
    excavation = SECTIONS["excavation"].write(project.section("excavation"))
    shaft = project.section("analysis").shaft
    in_use = _properties_in_use(project, every_combination)
    out.append(_v("excavation.trend", "tunnel", TEXTS["trend"], "angle", excavation["trend"]))
    if not shaft:  # spec 003, RF-8: in a vertical shaft the plunge is 90°
        out.append(_v("excavation.plunge", "tunnel", TEXTS["plunge"], "angle", excavation["plunge"]))
    length = excavation["length"]
    out.append(_v("excavation.length.value", "tunnel", TEXTS["length"], "length", length["value"], length["on"],
                  "length"))
    out.append(_v("analysis.design_fs", "tunnel", TEXTS["design_fs"], None, project.section("analysis").design_fs))
    out.append(_v("excavation.unit_weight.rock", "tunnel", TEXTS["rock"], "unit_weight",
                  excavation["unit_weight"]["rock"]))
    # decision 55: the unit weight of the water acts only on water measured by a level or by a grid of heads
    grid = project.section("water").grid
    allowed = SHAFT_TYPES if shaft else TUNNEL_TYPES
    weighed = any(p.water.type in allowed and (p.water.type in _WATER_BY_LEVEL or (
        p.water.type == GRID and grid.kind in (TOTAL_HEAD, PRESSURE_HEAD))) for p in in_use)
    out.append(_v("excavation.unit_weight.water", "tunnel", TEXTS["water"], "unit_weight",
                  excavation["unit_weight"]["water"], weighed, "water_weight"))
    seismic = excavation["seismic"]
    direction = seismic["direction"]
    # decision 55: the coefficient acts with the sliding direction and with a trend and plunge only
    takes = direction in ("sliding", "trend_plunge")
    out.append(_v("excavation.seismic.coefficient", "seismic", TEXTS["coefficient"], None, seismic["coefficient"],
                  seismic["on"] and takes, "seismic" if not seismic["on"] else "direction"))
    for key, text in (("trend", "seismic_trend"), ("plunge", "seismic_plunge")):
        used = seismic["on"] and direction == "trend_plunge"
        out.append(_v(f"excavation.seismic.{key}", "seismic", TEXTS[text], "angle", seismic[key], used,
                      "seismic" if not seismic["on"] else "direction"))
    for start, name in ((0, "local"), (3, "north_east_down")):
        for k in range(3):
            used = seismic["on"] and direction == name
            out.append(_v(f"excavation.seismic.{name}[{k}]", "seismic", SEISMIC_TEXTS[start + k], None,
                          seismic[name][k], used, "seismic" if not seismic["on"] else "direction"))
    minimum = excavation["minimum_size"]
    out.append(_v("excavation.minimum_size.weight", "minimum", TEXTS["weight"], "force", minimum["weight"],
                  minimum["on"], "minimum"))
    out.append(_v("excavation.minimum_size.apex_angle", "minimum", TEXTS["apex_angle"], "angle", minimum["apex_angle"],
                  minimum["on"], "minimum"))
    # spec 003, decision 20 (R01-04): it always acts
    out.append(_v("excavation.negligible_volume", "tunnel", TEXTS["negligible_volume"], "volume",
                  excavation["negligible_volume"]))
    out += _joints(project, every_combination)
    out += _stress(project)
    out += _scaling(project)
    out += _support(project)
    return out


def _combination(project, every_combination: bool) -> list[int]:
    joints = project.section("joints")
    if every_combination:
        return list(range(1, len(joints.joints) + 1))
    return list(joints.combination)


def _properties_in_use(project, every_combination: bool) -> list:
    """The joint properties of the joints of the combination in use (of every joint with ``every_combination``)."""

    joints = project.section("joints")
    keys = {joints.joints[n - 1].property for n in _combination(project, every_combination)
            if 0 < n <= len(joints.joints)}
    return [p for p in joints.properties if p.key in keys]


def _joints(project, every_combination: bool = False) -> list[Variable]:
    out = []
    joints = SECTIONS["joints"].write(project.section("joints"))
    combination = _combination(project, every_combination)
    in_use = {joints["joints"][n - 1]["property"] for n in combination if 0 < n <= len(joints["joints"])}
    shaft = project.section("analysis").shaft
    allowed = SHAFT_TYPES if shaft else TUNNEL_TYPES
    not_used = "no_joint" if every_combination else "property"
    for i, joint in enumerate(joints["joints"]):
        number = {"number": str(i + 1)}
        used = (i + 1) in combination
        for key in ("dip", "dip_direction"):
            out.append(_v(f"joints.joints[{i}].{key}", "joint", TEXTS[key], "angle", joint[key], used, "combination",
                          number))
    for i, prop in enumerate(joints["properties"]):
        names = {"name": prop["name"]}
        used = prop["key"] in in_use
        model = prop["model"]
        info = next(m for m in STRENGTH_MODELS.values() if m.key == model)
        for k, parameter in enumerate(info.parameters):
            quantity = _UNIT_QUANTITIES.get(parameter.unit)
            internal = parameter.unit not in _UNIT_QUANTITIES  # «kPa^(1−b)»: its unit depends on b (decision 25)
            out.append(_v(f"joints.properties[{i}].parameters.{model}[{k}]", "property",
                          PARAMETER_TEXTS[parameter.key], quantity, prop["parameters"][model][k], used, not_used,
                          names, internal))
        out.append(_v(f"joints.properties[{i}].waviness", "property", TEXTS["waviness"], "angle", prop["waviness"],
                      used, not_used, names))
        water = prop["water"]
        for key, kind, quantity in (("pressure", CONSTANT, "stress"), ("elevation", ELEVATION, "coordinate"),
                                    ("distance", DISTANCE, "length")):
            if kind not in allowed:
                continue  # decision 55: the water by elevation of a shaft, by distance of a tunnel
            here = used and water["type"] == kind
            out.append(_v(f"joints.properties[{i}].water.{key}", "property", TEXTS[key], quantity, water[key], here,
                          not_used if not used else "water", names))
        continuity = prop["continuity"]
        here = used and continuity["type"] != "infinite"
        out.append(_v(f"joints.properties[{i}].continuity.value", "property", TEXTS["continuity"], "length",
                      continuity["value"], here, not_used if not used else "continuity", names))
    return out


def _stress(project) -> list[Variable]:
    stress = SECTIONS["stress"].write(project.section("stress"))
    shaft = project.section("analysis").shaft
    # decision 55: a shaft has no gravitational field (its section gives no depth): with it, no stress acts
    acts = stress["use"] and not (shaft and stress["type"] == GRAVITATIONAL)
    out = []
    for kind, keys in ((CONSTANT_STRESS, ("sigma1", "sigma1_trend", "sigma1_plunge", "sigma2", "sigma3",
                                          "sigma3_trend", "sigma3_plunge")),
                       (GRAVITATIONAL, ("ground_elevation", "major_trend", "major_ratio", "minor_ratio"))):
        if shaft and kind == GRAVITATIONAL:
            continue
        for key in keys:
            quantity = ("stress" if key.startswith("sigma") and key[-1].isdigit() else "angle"
                        if key.endswith(("trend", "plunge")) else "coordinate" if key == "ground_elevation" else None)
            used = acts and stress["type"] == kind
            out.append(_v(f"stress.{kind}.{key}", "stress", TEXTS[key], quantity, stress[kind][key], used,
                          "stress" if not stress["use"] else "stress_type"))
    # with the gravitational field in a shaft, Poisson's ratio says to choose the constant one (``action_of``)
    out.append(_v("stress.poisson", "stress", TEXTS["poisson"], None, stress["poisson"], acts,
                  "stress" if not stress["use"] else "stress_type"))
    return out


def _scaling(project) -> list[Variable]:
    limits = SECTIONS["scaling"].write(project.section("scaling"))["all"]
    out = []
    for key, text, quantity in (("volume", "volume", "volume"), ("weight", "scaling_weight", "force"),
                                ("exposed_area", "exposed_area", "area"), ("apex_height", "apex_height", "length"),
                                ("z_length", "z_length", "length")):
        limit = limits[key]
        if limit["value"] is not None:  # a limit the project never gave has no value to start from
            out.append(_v(f"scaling.all.{key}.value", "scaling", TEXTS[text], quantity, limit["value"], limit["on"],
                          "limit"))
    for key in ("trace", "persistence"):
        for k, limit in enumerate(limits[key]):
            if limit["value"] is not None:
                out.append(_v(f"scaling.all.{key}[{k}].value", "scaling", TEXTS[key], "length", limit["value"],
                              limit["on"], "limit", {"number": str(k + 1)}))
    return out


def _support(project) -> list[Variable]:
    support = SECTIONS["support"].write(project.section("support"))
    bolts_used = {item["property"] for kind in ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts")
                  for item in support[kind]}
    shotcrete_used = {item["property"] for item in support["shotcrete_layers"]} | set(support["end_shotcrete"])
    out = []
    slots = {info.key: info.slots for info in BOLT_TYPES.values()}
    for i, prop in enumerate(support["bolt_properties"]):
        names = {"name": prop["name"]}
        kind = prop["type"]
        for slot in slots.get(kind, ()):
            parameter = BOLT_PARAMETERS[slot]
            value = prop["parameters"][kind][slot]
            if value is None:
                continue
            out.append(_v(f"support.bolt_properties[{i}].parameters.{kind}[{slot}]", "bolt",
                          PARAMETER_TEXTS[parameter.key], _UNIT_QUANTITIES.get(parameter.unit), value,
                          prop["key"] in bolts_used, "bolt", names))
    for i, prop in enumerate(support["shotcrete_properties"]):
        names = {"name": prop["name"]}
        for key, quantity in (("thickness", "length"), ("strength", "stress"), ("unit_weight", "unit_weight")):
            out.append(_v(f"support.shotcrete_properties[{i}].{key}", "shotcrete", TEXTS[key], quantity, prop[key],
                          prop["key"] in shotcrete_used, "shotcrete", names))
    for i, pattern in enumerate(support["patterns"]):
        number = {"number": str(i + 1)}
        for key, text in (("length", "bolt_length"), ("in_plane_spacing", "in_plane"),
                          ("out_of_plane_spacing", "out_of_plane")):
            out.append(_v(f"support.patterns[{i}].{key}", "pattern", TEXTS[text], "length", pattern[key],
                          names=number))
    for i, pattern in enumerate(support["end_patterns"]):
        number = {"number": str(i + 1)}
        for key, text in (("length", "bolt_length"), ("horizontal_spacing", "horizontal"),
                          ("vertical_spacing", "vertical")):
            out.append(_v(f"support.end_patterns[{i}].{key}", "end_pattern", TEXTS[text], "length", pattern[key],
                          names=number))
    for i, pressure in enumerate(support["pressures"]):
        out.append(_v(f"support.pressures[{i}].magnitude", "pressure", TEXTS["magnitude"], "stress",
                      pressure["magnitude"], names={"number": str(i + 1)}))
    end = support["end_pressure"]
    out.append(_v("support.end_pressure.magnitude", "end_support", TEXTS["magnitude"], "stress", end["magnitude"],
                  end["applied"], "end_pressure"))
    return out


# ------------------------------------------------------------ values in a project (decision 24)

_TOKEN = re.compile(r"([^.\[\]]+)|\[(\d+)\]")


def parse(key: str) -> list[str | int]:
    """``joints.joints[0].dip`` → ``["joints", "joints", 0, "dip"]``."""

    tokens: list[str | int] = []
    for name, index in _TOKEN.findall(key):
        tokens.append(int(index) if index else name)
    return tokens


def _set(data: Any, tokens: list, value: float) -> None:
    for token in tokens[:-1]:
        data = data[token]
    data[tokens[-1]] = value


def apply(project, values: Mapping[str, float]):
    """``project`` with each value (internal units) at its path; a path that is not there raises ``KeyError``
    naming it, a value refused raises the ``FieldError`` of the reader of its part (its path names the datum)."""

    by_section: dict[str, list[tuple[list, float]]] = {}
    for key, value in values.items():
        tokens = parse(key)
        if not tokens or tokens[0] not in SECTIONS:
            raise KeyError(key)
        by_section.setdefault(tokens[0], []).append((tokens[1:], value))
    for section, changes in by_section.items():
        reader = SECTIONS[section]
        data = reader.write(project.section(section))
        for tokens, value in changes:
            try:
                _set(data, tokens, value)
            except (KeyError, IndexError, TypeError):
                raise KeyError(".".join(str(t) for t in [section, *tokens])) from None
        project = project.with_section(section, reader.read(data, section))
    return project


def owner(error: FieldError, keys) -> str | None:
    """The key among ``keys`` a refused value belongs to: the one its path names, or one that holds it or is
    held by it; else the first key of the same part (a check of several data together: σ2 above σ1)."""

    path = error.path
    for key in keys:
        if path == key or path.startswith(key + ".") or path.startswith(key + "[") or key.startswith(path + "."):
            return key
    section = path.split(".")[0].split("[")[0]
    return next((k for k in keys if parse(k)[0] == section), None)
