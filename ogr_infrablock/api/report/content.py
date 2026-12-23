# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the report says of a project (spec 014, RF-2 to RF-8; decisions 1, 2, 6 to 12, 25 to 27, 40; plan, «El
contenido»).

One builder per heading, in the order of :data:`~ogr_infrablock.core.report.model.HEADINGS`, each from the operations
``*_get`` of the API (every part of the model in internal units) and the result «wedges». ``used`` says which headings
the project uses (decision 8): one that it does not use is left out and named in the summary. Every word goes through
``tr`` (English by default: decision 4) and every value is written in the units of the project with its unit (B12).
"""

from __future__ import annotations

import math
from typing import Callable, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.report import fields as written
from ogr_infrablock.api.report.document import Grid, Heading, Image, Note, Pairs, Report, Text
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import CATALOGUE, Said, Term, say
from ogr_infrablock.core.report.model import HEADINGS
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS, chosen

Words = Callable[[str], str]

#: decision 7: the English title of each heading (texts of the interface)
TITLES = {"summary": "Project Summary", "general": "General Input Data", "seismic": "Seismic Force",
          "section": "Opening Section and Surfaces", "joints": "Joint Orientations", "properties": "Joint Properties",
          "water": "Water Pressure", "stress": "Field Stress", "scaling": "Scaling and Filters",
          "bolts": "Bolt Properties", "shotcrete": "Shotcrete Properties", "support": "Support Summary",
          "wedges": "Wedge Information", "probabilistic": "Probabilistic Analysis", "images": "Images of the Views"}
#: RF-3: how the line «Not used» names a heading the project does not use (texts of the interface)
UNUSED_TEXTS = {"seismic": "seismic force", "water": "water", "stress": "field stress",
                "scaling": "scaling and filters", "bolts": "bolts", "shotcrete": "shotcrete", "support": "support",
                "probabilistic": "probabilistic analysis", "images": "images of the views"}
#: the strength models and their parameters: English name and quantity (spec 004; OGR-CoreBlock 005)
MODEL_TEXTS = {"mohr_coulomb": "Mohr-Coulomb", "barton_bandis": "Barton-Bandis", "power_curve": "Power Curve"}
PARAMETER_TEXTS = {
    "mohr_coulomb": (("Cohesion", "stress"), ("Friction Angle", "angle"), ("Tensile Strength", "stress")),
    "barton_bandis": (("JRC", None), ("JCS", "stress"), ("Residual Friction Angle", "angle")),
    "power_curve": (("Parameter a", None), ("Parameter b", None), ("Cohesion", "stress"), ("Parameter d", "stress")),
}
#: spec 009: the bolt types and the parameters of OGR-CoreBlock 008 by slot, with their quantity
BOLT_TYPE_TEXTS = {"simple_bolt_force": "Simple Bolt Force", "mechanically_anchored": "Mechanically Anchored",
                   "grouted_dowel": "Grouted Dowel", "cable_bolt": "Cable Bolt", "split_set": "Split Set",
                   "swellex": "Swellex", "user_defined": "User Defined"}
BOLT_SLOTS = {"simple_bolt_force": (0,), "mechanically_anchored": (0, 1, 2), "grouted_dowel": (0, 1, 3, 4),
              "cable_bolt": (0, 1, 3), "split_set": (0, 1, 3), "swellex": (0, 1, 3), "user_defined": ()}
BOLT_PARAMETER_TEXTS = (("Tensile Capacity", "force"), ("Plate Capacity", "force"), ("Anchor Capacity", "force"),
                        ("Bond Strength", "force_per_length"), ("Bonded Length", "length"), ("Shear Capacity", "force"))
#: as the bolt editor of OGR-CoreBlock names them (decision 39)
EFFICIENCY_TEXTS = {"cosine": "Cosine Tension/Shear", "linear": "Linear Tension/Shear",
                    "binary": "Binary (1 in modes A–D, 0 in E and F)"}
ORIENTATION_KIND_TEXTS = {"normal": "Normal to the boundary", "trend_plunge": "Trend and plunge",
                          "angle": "Angle from the X axis", "point": "Towards a point", "bisector": "Bisector"}
DISTRIBUTION_TEXTS = {"none": "None", "normal": "Normal", "uniform": "Uniform", "triangular": "Triangular",
                      "beta": "Beta", "exponential": "Exponential", "lognormal": "Lognormal", "gamma": "Gamma"}
SEISMIC_TEXTS = {"sliding": "Sliding direction", "local": "Local X, Y, Z", "north_east_down": "North, East, Down",
                 "trend_plunge": "Trend and plunge"}
WATER_KIND_TEXTS = {"pore_pressure": "Pore pressure", "total_head": "Total head", "pressure_head": "Pressure head"}
#: decision 26: the names of the design standards and of their partial factors and groups, as OGR-CoreBlock's editor
#: (C-016c) writes them
STANDARD_TEXTS = {"none": "No standard", "eurocode_7_da1_c1": "Eurocode 7, Design Approach 1, Combination 1",
                  "eurocode_7_da1_c2": "Eurocode 7, Design Approach 1, Combination 2",
                  "eurocode_7_da2": "Eurocode 7, Design Approach 2", "eurocode_7_da3": "Eurocode 7, Design Approach 3"}
GROUP_TEXTS = {"permanent_actions": "Permanent actions", "variable_actions": "Variable actions",
               "material_parameters": "Material parameters", "resistance": "Resistance", "anchorage": "Anchorage",
               "seismic": "Seismic", "water": "Water", "shotcrete": "Shotcrete"}
FACTOR_TEXTS = {"permanent_unfavourable": "Unfavourable", "permanent_favourable": "Favourable",
                "variable_unfavourable": "Unfavourable", "variable_favourable": "Favourable",
                "effective_cohesion": "Effective cohesion", "shearing_resistance": "Coefficient of shearing resistance",
                "weight_density": "Weight density", "shear_strength_other_models": "Shear strength (other models)",
                "earth_resistance": "Earth resistance", "anchorage_tensile_and_plate": "Tensile and plate strength",
                "anchorage_bond": "Bond strength", "anchorage_shear": "Shear strength",
                "seismic_coefficient": "Seismic coefficient", "water_pressure": "Water pressure",
                "shotcrete_shear_strength": "Shotcrete shear strength"}
#: the cells of the favourable rows (RF-5): the field of the wedge data with the factor of safety without it
FAVOURABLE_TEXTS = {"stress": "FS without field stress", "support": "FS without support",
                    "cohesion": "FS without cohesion", "scaling": "FS without scaling"}


def _same(text: str) -> str:
    return text


def said_text(message: dict | Said, tr: Words = _same) -> str:
    """A message of the core as the API gives it (``Said.as_dict``) in the language of ``tr``, with the fields that
    are terms or messages translated too (spec 007, RF-22)."""

    if isinstance(message, Said):
        return message.render(tr)
    fields = dict(message.get("fields", {}))
    for key in message.get("terms", ()):
        if isinstance(fields.get(key), str):
            fields[key] = Term(fields[key])
    # spec 015, decision 43: a message of OGR-CoreBlock's automation is written with its catalogue
    for key, value in message.get("said", {}).items():
        fields[key] = Said(value["code"], dict(value.get("fields", {})), CATALOGUE)
    return Said(message["code"], fields, CATALOGUE).render(tr)


def text_of(text, tr: Words = _same) -> str:
    """A text the API writes with its fields (``{"template", "fields"}``, a field may be ``{"term": …}``), or a plain
    text, in the language of ``tr``."""

    if isinstance(text, str):
        return tr(text)
    fields = {k: (tr(v["term"]) if isinstance(v, dict) and "term" in v else v) for k, v in text["fields"].items()}
    return tr(text["template"]).format(**fields)


class Writer:
    """How a value is written: in the ``units`` of a project, its words through ``tr``."""

    def __init__(self, units: str, tr: Words) -> None:
        self.units, self.tr = units, tr

    def w(self, value, quantity: str | None) -> str:
        """A value in the units of the project with its unit; a number without unit with three decimals."""

        if value is None:
            return "—"
        if quantity is None:
            return f"{float(value):.3f}" if isinstance(value, float) else str(value)
        return unit_systems.write(float(value), quantity, self.units)


class _Context(Writer):
    """What every builder reads: the API answers of the project and how to write a value."""

    def __init__(self, workspace: Workspace, project_id: str, compute: bool, tr: Words, colours: dict | None,
                 picked: dict | None) -> None:
        from ogr_infrablock.api.ops import call

        self.workspace, self.project_id = workspace, project_id
        self.document = workspace.get(project_id)
        self.project = self.document.project
        super().__init__(self.project.units, tr)
        self.colours = colours or {}

        def get(name: str, **arguments) -> dict:
            return call(workspace, name, project_id=project_id, **arguments)

        self.settings = get("settings_get")
        self.excavation = get("excavation_get")
        self.section = get("section_get")["section"]
        self.boundaries = get("boundaries_get")
        self.joints = get("joints_get")["joints"]
        self.grid = get("water_grid_get")["grid"]
        self.stress = get("stress_get")["stress"]
        self.support = get("support_get")["support"]
        self.scaling = get("scaling_get", compute=False)["scaling"]
        self.filter = get("filter_get")["filter"]
        self.probabilistic = get("probabilistic_get")
        self.data, self.problem = None, None
        if self.section is not None:
            from ogr_infrablock.api.ops.wedges import wedges_data
            from ogr_infrablock.api.workspace import ApiError
            from ogr_infrablock.core.messages import ProjectError

            try:
                self.data = wedges_data(workspace, project_id, compute)
            except (ApiError, ProjectError) as error:
                self.problem = error.said.render(tr)
        else:
            self.problem = say("section.none").render(tr)
        self.picked = picked is not None
        if picked is not None:
            self.data = picked

    def point(self, point) -> str:
        return f"{self.w(point[0], 'coordinate')}, {self.w(point[1], 'coordinate')}"

    @property
    def combination(self) -> tuple[int, ...]:
        return tuple(self.joints["combination"])

    def properties_of_combination(self) -> list[dict]:
        keys = {self.joints["joints"][n - 1]["property"] for n in self.combination}
        return [p for p in self.joints["properties"] if p["key"] in keys]

    @property
    def wedges(self) -> list[dict]:
        return [w for w in (self.data or {}).get("wedges", []) if w.get("valid")]


# ------------------------------------------------------------ what the project uses (RF-3, decision 8)


def _uses_water(c: _Context) -> bool:
    return any(p["water"]["type"] != "none" for p in c.properties_of_combination()) or bool(c.grid["points"])


def _uses_scaling(c: _Context) -> bool:
    limits = c.scaling["all"]
    on = any(item["on"] for item in limits["trace"] + limits["persistence"]) or any(
        limits[key]["on"] for key in ("volume", "weight", "exposed_area", "apex_height", "z_length"))
    on = on or any(any(v.get("on") for v in (item if isinstance(item, list) else [item]) if isinstance(v, dict))
                   for wedge in c.scaling["wedges"].values() for item in wedge.values())
    finite = any(p["continuity"]["type"] != "infinite" for p in c.properties_of_combination())
    return on or finite or c.excavation["length"]["on"] or c.filter["modes"]["apply"] or c.filter["codes"]["apply"]


def _installed(c: _Context) -> bool:
    s = c.support
    return any(s[k] for k in ("patterns", "spot_bolts", "shotcrete_layers", "pressures", "end_patterns",
                              "end_spot_bolts", "end_shotcrete")) or s["end_pressure"]["applied"]


def _bolt_keys(c: _Context) -> list[str]:
    s = c.support
    return sorted({i["property"] for k in ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts") for i in s[k]})


def _shotcrete_keys(c: _Context) -> list[str]:
    s = c.support
    return sorted({i["property"] for i in s["shotcrete_layers"]} | set(s["end_shotcrete"]))


def used(c: _Context, images: Sequence[str] = ()) -> dict[str, bool]:
    """Decision 8: whether the project uses each heading."""

    out = {key: True for key in HEADINGS}
    out["seismic"] = bool(c.excavation["seismic"]["on"])
    out["water"] = _uses_water(c)
    out["stress"] = bool(c.stress["use"])
    out["scaling"] = _uses_scaling(c)
    out["bolts"] = bool(_bolt_keys(c))
    out["shotcrete"] = bool(_shotcrete_keys(c))
    out["support"] = _installed(c)
    out["probabilistic"] = c.probabilistic["type"] == "probabilistic"
    out["images"] = bool(images)
    return out


def unused_headings(workspace: Workspace, project_id: str) -> tuple[str, ...]:
    """RF-3: the headings the project does not use (the images by the part ``report``)."""

    c = _Context(workspace, project_id, False, _same, None, None)
    found = used(c, c.project.section("report").images)
    return tuple(key for key in HEADINGS if not found[key])


# ------------------------------------------------------------ the headings


def _summary(c: _Context, unused: Sequence[str]) -> tuple:
    import ogr_coreblock

    import ogr_infrablock

    tr, summary = c.tr, c.settings["summary"]
    path = c.document.path
    rows = [(tr("Project Title"), summary["title"] or (path.stem if path else tr("Untitled")))]
    for key, label in (("author", tr("Author")), ("company", tr("Company")), ("date", tr("Date")),
                       ("comments", tr("Comments"))):
        if summary[key].strip():
            rows.append((label, summary[key]))
    rows += [(tr("File Name"), path.name if path else tr("Not saved")),
             (tr("Program"), f"OGR InfraBlock {ogr_infrablock.__version__}"),
             ("OGR-CoreBlock", ogr_coreblock.__version__),
             (tr("Units"), tr(unit_systems.label(c.units))),
             (tr("Analysis Type"), tr("Probabilistic") if c.probabilistic["type"] == "probabilistic"
              else tr("Deterministic")),
             (tr("Analysis Mode"), tr("Vertical Shaft") if c.settings["mode"] == "shaft" else tr("Tunnel")),
             (tr("Wedges Computed"), tr("Perimeter and end wedges") if c.settings["end_wedges"]
              else tr("Perimeter wedges")),
             (tr("Joint Combination"), ", ".join(f"J{n}" for n in c.combination))]
    if unused:
        rows.append((tr("Not used"), ", ".join(tr(UNUSED_TEXTS[k]) for k in unused)))
    blocks = [Pairs(tuple(rows))]
    blocks += _critical(c)
    return tuple(blocks)


def _critical(c: _Context) -> list:
    """B5: the least factor of safety and the largest required pressure, with the wedge of each."""

    tr = c.tr
    if c.problem:
        return [Note(c.problem)]
    if c.document.state_of("wedges").value == "stale" and not c.picked:
        return [Note(tr("The results are out of date: compute the project again"))]
    critical = (c.data or {}).get("critical") or {}
    by_number = {w["number"]: w for w in c.wedges}
    out = []
    first = by_number.get(critical.get("min_fs"))
    if first is not None:
        out.append(Text(tr("Minimum factor of safety: {value} — {wedge}").format(
            value=written.fs_text(first["fs"], tr), wedge=written.wedge_title(first, tr)), strong=True))
    second = by_number.get(critical.get("max_pressure"))
    if second is not None:
        out.append(Text(tr("Maximum required support pressure: {value} — {wedge}").format(
            value=written.value_text(second, written.field("required_pressure"), c.units, tr=tr),
            wedge=written.wedge_title(second, tr)), strong=True))
    if not c.wedges:
        out.append(Text(tr("No wedges form"), strong=True))
    return out


def _general(c: _Context) -> tuple:
    tr, e, s = c.tr, c.excavation, c.settings
    rows = [(tr("Tunnel Axis Trend"), c.w(e["trend"], "angle"))]
    if s["mode"] == "shaft":
        rows.append((tr("Tunnel Axis Plunge"), tr("90° (vertical shaft: the trend orients the section)")))
    else:
        rows.append((tr("Tunnel Axis Plunge"), c.w(e["plunge"], "angle")))
    rows.append((tr("Tunnel Length"), c.w(e["length"]["value"], "length") if e["length"]["on"] else tr("Not limited")))
    rows.append((tr("Design Factor of Safety"), f"{s['design_fs']:.3f}"))
    standard = s["design_standard"]
    name = tr(STANDARD_TEXTS[standard["name"]]) if standard.get("predefined") else standard["name"]
    rows.append((tr("Design Standard"), name))
    rows += [(tr("Unit Weight of Rock"), c.w(e["unit_weight"]["rock"], "unit_weight")),
             (tr("Unit Weight of Water"), c.w(e["unit_weight"]["water"], "unit_weight"))]
    size = e["minimum_size"]
    rows.append((tr("Minimum Wedge Size"), tr("Not used") if not size["on"] else tr(
        "Weight {weight}, apex angle {angle}").format(weight=c.w(size["weight"], "force"),
                                                      angle=c.w(size["apex_angle"], "angle"))))
    # spec 003, decision 20 (R01-04): it always acts
    rows.append((tr("Negligible Wedges"), tr("Smaller than {volume}").format(volume=c.w(e["negligible_volume"], "volume"))))
    blocks = [Pairs(tuple(rows))]
    if standard["name"] != "none":
        from ogr_coreblock.design import FACTORS

        factors = standard.get("factors") or []
        blocks.append(Grid((tr("Group"), tr("Partial Factor"), tr("Symbol"), tr("Value")),
                           tuple((tr(GROUP_TEXTS[info.group]), tr(FACTOR_TEXTS[info.key]), info.symbol,
                                  f"{value:.3f}") for info, value in zip(FACTORS, factors)),
                           title=tr("Partial factors of the design standard")))
        blocks.append(Note(tr("With a design standard the design factor of safety is an over-design factor")))
    return tuple(blocks)


def _seismic(c: _Context) -> tuple:
    tr, s = c.tr, c.excavation["seismic"]
    rows = [(tr("Seismic Coefficient"), f"{s['coefficient']:.3f}"), (tr("Direction"), tr(SEISMIC_TEXTS[s["direction"]]))]
    if s["direction"] == "local":
        rows.append((tr("Local X, Y, Z"), ", ".join(f"{v:.3f}" for v in s["local"])))
    elif s["direction"] == "north_east_down":
        rows.append((tr("North, East, Down"), ", ".join(f"{v:.3f}" for v in s["north_east_down"])))
    elif s["direction"] == "trend_plunge":
        rows.append((tr("Trend, Plunge"), f"{c.w(s['trend'], 'angle')}, {c.w(s['plunge'], 'angle')}"))
    return (Pairs(tuple(rows)),)


def _section(c: _Context) -> tuple:
    tr = c.tr
    if c.section is None:
        return (Note(say("section.none").render(tr)),)
    vertices = c.section["vertices"]
    blocks = [Grid((tr("Vertex"), "X", "Y"), tuple((str(i + 1), c.w(x, "coordinate"), c.w(y, "coordinate"))
                                                   for i, (x, y) in enumerate(vertices)),
                   title=tr("Opening Section ({count} vertices)").format(count=len(vertices)))]
    b = c.boundaries
    for key, title in (("ground_surface", tr("Ground Surface")), ("truncation_surface", tr("Truncation Surface"))):
        surface = b[key]
        if surface is not None:
            closed = surface.get("closed")
            name = title + (" (" + tr("closed") + ")" if closed else "")
            blocks.append(Grid((tr("Vertex"), "X", "Y"), tuple((str(i + 1), c.w(x, "coordinate"), c.w(y, "coordinate"))
                                                               for i, (x, y) in enumerate(surface["vertices"])),
                               title=name))
    planes = [(tr(title), c.w(b[key]["distance"], "length")) for key, title in (
        ("near_end_plane", "Near End Truncation Plane"), ("far_end_plane", "Far End Truncation Plane"),
        ("ground_plane", "End Ground Plane")) if b[key]["on"]]
    if planes:
        blocks.append(Pairs(tuple(planes), title=tr("Planes, at a distance from their face")))
    return tuple(blocks)


def _joints(c: _Context) -> tuple:
    tr = c.tr
    names = {p["key"]: p["name"] for p in c.joints["properties"]}
    rows = tuple((f"J{i + 1}", c.w(j["dip"], "angle"), c.w(j["dip_direction"], "angle"),
                  written.orientation_text(j["dip"], j["dip_direction"]), names.get(j["property"], j["property"]))
                 for i, j in enumerate(c.joints["joints"]))
    blocks = [Grid((tr("Joint"), tr("Dip"), tr("Dip Direction"), tr("Dip/Dip Direction"), tr("Joint Property")), rows)]
    roles = ", ".join(tr("Joint {role}: J{number}").format(role=k + 1, number=n) for k, n in enumerate(c.combination))
    blocks.append(Text(tr("Joint combination: {roles}").format(roles=roles)))
    return tuple(blocks)


def _property_rows(c: Writer, p: dict) -> list[tuple[str, str]]:
    tr = c.tr
    rows = [(tr("Shear Strength Model"), tr(MODEL_TEXTS[p["model"]]))]
    for (label, quantity), value in zip(PARAMETER_TEXTS[p["model"]], p["parameters"][p["model"]]):
        rows.append((tr(label), c.w(value, quantity) if quantity else f"{value:g}"))
    rows.append((tr("Waviness Angle"), c.w(p["waviness"], "angle")))
    continuity = p["continuity"]
    from ogr_infrablock.core.joints.model import CONTINUITY_TEXTS

    value = tr(CONTINUITY_TEXTS[continuity["type"]])
    if continuity["type"] != "infinite":
        value += " " + c.w(continuity["value"], "length")
    rows.append((tr("Continuity"), value))
    from ogr_infrablock.core.water.model import TYPE_TEXTS as WATER_TYPES

    rows.append((tr("Water Pressure"), tr(WATER_TYPES[p["water"]["type"]])))
    return rows


def _properties(c: _Context) -> tuple:
    used_keys = {j["property"] for j in c.joints["joints"]}
    return tuple(Pairs(tuple(_property_rows(c, p)), title=p["name"]) for p in c.joints["properties"]
                 if p["key"] in used_keys)


def _water(c: _Context) -> tuple:
    tr = c.tr
    blocks = []
    for p in c.properties_of_combination():
        water = p["water"]
        if water["type"] == "none":
            continue
        from ogr_infrablock.core.water.model import TYPE_TEXTS as WATER_TYPES

        rows = [(tr("Type"), tr(WATER_TYPES[water["type"]]))]
        if water["type"] == "constant":
            rows.append((tr("Pressure"), c.w(water["pressure"], "stress")))
        elif water["type"] == "elevation":
            rows.append((tr("Elevation of the phreatic surface"), c.w(water["elevation"], "coordinate")))
        elif water["type"] == "distance":
            rows.append((tr("Distance above the roof end"), c.w(water["distance"], "length")))
        if water.get("zero_on_boundary"):
            rows.append((tr("Zero pressure on the boundary"), tr("Yes")))
        blocks.append(Pairs(tuple(rows), title=p["name"]))
    grid = c.grid
    if grid["points"]:
        from ogr_infrablock.core.water.model import KIND_QUANTITIES

        quantity = KIND_QUANTITIES[grid["kind"]]
        blocks.append(Grid((tr("Point"), "X", "Y", tr(WATER_KIND_TEXTS[grid["kind"]])),
                           tuple((str(i + 1), c.w(pt[0], "coordinate"), c.w(pt[1], "coordinate"), c.w(pt[2], quantity))
                                 for i, pt in enumerate(grid["points"])),
                           title=tr("Water Pressure Grid ({count} points)").format(count=len(grid["points"]))))
        # spec 007, RF-23 (R01-20): how it is interpolated, and whether the excavation drains
        from ogr_infrablock.core.water.model import METHOD_TEXTS

        blocks.append(Pairs(((tr("Interpolation"), tr(METHOD_TEXTS[grid["method"]])),
                             (tr("The excavation drains"), tr("Yes") if grid.get("drained") else tr("No")))))
    return tuple(blocks)


def _stress(c: _Context) -> tuple:
    tr, s = c.tr, c.stress
    from ogr_infrablock.core.stress.model import TYPE_TEXTS as STRESS_TYPES

    rows = [(tr("Type"), tr(STRESS_TYPES[s["type"]]))]
    if s["type"] == "constant":
        k = s["constant"]
        rows += [(tr("Sigma 1"), f"{c.w(k['sigma1'], 'stress')}, {c.w(k['sigma1_trend'], 'angle')}/"
                                 f"{c.w(k['sigma1_plunge'], 'angle')}"),
                 (tr("Sigma 2"), c.w(k["sigma2"], "stress")),
                 (tr("Sigma 3"), f"{c.w(k['sigma3'], 'stress')}, {c.w(k['sigma3_trend'], 'angle')}/"
                                 f"{c.w(k['sigma3_plunge'], 'angle')}")]
    else:
        g = s["gravitational"]
        rows += [(tr("Ground Surface Elevation"), c.w(g["ground_elevation"], "coordinate")),
                 (tr("Trend of the Major Horizontal Stress"), c.w(g["major_trend"], "angle")),
                 (tr("Major Horizontal / Vertical Stress Ratio"), f"{g['major_ratio']:.3f}"),
                 (tr("Minor Horizontal / Vertical Stress Ratio"), f"{g['minor_ratio']:.3f}")]
    rows += [(tr("Poisson's Ratio"), f"{s['poisson']:.3f}"), (tr("Boundary Elements"), str(s["elements"])),
             (tr("Sample Points per Joint Face"), str(s["sample_points"]))]
    return (Pairs(tuple(rows)),)


def _scaling(c: _Context) -> tuple:
    tr = c.tr
    limits = c.scaling["all"]
    rows = []
    for name, label, quantity in (("trace", "Trace Length", "length"), ("persistence", "Persistence", "length")):
        for k, item in enumerate(limits[name]):
            if item["on"]:
                rows.append((tr(label) + f" J{c.combination[k]}", c.w(item["value"], quantity)))
    for name, label, quantity in (("volume", "Volume", "volume"), ("weight", "Weight", "force"),
                                  ("exposed_area", "Excavation Face Area", "area"),
                                  ("apex_height", "Apex Height", "length"), ("z_length", "Wedge z-Length", "length")):
        if limits[name]["on"]:
            rows.append((tr(label), c.w(limits[name]["value"], quantity)))
    if c.excavation["length"]["on"]:
        rows.append((tr("Tunnel Length"), c.w(c.excavation["length"]["value"], "length")))
    blocks = []
    if rows:
        blocks.append(Pairs(tuple(rows), title=tr("Limits for all wedges")))
    if c.scaling["wedges"]:
        blocks.append(Note(tr("Some wedges have limits of their own: see «Scale Wedges...»")))
    finite = [p for p in c.properties_of_combination() if p["continuity"]["type"] != "infinite"]
    if finite:
        from ogr_infrablock.core.joints.model import CONTINUITY_TEXTS

        blocks.append(Pairs(tuple((p["name"], tr(CONTINUITY_TEXTS[p["continuity"]["type"]]) + " " +
                                   c.w(p["continuity"]["value"], "length")) for p in finite),
                            title=tr("Joint continuity")))
    from ogr_infrablock.core.wedges.filters import MODE_TEXTS

    f = c.filter
    if f["modes"]["apply"]:
        left = [tr(text) for key, text in MODE_TEXTS.items() if not f["modes"][key]]
        blocks.append(Text(tr("Failure modes left out: {modes}").format(modes=", ".join(left) or tr("none"))))
    if f["codes"]["apply"]:
        codes = [f"{i:03b}" for i, allowed in enumerate(f["codes"]["allow"]) if not allowed]
        blocks.append(Text(tr("Joint codes left out: {codes}").format(codes=", ".join(codes) or tr("none"))))
    if not blocks:
        blocks.append(Text(tr("Not used")))
    return tuple(blocks)


def _bolt_rows(c: Writer, p: dict) -> list[tuple[str, str]]:
    tr = c.tr
    rows = [(tr("Bolt Type"), tr(BOLT_TYPE_TEXTS[p["type"]]))]
    values = p["parameters"][p["type"]]
    for slot in BOLT_SLOTS[p["type"]]:
        label, quantity = BOLT_PARAMETER_TEXTS[slot]
        value = values[slot]
        rows.append((tr(label), tr("Whole bolt") if value is None else c.w(value, quantity)))
    if p["type"] == "user_defined":
        rows.append((tr("Distance – capacity table"), "; ".join(f"{c.w(d, 'length')}: {c.w(f, 'force')}"
                                                                 for d, f in p["table"]) or "—"))
    rows.append((tr("Bolt Orientation Efficiency"), tr(EFFICIENCY_TEXTS[p["efficiency"]]) if p["use_efficiency"]
                 else tr("Not used")))
    rows.append((tr("Shear Strength"), c.w(values[5], "force") if p["use_shear"] else tr("Not used")))
    return rows


def _bolts(c: _Context) -> tuple:
    keys = _bolt_keys(c)
    return tuple(Pairs(tuple(_bolt_rows(c, p)), title=p["name"]) for p in c.support["bolt_properties"]
                 if p["key"] in keys)


def _shotcrete_rows(c: Writer, p: dict) -> list[tuple[str, str]]:
    tr = c.tr
    return [(tr("Thickness"), c.w(p["thickness"], "length")), (tr("Shear Strength"), c.w(p["strength"], "stress")),
            (tr("Unit Weight"), c.w(p["unit_weight"], "unit_weight"))]


def _shotcrete(c: _Context) -> tuple:
    keys = _shotcrete_keys(c)
    return tuple(Pairs(tuple(_shotcrete_rows(c, p)), title=p["name"])
                 for p in c.support["shotcrete_properties"] if p["key"] in keys)


#: the rows of each kind of property, by the keys of ``core.project.properties.KINDS``
_ROWS_OF = {"joints": _property_rows, "bolts": _bolt_rows, "shotcrete": _shotcrete_rows}


def property_rows(kind: str, prop: dict, units: str, tr: Words = _same) -> list[tuple[str, str]]:
    """The data of a property as the report writes them (label, value with its unit): a joint, bolt or shotcrete one
    (``kind``) as the API gives it, in the system ``units``. Spec 001, RF-38: what the dialog that imports it shows."""

    return _ROWS_OF[kind](Writer(units, tr), prop)


def _orientation(c: _Context, o: dict) -> str:
    tr = c.tr
    kind = o["kind"]
    text = tr(ORIENTATION_KIND_TEXTS.get(kind, kind))
    if kind == "trend_plunge":
        text += f" {c.w(o['trend'], 'angle')}/{c.w(o['plunge'], 'angle')}"
    elif kind == "angle":
        text += f" {c.w(o['angle'], 'angle')}"
    elif kind == "point":
        text += f" ({c.point(o['point'])})"
    return text


def _support(c: _Context) -> tuple:
    tr, s = c.tr, c.support
    bolts = {p["key"]: p["name"] for p in s["bolt_properties"]}
    shotcrete = {p["key"]: p["name"] for p in s["shotcrete_properties"]}
    blocks = []

    def part(items, title, empty, header, row):
        if items:
            blocks.append(Grid(tuple(header), tuple(tuple(row(i, item)) for i, item in enumerate(items)), title=title))
        else:
            blocks.append(Pairs(((title, empty),)))

    part(s["patterns"], tr("Perimeter Bolt Patterns"), tr("No bolt patterns on the perimeter"),
         ["#", tr("Bolt Property"), tr("Length"), tr("In-Plane Spacing"), tr("Out-of-Plane Spacing"),
          tr("Orientation"), tr("From"), tr("To")],
         lambda i, p: [str(i + 1), bolts.get(p["property"], p["property"]), c.w(p["length"], "length"),
                       c.w(p["in_plane_spacing"], "length"), c.w(p["out_of_plane_spacing"], "length"),
                       _orientation(c, p["orientation"]), c.point(p["start"]), c.point(p["end"])])
    part(s["spot_bolts"], tr("Perimeter Spot Bolts"), tr("No spot bolts on the perimeter"),
         ["#", tr("Bolt Property"), tr("Length"), tr("Orientation"), tr("Point")],
         lambda i, p: [str(i + 1), bolts.get(p["property"], p["property"]), c.w(p["length"], "length"),
                       _orientation(c, p["orientation"]), c.point(p["point"])])
    part(s["shotcrete_layers"], tr("Perimeter Shotcrete"), tr("No shotcrete on the perimeter"),
         ["#", tr("Shotcrete Property"), tr("From"), tr("To")],
         lambda i, p: [str(i + 1), shotcrete.get(p["property"], p["property"]), c.point(p["start"]),
                       c.point(p["end"])])
    part(s["pressures"], tr("Perimeter Support Pressure"), tr("No support pressure on the perimeter"),
         ["#", tr("Pressure"), tr("Type"), tr("Where")],
         lambda i, p: [str(i + 1), c.w(p["magnitude"], "stress"), tr("Active") if p["active"] else tr("Passive"),
                       tr("All the perimeter") if p["whole"] else f"{c.point(p['start'])} → {c.point(p['end'])}"])
    end_texts = {"both": tr("Both ends"), "near": tr("Near end"), "far": tr("Far end")}
    part(s["end_patterns"], tr("End Bolt Patterns"), tr("No bolt patterns on the ends"),
         ["#", tr("Bolt Property"), tr("Length"), tr("Horizontal Spacing"), tr("Vertical Spacing"), tr("Ends")],
         lambda i, p: [str(i + 1), bolts.get(p["property"], p["property"]), c.w(p["length"], "length"),
                       c.w(p["horizontal_spacing"], "length"), c.w(p["vertical_spacing"], "length"),
                       end_texts.get(p["ends"], p["ends"])])
    part(s["end_spot_bolts"], tr("End Spot Bolts"), tr("No spot bolts on the ends"),
         ["#", tr("Bolt Property"), tr("Length"), tr("End"), tr("Point")],
         lambda i, p: [str(i + 1), bolts.get(p["property"], p["property"]), c.w(p["length"], "length"),
                       end_texts.get(p["end"], p["end"]), c.point(p["point"])])
    blocks.append(Pairs(((tr("End Shotcrete"), ", ".join(shotcrete.get(k, k) for k in s["end_shotcrete"])
                          or tr("No shotcrete on the ends")),)))
    end = s["end_pressure"]
    blocks.append(Pairs(((tr("End Support Pressure"), (c.w(end["magnitude"], "stress") + ", " +
                                                       (tr("Active") if end["active"] else tr("Passive")))
                          if end["applied"] else tr("No support pressure on the ends")),)))
    return tuple(blocks)


def _wedges(c: _Context, fields_keys: Sequence[str]) -> tuple:
    from ogr_infrablock.api.report.favourable import favourable_rows

    tr = c.tr
    if c.problem:
        return (Note(c.problem),)
    blocks = []
    if c.picked:
        blocks.append(Note(tr("The wedges of the sample picked in the probability view")))
    elif c.probabilistic["type"] == "probabilistic":
        blocks.append(Note(tr("The wedges of the mean values of the probabilistic analysis")))
    if not fields_keys:
        blocks.append(Note(say("report.default_fields").render(tr)))
        fields_keys = DEFAULT_FIELDS
    wedges = c.wedges
    if not wedges:
        blocks.append(Text(tr("No wedges form"), strong=True))
    else:
        items = chosen(fields_keys)
        critical = set(((c.data or {}).get("critical") or {}).values())
        header = ("",) + tuple(written.wedge_title(w, tr) for w in wedges)
        colours = ("",) + tuple(c.colours.get(w["number"], "") for w in wedges)
        strong = frozenset(i + 1 for i, w in enumerate(wedges) if w["number"] in critical)
        extra, raised, notes = favourable_rows(c, wedges)
        rows = []
        for label, item, joint in written.rows_of(items, c.combination, tr):
            if item.quantity is not None:
                label = f"{label} ({unit_systems.symbol(item.quantity, c.units)})"
            cells = []
            for w in wedges:
                text = written.number_text(w, item, c.units, joint, tr)
                if item.key == "fs" and w["number"] in raised:
                    text += " †"
                cells.append(text)
            rows.append((label,) + tuple(cells))
            if item.key == "fs":
                for key, values in extra.items():
                    rows.append((tr(FAVOURABLE_TEXTS[key]),) + tuple(values.get(w["number"], "—") for w in wedges))
        truncated = [written.truncated_text(w, tr) for w in wedges]
        if any(truncated):
            rows.append((tr("Truncated by"),) + tuple(t or "—" for t in truncated))
        # decision 42 (R01-38; spec 008, RF-25, RF-26): the part of the joints that opens with the field stress and its
        # warning, a row of its own only with the stresses, as in «Wedge Information»
        opened = [written.open_area_text(w, tr) for w in wedges]
        if any(opened):
            rows.append((tr("Open Joint Area"),) + tuple(t or "—" for t in opened))
        # decision 40 (R01-17; spec 005, decision 12): the joints whose angle of Barton-Bandis the limit of 70° cut, a
        # row of its own only when it cut some, as in «Wedge Information»
        limited = [written.angle_limited_text(w, tr, cell=True) for w in wedges]
        if any(limited):
            rows.append((tr("Barton-Bandis Angle"),) + tuple(t or "—" for t in limited))
        # decision 41 (R01-06; spec 005, decision 20): where else each wedge is as large and whether its factor of safety
        # depends on it, a row of its own only when some wedge has it, as in «Wedge Information»
        placed = [written.position_text(w, c.units, tr, cell=True) for w in wedges]
        if any(placed):
            rows.append((tr("Position"),) + tuple(t or "—" for t in placed))
        blocks.append(Grid(header, tuple(rows), colours=colours, strong=strong))
        if strong:
            blocks.append(Note(tr("In bold, the wedges of the least factor of safety and of the largest required "
                                  "pressure")))
        blocks += [Note(n) for n in notes]
    not_formed = (c.data or {}).get("not_formed") or []
    if not_formed:
        blocks.append(Grid((tr("Joint Code"), tr("Why no wedge forms")),
                           tuple((item["code"], said_text(item["reason"], tr)) for item in not_formed),
                           title=tr("Codes that form no wedge")))
    for note in (c.data or {}).get("notes") or []:
        blocks.append(Note(said_text(note, tr)))
    return tuple(blocks)


def _probabilistic(c: _Context) -> tuple:
    tr, g = c.tr, c.probabilistic
    from ogr_infrablock.core.probabilistic.analysis import KEY as PKEY

    p = g["probabilistic"]
    state = c.document.state_of(PKEY)
    result = c.document.results.get(PKEY)
    data = result.data if result is not None and state.value == "current" else None
    method = {"latin_hypercube": tr("Latin Hypercube"), "monte_carlo": tr("Monte Carlo")}[p["method"]]
    rows = [(tr("Sampling Method"), method), (tr("Number of Samples"), str(p["samples"])),
            (tr("Seed Used"), str(data["seed"]) if data else (tr("Random") if p["seed"]["random"] else str(
                p["seed"]["value"]))),
            (tr("Location Dependent Scaling"), tr("Yes") if p["location_scaling"] else tr("No")),
            (tr("Compute All Joint Combinations"), tr("Yes") if p["all_combinations"] else tr("No"))]
    blocks = [Pairs(tuple(rows))]
    variables = []
    for column in g["columns"]:
        dist = column.get("distribution")
        if dist is None:
            continue
        mean, std, low, high = (list(dist["params"]) + [0.0] * 4)[:4]
        variables.append((text_of(column["text"], tr), tr(DISTRIBUTION_TEXTS.get(dist["kind"], dist["kind"])),
                          c.w(mean, column.get("quantity")), c.w(std, column.get("quantity")),
                          c.w(low, column.get("quantity")), c.w(high, column.get("quantity"))))
    for i, joint in enumerate(c.joints["joints"]):
        if joint.get("dispersion") is not None:
            variables.append((f"J{i + 1}", tr("Fisher"), written.orientation_text(joint["dip"], joint["dip_direction"]),
                              f"{joint['dispersion']:g}", "—", "—"))
    if variables:
        blocks.append(Grid((tr("Variable"), tr("Distribution"), tr("Mean"), tr("Std. Dev. / Dispersion"),
                            tr("Rel. Minimum"), tr("Rel. Maximum")), tuple(variables), title=tr("Random Variables")))
    if data is None:
        blocks.append(Note(tr("The probabilistic analysis has not been computed: compute it (F9)")))
        return tuple(blocks)
    from ogr_infrablock.core.probabilistic import results as summaries

    view = summaries.probability_view(data, "pressure")
    rows = [(str(r["segment"]), str(r["samples"]), str(r["valid"]), str(r["failed"]),
             f"{r['probability_of_failure']:.3f}", f"{r['probability_of_sliding']:.3f}") for r in view["segments"]]
    rows += [(tr("Near End") if end == "near" else tr("Far End"), str(r["samples"]), str(r["valid"]), str(r["failed"]),
              f"{r['probability_of_failure']:.3f}", f"{r['probability_of_sliding']:.3f}")
             for end, r in view["ends"].items()]
    blocks.append(Grid((tr("Segment"), tr("Samples"), tr("Valid"), tr("Failed"), tr("Probability of Failure"),
                        tr("Probability of Sliding")), tuple(rows), title=tr("Probability of failure")))
    blocks.append(Note(tr("A sample fails when its factor of safety is less than the design factor of safety, {fs}")
                       .format(fs=f"{data['design_fs']:.3f}")))
    return tuple(blocks)


def build_report(workspace: Workspace, project_id: str, compute: bool = True, tr: Words = _same,
                 colours: dict | None = None, picked: dict | None = None, images: Sequence[Image] = (),
                 headings: Sequence[str] | None = None, fields: Sequence[str] | None = None) -> Report:
    """RF-2 to RF-8: the report of the project. ``headings`` and ``fields`` default to those of the part ``report``;
    ``colours``: the colour of each wedge by its number (the window's, decision 2); ``picked``: the result of the
    sample picked (spec 012); ``images``: the pictures of the views the window drew (decision 12)."""

    c = _Context(workspace, project_id, compute, tr, colours, picked)
    settings = c.project.section("report")
    shown = tuple(settings.headings if headings is None else headings)
    fields_keys = tuple(settings.fields if fields is None else fields)
    found = used(c, settings.images if not images else [i.title for i in images])
    unused = tuple(k for k in HEADINGS if not found[k])
    builders = {"general": _general, "seismic": _seismic, "section": _section, "joints": _joints,
                "properties": _properties, "water": _water, "stress": _stress, "scaling": _scaling, "bolts": _bolts,
                "shotcrete": _shotcrete, "support": _support, "probabilistic": _probabilistic}
    out, notes = [], []
    for key in HEADINGS:
        if key not in shown or not found[key]:
            continue
        if key == "summary":
            blocks = _summary(c, [k for k in unused if k != "images"])
        elif key == "wedges":
            blocks = _wedges(c, fields_keys)
        elif key == "images":
            if images:
                blocks = tuple(images)
            else:  # decision 12: only the window draws the views
                notes.append(say("report.images_by_window").render(tr))
                blocks = (Note(notes[-1]),)
        else:
            blocks = builders[key](c)
        out.append(Heading(key, tr(TITLES[key]), tuple(blocks)))
    return Report(tr("Analysis Information"), tuple(out), unused, tuple(notes))
