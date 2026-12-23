# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The exports of a project (spec 014, RF-10 to RF-14; decisions 16 to 24).

Every file is written atomically (spec 001, RF-10): a file another program has open cannot be replaced, the old one
stays as it was and the message says so (decision 24).
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Callable, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.report import fields as written
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.project.fileformat import write_file
from ogr_infrablock.core.report import xlsx
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS, FIELDS, chosen


def write_out(path: Path, data: bytes) -> None:
    """Write ``data`` to ``path`` atomically; a file that cannot be replaced (open in another program, read-only)
    says so by its name (decision 24)."""

    path = Path(path)
    try:
        write_file(path, data)
    except ProjectError as error:
        cause = error.__cause__
        if isinstance(cause, PermissionError):
            raise ProjectError(say("export.locked", name=path.name)) from cause
        raise


# ------------------------------------------------------------ the table of the wedges (RF-10)

Words = Callable[[str], str]
#: decision 16, 17: what each export writes, by the suffix of its file
TABLE_SUFFIXES = (".csv", ".xlsx")


def _same(text: str) -> str:
    return text


def _suffix(path: Path, allowed: Sequence[str]) -> str:
    suffix = Path(path).suffix.lower()
    if suffix not in allowed:
        raise ApiError(say("export.suffix", name=Path(path).name, suffixes=", ".join(allowed)))
    return suffix


def _fields(workspace: Workspace, project_id: str, fields) -> tuple:
    """The fields of «report» (the part ``report``, the default ones when it has none), «all», or those named."""

    if fields == "all":
        return FIELDS
    if fields == "report" or fields is None:
        keys = workspace.get(project_id).project.section("report").fields or DEFAULT_FIELDS
    else:
        from ogr_infrablock.core.report.model import read_report

        keys = read_report({"headings": [], "fields": list(fields), "images": []}, "export").fields
    return chosen(keys)


def wedge_table(workspace: Workspace, project_id: str, fields="report", compute: bool = True,
                tr: Words = _same) -> tuple[list[str], list[list[str]]]:
    """RF-10 (decisions 2, 3, 23): the header and one row per valid wedge: its name and number, then each field (a
    field of a joint, one column per joint), written as the list of wedges writes it without the unit, which is in the
    header."""

    from ogr_infrablock.api.ops.wedges import wedges_data

    data = wedges_data(workspace, project_id, compute)
    units = workspace.get(project_id).project.units
    combination = tuple(data.get("combination") or (1, 2, 3))
    items = _fields(workspace, project_id, fields)
    columns = []
    for item in items:
        if item.per_joint:
            columns += [(item, k, combination[k]) for k in range(3)]
        else:
            columns.append((item, None, None))
    header = [tr("Wedge")] + [written.header_text(item, units, number, tr) for item, _k, number in columns]
    rows = [[written.wedge_title(w, tr)] + [written.number_text(w, item, units, k, tr) for item, k, _n in columns]
            for w in data["wedges"] if w.get("valid")]
    return header, rows


def _csv(header: list[str], rows: list[list[str]]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


def wedges_export(workspace: Workspace, project_id: str, path: str | Path, fields="report", compute: bool = True,
                  tr: Words | None = None) -> dict:
    """RF-10: the table of the wedges (the data of the report, «all» or those named) to ``path``: CSV (commas, a
    decimal point, UTF-8: decision 16) or a spreadsheet (.xlsx: decision 17), by its suffix."""

    tr = tr or _same
    suffix = _suffix(Path(path), TABLE_SUFFIXES)
    header, rows = wedge_table(workspace, project_id, fields, compute, tr)
    if not rows:
        raise ApiError(say("export.no_wedges"))
    if suffix == ".csv":
        data = _csv(header, rows).encode("utf-8")
    else:
        data = xlsx.workbook([(tr("Wedges"), [header] + [[r[0]] + [xlsx.number_or_text(c) for c in r[1:]]
                                                          for r in rows])])
    write_out(Path(path), data)
    return {"project_id": project_id, "path": str(path), "wedges": len(rows), "columns": len(header)}


# ------------------------------------------------------------ the workbook of the project (RF-11)


def _block_rows(block) -> list[list]:
    """A block of the report as rows of a sheet (decision 18): a table of pairs, a label and its value; a grid, its
    header and its rows; a text or a note, a row of one cell. Numbers as numbers."""

    from ogr_infrablock.api.report.document import Grid, Note, Pairs, Text

    rows: list[list] = []
    if getattr(block, "title", ""):
        rows.append([block.title])
    if isinstance(block, Pairs):
        rows += [[label, xlsx.number_or_text(value)] for label, value in block.rows]
    elif isinstance(block, Grid):
        rows.append(list(block.header))
        rows += [[row[0]] + [xlsx.number_or_text(c) for c in row[1:]] for row in block.rows]
    elif isinstance(block, (Text, Note)):
        rows.append([block.text])
    return rows


def _heading_rows(report, keys: Sequence[str]) -> list[list]:
    rows: list[list] = []
    for key in keys:
        heading = report.heading(key)
        if heading is None:
            continue
        if rows:
            rows.append([])
        rows.append([heading.title])
        for block in heading.blocks:
            rows += _block_rows(block)
    return rows


def workbook_export(workspace: Workspace, project_id: str, path: str | Path, compute: bool = True,
                    tr: Words | None = None) -> dict:
    """RF-11 (decision 18): the workbook of the project in a spreadsheet: «Summary» (the summary, the general data, the
    seismic force, the section), «Joints» (joints, properties, water), «Field Stress», «Support», «Scaling and
    Filters» and «Probabilistic Analysis» when the project uses them, «Wedges» (every datum of every wedge) and one
    sheet per wedge. The same function the batch calculation of spec 015 will call."""

    from ogr_infrablock.api.ops.wedges import wedges_data
    from ogr_infrablock.api.report.content import build_report, said_text

    tr = tr or _same
    _suffix(Path(path), (".xlsx",))
    report = build_report(workspace, project_id, compute=compute, tr=tr,
                          headings=[k for k in ("summary", "general", "seismic", "section", "joints", "properties",
                                                "water", "stress", "scaling", "bolts", "shotcrete", "support",
                                                "probabilistic")])
    sheets = [(tr("Summary"), _heading_rows(report, ("summary", "general", "seismic", "section"))),
              (tr("Joints"), _heading_rows(report, ("joints", "properties", "water")))]
    for title, keys in (("Field Stress", ("stress",)), ("Support", ("bolts", "shotcrete", "support")),
                        ("Scaling and Filters", ("scaling",)), ("Probabilistic Analysis", ("probabilistic",))):
        rows = _heading_rows(report, keys)
        if rows:
            sheets.append((tr(title), rows))
    try:
        data = wedges_data(workspace, project_id, compute)
    except ApiError:
        data = {"wedges": []}
    # decision 43 (R01-24, RF-1): which of the values of the sheets of the wedges are characteristic
    said = [said_text(note, tr) for note in data.get("notes") or [] if note["code"].startswith("design.")]
    if said:
        sheets[0][1].extend([[], *([text] for text in said)])
    wedges = [w for w in data.get("wedges", []) if w.get("valid")]
    if wedges:
        header, rows = wedge_table(workspace, project_id, "all", compute, tr)
        sheets.append((tr("Wedges"), [header] + [[r[0]] + [xlsx.number_or_text(c) for c in r[1:]] for r in rows]))
        units = workspace.get(project_id).project.units
        combination = tuple(data.get("combination") or (1, 2, 3))
        for w in wedges:
            rows = [[tr("Datum"), tr("Value")]]
            for label, item, joint in written.rows_of(FIELDS, combination, tr):
                unit = unit_systems.symbol(item.quantity, units) if item.quantity else ""
                rows.append([f"{label} ({unit})" if unit else label,
                             xlsx.number_or_text(written.number_text(w, item, units, joint, tr))])
            sheets.append((written.wedge_title(w, tr), rows))
    write_out(Path(path), xlsx.workbook(sheets))
    names: list[str] = []
    for name, _rows in sheets:
        names.append(xlsx.sheet_name(name, names))
    return {"project_id": project_id, "path": str(path), "sheets": names}


# ------------------------------------------------------------ the 3D DXF (RF-12, RF-13)

#: decision 20: the coordinates of the 3D DXF
COORDINATES = ("local", "global")


def dxf3d_export(workspace: Workspace, project_id: str, path: str | Path, coordinates: str = "local",
                 wedges="all", bolts: str = "crossing", failure: str | None = None, colours: dict | None = None,
                 compute: bool = True) -> dict:
    """RF-12, RF-13 (decisions 19 to 21): the excavation, its surfaces, the wedges and the bolts shown to a DXF R12 at
    ``path``, each in its layer: ``coordinates`` «local» (the section in XY, the axis along Z) or «global» (East,
    North, up); ``wedges``, a visibility of the 3D views («all», «perimeter», «end», «below_design», «none») or the
    numbers of the wedges; ``bolts``, that of the designers («crossing», «all», «none») and ``failure``, a mode of
    failure of the bolts shown; ``colours``, the colour of each wedge by its number (the window's)."""

    from ogr_infrablock.api.ops.wedges import wedges_data
    from ogr_infrablock.core.messages import FieldError
    from ogr_infrablock.core.views.dxf3d import scene_layers, write_dxf3d
    from ogr_infrablock.core.views.scene import build_scene
    from ogr_infrablock.core.views.visibility import BOLT_VISIBILITY, WEDGE_VISIBILITY, bolt_shown, wedge_shown

    _suffix(Path(path), (".dxf",))
    if coordinates not in COORDINATES:
        raise FieldError("field.choice", "coordinates", found=str(coordinates), allowed=", ".join(COORDINATES))
    if bolts not in BOLT_VISIBILITY:
        raise FieldError("field.choice", "bolts", found=str(bolts), allowed=", ".join(BOLT_VISIBILITY))
    document = workspace.get(project_id)
    project = document.project
    data = wedges_data(workspace, project_id, compute) if project.section("section") is not None else None
    scene = build_scene(project, data)
    design_fs = project.section("analysis").design_fs
    if isinstance(wedges, str):
        if wedges not in WEDGE_VISIBILITY or wedges == "chosen":
            raise FieldError("field.choice", "wedges", found=wedges, allowed=", ".join(
                v for v in WEDGE_VISIBILITY if v != "chosen") + ", [numbers]")
        shown = {w.number for w in scene.wedges if wedge_shown(w, wedges, (), design_fs)}
    else:
        shown = {int(n) for n in wedges}
    layers = scene_layers(scene, shown, [b for b in scene.bolts if bolt_shown(b, bolts, failure)], colours)
    text = write_dxf3d(layers, scene.frame if coordinates == "local" else None)
    write_out(Path(path), text.encode("ascii"))
    return {"project_id": project_id, "path": str(path), "coordinates": coordinates,
            "layers": [layer.name for layer in layers],
            "faces": sum(len(layer.faces) for layer in layers), "lines": sum(len(layer.lines) for layer in layers)}


# ------------------------------------------------------------ the data for other programs of the suite (RF-14)

#: decision 22: the name and the version of the format of exchange
EXCHANGE_FORMAT, EXCHANGE_VERSION = "ogr-block-exchange", 1
#: the names of the parameters of each strength model in the file of exchange (OGR-CoreBlock 005)
EXCHANGE_PARAMETERS = {"mohr_coulomb": ("cohesion", "friction_angle", "tensile_strength"),
                       "barton_bandis": ("jrc", "jcs", "residual_friction_angle"),
                       "power_curve": ("a", "b", "cohesion", "d")}


def exchange_data(workspace: Workspace, project_id: str) -> dict:
    """RF-14 (decision 22): the data of the project another program of the suite can rebuild it from, «ogr-block-
    exchange» version 1, in internal units (m, kN, kPa, kN/m³, degrees) written in the file::

        {"format": "ogr-block-exchange", "version": 1, "program": "OGR InfraBlock …", "ogr_coreblock": "…",
         "units": {...}, "excavation": {"mode", "trend", "plunge", "length", "section": [[x, y], …]},
         "unit_weight": {"rock", "water"}, "joints": [{"number", "dip", "dip_direction", "property"}, …],
         "combination": [i, j, k], "properties": [{"key", "name", "model", "parameters": {…}, "waviness"}, …],
         "design": {"factor_of_safety", "standard", "factors": [15 numbers]}}

    ``length`` is None when the tunnel length does not limit the wedges; the section is local (x, y) and the axis
    orients it (spec 003); ``factors``, the partial factors of OGR-CoreBlock C-009 in their order."""

    import ogr_coreblock

    import ogr_infrablock
    from ogr_infrablock.api.ops import call

    def get(name: str) -> dict:
        return call(workspace, name, project_id=project_id)

    settings, excavation, joints = get("settings_get"), get("excavation_get"), get("joints_get")["joints"]
    section = get("section_get")["section"]
    return {
        "format": EXCHANGE_FORMAT, "version": EXCHANGE_VERSION,
        "program": f"OGR InfraBlock {ogr_infrablock.__version__}", "ogr_coreblock": ogr_coreblock.__version__,
        "units": {"length": "m", "force": "kN", "stress": "kPa", "unit_weight": "kN/m3", "angle": "degree"},
        "excavation": {"mode": settings["mode"], "trend": excavation["axis"]["trend"],
                       "plunge": excavation["axis"]["plunge"],
                       "length": excavation["length"]["value"] if excavation["length"]["on"] else None,
                       "section": [list(v) for v in section["vertices"]] if section else []},
        "unit_weight": dict(excavation["unit_weight"]),
        "joints": [{"number": i + 1, "dip": j["dip"], "dip_direction": j["dip_direction"], "property": j["property"]}
                   for i, j in enumerate(joints["joints"])],
        "combination": list(joints["combination"]),
        "properties": [{"key": p["key"], "name": p["name"], "model": p["model"],
                        "parameters": dict(zip(EXCHANGE_PARAMETERS[p["model"]], p["parameters"][p["model"]])),
                        "waviness": p["waviness"]} for p in joints["properties"]],
        "design": {"factor_of_safety": settings["design_fs"], "standard": settings["design_standard"]["name"],
                   "factors": list(settings["design_standard"]["factors"])},
    }


def exchange_export(workspace: Workspace, project_id: str, path: str | Path) -> dict:
    """RF-14: :func:`exchange_data` to a JSON file at ``path`` (UTF-8, indented by 2)."""

    import json

    _suffix(Path(path), (".json",))
    data = exchange_data(workspace, project_id)
    write_out(Path(path), (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    return {"project_id": project_id, "path": str(path), "format": EXCHANGE_FORMAT, "version": EXCHANGE_VERSION}
