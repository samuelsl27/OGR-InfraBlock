# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: the exports of a project (RF-10 to RF-14; decisions 16 to 24, 31 to 34), without a window."""

from __future__ import annotations

import csv
import io
import os
import tempfile
from pathlib import Path

from _reference import QUICK_START_WEDGES
from _rule9_files import problems
from _wedge_projects import quick_start
from _xlsx_reader import read

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.report import fields as written
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project.compute import compute
from ogr_infrablock.core.project.document import Document
from ogr_infrablock.core.wedges.fields import FIELDS


def _open(project=None):
    workspace = Workspace()
    return workspace, workspace.add(Document(project if project is not None else quick_start()))


def _folder():
    return tempfile.TemporaryDirectory(prefix="ogr-infrablock-export-")


def test_the_operations_are_in_the_table():
    assert {"wedges_export", "workbook_export"} <= set(OPERATIONS)


# ------------------------------------------------------------ T13: the table of the wedges (RF-10)


def test_rf10_rnf_the_csv_has_the_numbers_of_the_list_and_the_units_in_the_header():
    workspace, pid = _open()
    with _folder() as folder:
        path = Path(folder) / "wedges.csv"
        done = call(workspace, "wedges_export", project_id=pid, path=str(path), fields="all")
        assert done["wedges"] == 6 and done["columns"] == 1 + 18 + 6 * 3
        rows = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8"))))
    header, body = rows[0], rows[1:]
    assert header[:4] == ["Wedge", "Factor of Safety", "Wedge Volume (m³)", "Wedge Weight (kN)"]
    assert "Joint Area — J2 (m²)" in header and "Apex Angle (°)" in header
    assert [r[0] for r in body] == ["Floor [1]", "Lower Right [3]", "Lower Left [6]", "Roof [8]", "Near End [9]",
                                    "Far End [10]"]
    # decision 32: every cell is the text of the list of wedges (spec 005) without its unit
    wedges = [w for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"] if w["valid"]]
    columns = []
    for item in FIELDS:
        columns += [(item, k) for k in range(3)] if item.per_joint else [(item, None)]
    for row, wedge in zip(body, wedges):
        for cell, (item, joint) in zip(row[1:], columns):
            text = written.value_text(wedge, item, "metric_kpa", joint)
            symbol = unit_systems.symbol(item.quantity, "metric_kpa") if item.quantity else ""
            assert cell == (text[: -len(symbol)].rstrip() if symbol and text.endswith(symbol) else text)
    # the weight of the roof wedge [8] of the reference (MN) in kN, two decimals
    assert body[3][3] == f"{QUICK_START_WEDGES[8]['weight'] * 1000:.2f}"


def test_rf10_the_spreadsheet_has_the_same_numbers_as_numbers():
    workspace, pid = _open()
    call(workspace, "report_set", project_id=pid, fields=["fs", "weight", "mode", "area"])
    with _folder() as folder:
        csv_path, xlsx_path = Path(folder) / "w.csv", Path(folder) / "w.xlsx"
        call(workspace, "wedges_export", project_id=pid, path=str(csv_path))
        call(workspace, "wedges_export", project_id=pid, path=str(xlsx_path))
        rows = list(csv.reader(io.StringIO(csv_path.read_text(encoding="utf-8"))))
        sheet = read(xlsx_path)["Wedges"]
        assert problems(Path(folder)) == []
    # the fields of the report, in their order
    assert rows[0] == ["Wedge", "Factor of Safety", "Wedge Weight (kN)", "Failure Mode", "Joint Area — J1 (m²)",
                       "Joint Area — J2 (m²)", "Joint Area — J3 (m²)"]
    assert sheet["rows"][0] == rows[0] and sheet["bold"] == {(0, c) for c in range(7)}
    for text_row, sheet_row in zip(rows[1:], sheet["rows"][1:]):
        for text, value in zip(text_row, sheet_row):
            assert (value == float(text)) if isinstance(value, float) else (value == text), (text, value)
    assert sheet["rows"][1][1] == "Stable" and sheet["rows"][4][1] == 0.0 and sheet["rows"][4][2] == 1056.99


def test_rf10_a_wrong_suffix_no_wedges_or_a_locked_file_say_so_and_lose_nothing():
    workspace, pid = _open()
    with _folder() as folder:
        try:
            call(workspace, "wedges_export", project_id=pid, path=str(Path(folder) / "w.ods"))
        except ApiError as error:
            assert error.said.code == "export.suffix"
        else:
            raise AssertionError("an .ods was accepted")
        # decision 24: a file that cannot be replaced keeps what it had
        path = Path(folder) / "w.csv"
        path.write_text("before\n", encoding="utf-8")
        os.chmod(path, 0o444)
        try:
            call(workspace, "wedges_export", project_id=pid, path=str(path))
        except ProjectError as error:
            assert error.said.code == "export.locked" and "w.csv" in error.said.english
        else:
            raise AssertionError("a read-only file was replaced")
        finally:
            os.chmod(path, 0o666)
        assert path.read_text(encoding="utf-8") == "before\n"
    project = quick_start().with_section("section", None)
    workspace, pid = _open(project)
    try:
        call(workspace, "wedges_export", project_id=pid, path="nowhere.csv")
    except (ApiError, ProjectError):
        pass
    else:
        raise AssertionError("a project without wedges was exported")


# ------------------------------------------------------------ T14: the workbook of the project (RF-11)


def test_rf11_the_workbook_has_the_data_the_table_and_a_sheet_per_wedge():
    workspace, pid = _open()
    with _folder() as folder:
        path = Path(folder) / "project.xlsx"
        done = call(workspace, "workbook_export", project_id=pid, path=str(path))
        book = read(path)
        assert problems(Path(folder)) == []
    assert done["sheets"] == list(book)
    assert list(book) == ["Summary", "Joints", "Wedges", "Floor (1)", "Lower Right (3)", "Lower Left (6)", "Roof (8)",
                          "Near End (9)", "Far End (10)"]
    summary = book["Summary"]["rows"]
    assert summary[0] == ["Project Summary"] and ["Analysis Mode", "Tunnel"] in summary
    assert ["Design Factor of Safety", 1.0] in summary and ["General Input Data"] in summary
    joints = book["Joints"]["rows"]
    assert ["J1", "60.00°", "30.00°", "60/030", "rough"] in joints
    wedges = book["Wedges"]["rows"]
    assert len(wedges) == 7 and len(wedges[0]) == 1 + 18 + 18
    roof = dict((r[0], r[1]) for r in book["Roof (8)"]["rows"][1:])
    assert roof["Factor of Safety"] == 0.0 and roof["Wedge Weight (kN)"] == 1056.99
    assert roof["Joint Area — J2 (m²)"] == round(QUICK_START_WEDGES[8]["area"][1], 2)
    assert roof["Failure Mode"] == "Falling"
    # the support and the field stress get their sheets when the project uses them
    call(workspace, "support_add", project_id=pid, kind="pressures", item={"whole": True, "magnitude": 5.0})
    with _folder() as folder:
        path = Path(folder) / "project.xlsx"
        call(workspace, "workbook_export", project_id=pid, path=str(path))
        assert "Support" in read(path)


# ------------------------------------------------------------ T16: the 3D DXF (RF-12, RF-13)

import numpy as np  # noqa: E402

from _wedge_projects import ground_tutorial, scaling_tutorial  # noqa: E402


def _read_dxf(path: Path) -> dict:
    """A DXF read for the test, independent of the writer (decision 33): its pairs «group code / value», the layers
    of its table with their colour, and per layer its 3DFACE (the distinct corners of each) and its LINE."""

    lines = path.read_text(encoding="ascii").splitlines()
    pairs = [(int(lines[i].strip()), lines[i + 1]) for i in range(0, len(lines) - 1, 2)]
    out = {"layers": {}, "faces": {}, "lines": {}, "version": None}
    i = 0
    while i < len(pairs):
        code, value = pairs[i]
        if code == 9 and value == "$ACADVER":
            out["version"] = pairs[i + 1][1]
        if code == 0 and value in ("LAYER", "3DFACE", "LINE"):
            j, fields = i + 1, {}
            while j < len(pairs) and pairs[j][0] != 0:
                fields[pairs[j][0]] = pairs[j][1]
                j += 1
            if value == "LAYER":
                out["layers"][fields[2]] = int(fields[62])
            elif value == "3DFACE":
                corners = [tuple(float(fields[c + k]) for c in (10, 20, 30)) for k in range(4)]
                distinct = [p for n, p in enumerate(corners) if p not in corners[:n]]
                out["faces"].setdefault(fields[8], []).append(np.array(distinct))
            else:
                out["lines"].setdefault(fields[8], []).append(
                    (np.array([float(fields[c]) for c in (10, 20, 30)]), np.array([float(fields[c]) for c in (11, 21, 31)])))
            i = j
            continue
        i += 1
    return out


def _volume(triangles) -> float:
    """The volume of a closed surface of triangles turned outwards (the divergence theorem)."""

    return sum(float(np.dot(t[0], np.cross(t[1], t[2]))) for t in triangles) / 6.0


def _export(project, name="w.dxf", **arguments):
    workspace, pid = _open(project)
    with _folder() as folder:
        path = Path(folder) / name
        done = call(workspace, "dxf3d_export", project_id=pid, path=str(path), **arguments)
        dxf = _read_dxf(path)
        assert problems(Path(folder)) == []
    return workspace, pid, done, dxf


def test_rf12_rnf_each_wedge_in_its_layer_with_the_volume_of_the_reference():
    workspace, pid, done, dxf = _export(quick_start())
    assert dxf["version"] == "AC1009"
    assert done["layers"] == ["EXCAVATION", "WEDGE_1_FLOOR", "WEDGE_3_LOWER_RIGHT", "WEDGE_6_LOWER_LEFT",
                              "WEDGE_8_ROOF", "WEDGE_9_NEAR_END", "WEDGE_10_FAR_END"]
    assert list(dxf["layers"]) == done["layers"] and all(1 <= c <= 255 for c in dxf["layers"].values())
    computed = {w["number"]: w for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]}
    for number, reference in QUICK_START_WEDGES.items():
        layer = next(name for name in dxf["faces"] if name.startswith(f"WEDGE_{number}_"))
        volume = _volume(dxf["faces"][layer])
        # decision 33: the volume of the batch calculation of the reference, 1e-9 relative for the perimeter wedges;
        # its end wedges are a numerical search that stays below the exact volume (spec 005, decision 6: 1e-4), and
        # those of the DXF are those of the result at 1e-9
        rel = 1e-9 if number <= 8 else 1e-4
        assert abs(volume - reference["volume"]) <= rel * reference["volume"], (number, volume, reference["volume"])
        assert abs(volume - computed[number]["volume"]) <= 1e-9 * computed[number]["volume"], number


def test_rf13_local_coordinates_by_default_and_the_global_ones_turned_back_give_them():
    from ogr_infrablock.core.views.scene import build_scene

    project = quick_start()
    _w, _p, _d, local = _export(project)
    _w, _p, done, world = _export(project, coordinates="global")
    assert done["coordinates"] == "global"
    data = compute(project)["wedges"].data
    scene = build_scene(project, data)
    frame = scene.frame
    for layer, faces in world["faces"].items():
        for a, b in zip(faces, local["faces"][layer]):
            assert np.max(np.abs(a @ frame.T - b)) < 1e-9
    # every vertex read is one of its wedge in the scene, 1e-9 m (local: the section in XY, the axis along Z)
    for wedge in scene.wedges:
        layer = next(name for name in local["faces"] if name.startswith(f"WEDGE_{wedge.number}_"))
        mine = wedge.vertices @ frame.T
        for triangle in local["faces"][layer]:
            for point in triangle:
                assert np.min(np.linalg.norm(mine - point, axis=1)) < 1e-9
    excavation = np.vstack(local["faces"]["EXCAVATION"])
    from _reference import QUICK_START_SECTION

    assert min(abs(excavation[:, 0] - QUICK_START_SECTION[0][0]).min(), 1.0) < 1e-9  # the section in local x, y


def test_rf12_what_the_views_show_and_the_bolts_by_their_wedge():
    _w, _p, done, dxf = _export(quick_start(), wedges="perimeter")
    assert [n for n in done["layers"] if n.startswith("WEDGE")] == ["WEDGE_1_FLOOR", "WEDGE_3_LOWER_RIGHT",
                                                                     "WEDGE_6_LOWER_LEFT", "WEDGE_8_ROOF"]
    _w, _p, done, dxf = _export(quick_start(), wedges=[8], bolts="none")
    assert [n for n in done["layers"] if n.startswith("WEDGE")] == ["WEDGE_8_ROOF"]
    workspace, pid = _open(quick_start())
    call(workspace, "support_add", project_id=pid, kind="patterns",
         item={"length": 5.0, "start": [277.5, 306.0], "end": [277.5, 317.0]})
    with _folder() as folder:
        path = Path(folder) / "b.dxf"
        done = call(workspace, "dxf3d_export", project_id=pid, path=str(path), bolts="all")
        dxf = _read_dxf(path)
        crossing = call(workspace, "dxf3d_export", project_id=pid, path=str(path))
    assert "BOLTS" in done["layers"] and any(n.startswith("BOLTS_") for n in done["layers"])
    acting = [n for n in crossing["layers"] if n.startswith("BOLTS")]
    assert acting and "BOLTS" not in acting
    for start, stop in dxf["lines"]["BOLTS"] + [line for n, ls in dxf["lines"].items() if n != "BOLTS" for line in ls]:
        assert np.linalg.norm(stop - start) > 0.0


def test_rf12_truncated_and_scaled_wedges_go_with_their_final_shape():
    # decision 19: the wedge of the result, cut by the ground surface (spec 006) or scaled (spec 010)
    for project in (ground_tutorial(((25.0, 58.2), (70.0, 58.2))), scaling_tutorial(2)):
        wedges = {w["number"]: w for w in compute(project)["wedges"].data["wedges"] if w["valid"]}
        _w, _p, _d, dxf = _export(project)
        for number, wedge in wedges.items():
            layer = next(name for name in dxf["faces"] if name.startswith(f"WEDGE_{number}_"))
            assert abs(_volume(dxf["faces"][layer]) - wedge["volume"]) <= 1e-9 * wedge["volume"], number
        assert any(w.get("truncated_by") for w in wedges.values()) or any(
            w.get("scale_factor", 1.0) < 1.0 for w in wedges.values())
    if "GROUND_SURFACE" not in _export(ground_tutorial(((25.0, 58.2), (70.0, 58.2))))[2]["layers"]:
        raise AssertionError("the ground surface is not exported")


def test_rf12_a_wrong_choice_is_refused_by_its_name():
    from ogr_infrablock.core.messages import FieldError

    workspace, pid = _open()
    for arguments, field_name in (({"coordinates": "utm"}, "coordinates"), ({"wedges": "chosen"}, "wedges"),
                                  ({"bolts": "some"}, "bolts")):
        try:
            call(workspace, "dxf3d_export", project_id=pid, path="x.dxf", **arguments)
        except FieldError as error:
            assert error.path == field_name
        else:
            raise AssertionError(f"{arguments} accepted")


# ------------------------------------------------------------ T17: the data for other programs (RF-14)


def test_rf14_the_json_of_exchange_has_what_rebuilds_the_project():
    import json

    import ogr_coreblock

    from _reference import QUICK_START_SECTION

    workspace, pid = _open()
    with _folder() as folder:
        path = Path(folder) / "cavern.json"
        done = call(workspace, "exchange_export", project_id=pid, path=str(path))
        data = json.loads(path.read_text(encoding="utf-8"))
        assert problems(Path(folder)) == []
    assert done["format"] == "ogr-block-exchange" and done["version"] == 1
    assert data["format"] == "ogr-block-exchange" and data["version"] == 1 and data["ogr_coreblock"] == ogr_coreblock.__version__
    assert data["units"] == {"length": "m", "force": "kN", "stress": "kPa", "unit_weight": "kN/m3", "angle": "degree"}
    assert data["excavation"]["mode"] == "tunnel" and data["excavation"]["trend"] == 45.0
    assert data["excavation"]["length"] is None and data["excavation"]["section"] == [list(v) for v in QUICK_START_SECTION]
    assert data["unit_weight"] == {"rock": 27.0, "water": 9.81}
    assert data["joints"][0] == {"number": 1, "dip": 60.0, "dip_direction": 30.0, "property": "rough"}
    assert data["combination"] == [1, 2, 3]
    assert data["properties"][0]["parameters"] == {"cohesion": 10.0, "friction_angle": 35.0, "tensile_strength": 0.0}
    assert data["design"]["factor_of_safety"] == 1.0 and len(data["design"]["factors"]) == 15
    # the project rebuilt from the file forms the same wedges (what another program would do)
    rebuilt = Workspace()
    other = call(rebuilt, "project_new")["project_id"]
    call(rebuilt, "section_set", project_id=other, vertices=data["excavation"]["section"])
    call(rebuilt, "excavation_set", project_id=other, trend=data["excavation"]["trend"],
         plunge=data["excavation"]["plunge"], rock_unit_weight=data["unit_weight"]["rock"])
    call(rebuilt, "joints_set", project_id=other,
         joints=[{k: j[k] for k in ("dip", "dip_direction", "property")} for j in data["joints"]],
         properties=[{"key": p["key"], "name": p["name"], "model": p["model"],
                      "parameters": {p["model"]: list(p["parameters"].values())}} for p in data["properties"]])
    mine = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    theirs = call(rebuilt, "wedges_get", project_id=other)["wedges"]["wedges"]
    assert [(w["number"], w["fs"]) for w in mine] == [(w["number"], w["fs"]) for w in theirs]
