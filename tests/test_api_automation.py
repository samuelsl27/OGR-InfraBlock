# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-17 to RF-23 (decisions 23 to 32): the automation from a spreadsheet through the API."""

from __future__ import annotations

import math
import shutil
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _reference import SHAFT_TUTORIAL, SHAFT_TUTORIAL_JOINTS, SHAFT_TUTORIAL_SECTION
from _wedge_projects import combinations_tutorial, joint_property, project_with, quick_start
from _xlsx_reader import read as read_xlsx

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.automation import wedge_value
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import compute
from ogr_infrablock.core.project.document import Document
from ogr_infrablock.core.project.fingerprint import document_fingerprint
from ogr_infrablock.core.report import xlsx
from ogr_infrablock.core.water.model import WaterPressure
from ogr_infrablock.core.wedges.fields import chosen
from ogr_infrablock.i18n import words


@contextmanager
def _folder():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-automation-"))
    try:
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _open(project) -> tuple[Workspace, str]:
    workspace = Workspace(auto_compute=False)
    return workspace, workspace.add(Document(project))


def _sheet(folder: Path, workspace: Workspace, pid: str, keys, cases, name: str = "cases.xlsx") -> Path:
    """The template of ``keys`` with ``cases`` (rows: name, then a value per key) below its case «Project»."""

    path = folder / name
    call(workspace, "automation_template", project_id=pid, keys=list(keys), path=str(path))
    rows = read_xlsx(path)["Cases"]["rows"] + [list(case) for case in cases]
    path.write_bytes(xlsx.workbook([("Cases", rows)]))
    return path


def _results(path: Path, sheet: str = "Cases") -> tuple[list, list[list]]:
    rows = read_xlsx(path)[sheet]["rows"]
    return rows[0], rows


def test_rf17_the_data_that_vary_with_their_units_and_values_in_those_of_the_project():
    workspace, pid = _open(quick_start().with_units("metric_mpa"))
    found = {v["key"]: v for v in call(workspace, "automation_variables", project_id=pid)["variables"]}
    rock = found["excavation.unit_weight.rock"]
    assert rock["value"] == 27.0 and math.isclose(rock["value_in_units"], 0.027) and rock["unit"] == "MN/m³"
    assert rock["title"] == "Tunnel — Rock Unit Weight" and rock["used"]
    cohesion = found["joints.properties[0].parameters.mohr_coulomb[0]"]
    assert math.isclose(cohesion["value_in_units"], 0.01) and cohesion["unit"] == "MPa"
    assert found["excavation.length.value"]["reason"] == "The tunnel length is not ticked"


def test_rf18_the_template_has_a_column_per_datum_with_its_unit_its_key_and_the_values_of_the_project():
    workspace, pid = _open(quick_start().with_units("metric_mpa"))
    keys = ["excavation.trend", "excavation.unit_weight.rock", "joints.joints[1].dip"]
    with _folder() as folder:
        done = call(workspace, "automation_template", project_id=pid, keys=keys, path=str(folder / "t.xlsx"))
        rows = read_xlsx(folder / "t.xlsx")["Cases"]["rows"]
        assert done["columns"] == keys
        assert rows[0] == ["Case", "Tunnel — Trend (°)", "Tunnel — Rock Unit Weight (MN/m³)", "Joint 2 — Dip (°)"]
        assert rows[1] == ["key", *keys] and rows[2][0] == "Project"
        assert rows[2][1:] == [45.0, 0.027, 60.0]
        call(workspace, "automation_template", project_id=pid, keys=keys[:1], path=str(folder / "t.csv"),
             tr=words("es"))
        text = (folder / "t.csv").read_text(encoding="utf-8").splitlines()
        assert text == ["Caso,Túnel — Dirección (trend) (°)", "clave,excavation.trend", "Proyecto,45.0"]
        for keys_given, code in ((["excavation.nothing"], "automation.unknown_key"), ([], "automation.no_keys_chosen")):
            try:
                call(workspace, "automation_template", project_id=pid, keys=keys_given, path=str(folder / "x.xlsx"))
            except ApiError as error:
                assert error.said.code == code
            else:
                raise AssertionError(keys_given)


def test_rf19_rnf_a_sheet_of_the_axis_from_0_to_90_gives_in_each_row_what_that_axis_gives():
    project = quick_start()
    workspace, pid = _open(project)
    before = document_fingerprint(project), workspace.get(pid).history.steps()
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [[f"T{t}", float(t)] for t in range(0, 91, 10)])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet))
        assert done["cases"] == 11 and done["computed"] == 11 and not done["errors"]
        assert Path(done["output"]) == folder / "cases results" / "cases results.xlsx"
        log = Path(done["log"]).read_text(encoding="utf-8")
        assert log.startswith("No errors found")
        header, rows = _results(Path(done["output"]))
        assert header[:2] == ["Case", "Tunnel — Trend (°)"]
        assert header[2] == "Floor [1] — Factor of Safety" and "Roof [8] — Required Support Pressure (kPa)" in header
        items = chosen(("fs", "required_pressure", "weight", "mode", "apex_height"))
        for row in rows[3:]:
            # by hand: the tutorial with that axis, computed
            alone = project.with_section("excavation", replace(project.section("excavation"), trend=row[1]))
            wedges = {w["number"]: w for w in compute(alone, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]}
            for column, text in enumerate(header[2:], start=2):
                number = int(text.split("[")[1].split("]")[0])
                item = next(i for i in items if f"— {i.text}" in text)
                expected = "N/A" if number not in wedges else wedge_value(wedges[number], item, "metric_kpa")
                assert row[column] == expected, (row[0], text, row[column], expected)
    assert (document_fingerprint(workspace.get(pid).project), workspace.get(pid).history.steps()) == before


def test_rf20_each_cell_wrong_is_said_and_its_row_not_computed_and_empty_rows_and_unused_data_are_noted():
    workspace, pid = _open(quick_start())
    keys = ["excavation.trend", "joints.joints[0].dip", "excavation.length.value"]
    cases = [["good", 30.0, 55.0, 40.0], ["empty", 30.0, None, 40.0], [None, None, None, None],
             ["word", "north", 55.0, 40.0], ["range", 30.0, 95.0, 40.0], ["last", 60.0, 50.0, 40.0]]
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, keys, cases)
        rows = read_xlsx(sheet)["Cases"]["rows"]
        rows[1].append("joints.joints[9].dip")  # a column of a datum the project does not have
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"])
        assert [e["message"] for e in done["errors"]] == ["C5: empty", "B7: not a number (north)",
                                                           "C8: out of range: must be from 0 to 90"]
        notes = [n["message"] for n in done["notes"]]
        assert "E2: the project has no datum «joints.joints[9].dip»: the column is left out" in notes
        assert "D2: Tunnel — Length: the project does not use this datum (The tunnel length is not ticked)" in notes
        assert "Row 6: empty, skipped" in notes
        assert done["cases"] == 6 and done["computed"] == 3  # «Project», «good» and «last»
        log = Path(done["log"]).read_text(encoding="utf-8").splitlines()
        assert log[:4] == ["Errors found: 3", "C5: empty", "B7: not a number (north)",
                           "C8: out of range: must be from 0 to 90"]
        _, out = _results(Path(done["output"]))
        names = [r[0] for r in out[2:]]
        assert names == ["Project", "good", "empty", "word", "range", "last"]  # the empty row is not copied
        by_name = {r[0]: r for r in out[2:]}
        assert all(c == "N/A" for c in by_name["word"][5:]) and isinstance(by_name["good"][5], (float, str))
        # in Spanish, the log of the user's language
        spanish = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"],
                       tr=words("es"), results_folder=str(folder / "es"))
        text = Path(spanish["log"]).read_text(encoding="utf-8").splitlines()
        assert text[:2] == ["Errores encontrados: 3", "C5: vacía"]
        assert "Fila 6: vacía, se salta" in text


def test_rf19_the_results_in_another_sheet_and_a_csv_sheet_and_a_row_without_wedges():
    workspace, pid = _open(quick_start())
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["joints.joints[1].dip_direction"], [["parallel", 30.0]])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), output="sheet", fields=["fs"])
        books = read_xlsx(Path(done["output"]))
        assert list(books) == ["Cases", "Results"]
        results = books["Results"]["rows"]
        assert results[0][0] == "Case" and [r[0] for r in results[1:]] == ["Project", "parallel"]
        parallel = results[2]
        assert all(c == "N/A" for c in parallel[1:]), parallel
        assert [n["message"] for n in done["notes"] if n["code"] == "automation.no_wedges"] == [
            "Row 4: no wedge: Joints 1 and 2 are parallel: they form no wedge"]
        csv_sheet = folder / "cases.csv"
        call(workspace, "automation_template", project_id=pid, keys=["excavation.trend"], path=str(csv_sheet))
        csv_sheet.write_text(csv_sheet.read_text(encoding="utf-8") + "A,50\n", encoding="utf-8")
        done = call(workspace, "automation_run", project_id=pid, sheet=str(csv_sheet), fields=["fs"])
        lines = Path(done["output"]).read_text(encoding="utf-8").splitlines()
        assert lines[0].startswith("Case,Tunnel — Trend (°),Floor [1] — Factor of Safety") and len(lines) == 4
        try:
            call(workspace, "automation_run", project_id=pid, sheet=str(csv_sheet), output="sheet")
        except ApiError as error:
            assert error.said.code == "automation.sheet_needs_xlsx"
        else:
            raise AssertionError("a CSV has one sheet")
        (folder / "nokeys.csv").write_text("Case,Trend\nA,4\n", encoding="utf-8")
        try:
            call(workspace, "automation_run", project_id=pid, sheet=str(folder / "nokeys.csv"))
        except ApiError as error:
            assert error.said.code == "automation.no_key_row"
        else:
            raise AssertionError("a sheet without keys")


def test_rf21_each_case_saved_as_a_project_opens_with_its_values_and_its_results():
    workspace, pid = _open(quick_start())
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [["A/B", 20.0], ["C", 70.0]])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), save_projects=True,
                    results_folder=str(folder / "out"))
        names = [Path(p).name for p in done["projects"]]
        assert names == ["Project [1].ogrib", "A_B [2].ogrib", "C [3].ogrib"]
        loaded = fileformat.from_bytes(fileformat.read_file(Path(done["projects"][2])), ("metric_kpa",))
        assert loaded.project.section("excavation").trend == 70.0
        mine = Document(loaded.project, None, loaded.results)
        assert mine.state_of("wedges").value == "current"


def test_rf23_with_more_than_three_joints_each_case_with_each_combination():
    project = combinations_tutorial()
    workspace, pid = _open(project)
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [["A", 80.0]])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), all_combinations=True,
                    fields=["fs"])
        assert len(done["combinations"]) == 10 and done["computed"] == 20
        header, rows = _results(Path(done["output"]))
        assert header[2] == "Joints"
        cases = rows[2:]
        assert [r[0] for r in cases] == ["Project"] * 10 + ["A"] * 10
        assert [r[2] for r in cases[:3]] == ["1-2-3", "1-2-4", "1-2-5"]
        row = cases[10 + 5]  # «A» with the sixth combination, 1-4-5
        assert row[2] == "1-4-5"
        alone = project.with_section("excavation", replace(project.section("excavation"), trend=80.0))
        alone = alone.with_section("joints", replace(alone.section("joints"), combination=(1, 4, 5)))
        wedges = {w["number"]: w for w in compute(alone, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]}
        for column, text in enumerate(header[3:], start=3):
            number = int(text.split("[")[1].split("]")[0])
            expected = "N/A" if number not in wedges else wedge_value(wedges[number], chosen(("fs",))[0], "metric_kpa")
            assert row[column] == expected, (text, row[column], expected)
    # three joints: the box does nothing (the window greys it)
    workspace, pid = _open(quick_start())
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), all_combinations=True)
        assert done["combinations"] is None and done["computed"] == 1


def test_rf22_with_the_probabilistic_analysis_each_case_is_a_whole_one_with_its_probabilities_of_failure():
    from _wedge_projects import sliding_square, with_probabilistic

    project = with_probabilistic(_with_distribution(sliding_square()), samples=30)
    workspace, pid = _open(project)
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [["B", 50.0]])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"])
        header, rows = _results(Path(done["output"]))
        segments = [h for h in header if h.startswith("Segment ")]
        assert len(segments) == 4 and header[-2:] == ["Near End — Probability of Failure",
                                                      "Far End — Probability of Failure"]
        row = rows[3]
        alone = project.with_section("excavation", replace(project.section("excavation"), trend=50.0))
        from ogr_infrablock.core.probabilistic.results import probability_view

        view = probability_view(compute(alone)["probabilistic"].data, "probability")
        start = header.index(segments[0])
        assert row[start:start + 4] == [s["probability_of_failure"] for s in view["segments"]]
        assert 0.0 < max(row[start:start + 4]) <= 1.0


def _with_distribution(project):
    joints = project.section("joints")
    from ogr_infrablock.core.probabilistic.model import Dist

    prop = joints.properties[0]
    spread = replace(prop, distributions={"friction_angle": Dist("normal", 5.0, 15.0, 15.0)})
    return project.with_section("joints", replace(joints, properties=(spread,)))


#: kN per MN and kPa per MPa: the reference writes MN and MPa
MEGA = 1000.0
#: half a unit of the third decimal it publishes
HALF = 0.0005


def test_criterion_the_shaft_tutorial_by_a_sheet_of_the_phreatic_surface_from_0_to_90_m():
    """Its tutorial of a vertical shaft (decision 3): the shaft 10 m long, the water by the distance above the roof end
    from 0 to 90 m in a sheet; the rows of 0 and 10 m give the numbers it publishes, and every row what the project
    gives with that distance."""

    prop = replace(joint_property("p1", 0.0, 35.0), water=WaterPressure("distance", distance=0.0))
    project = project_with(SHAFT_TUTORIAL_SECTION, [(d, dd, "p1") for d, dd in SHAFT_TUTORIAL_JOINTS],
                           properties=(prop,), mode="shaft", end_wedges=False)
    project = project.with_section("excavation", replace(project.section("excavation"), length_on=True, length=10.0))
    workspace, pid = _open(project.with_units("metric_mpa"))
    fields = ["fs", "resisting_force", "driving_force", "required_pressure", "water_force"]
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["joints.properties[0].water.distance"],
                       [[f"{d} m", float(d)] for d in range(0, 91, 10)])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=fields)
        assert not done["errors"] and done["computed"] == 11
        header, rows = _results(Path(done["output"]))
        by_case = {r[0]: r for r in rows[3:]}
        assert list(by_case) == [f"{d} m" for d in range(0, 91, 10)]

        def value(row, number, text):
            return row[next(i for i, h in enumerate(header) if f"[{number}] — " in h and f"— {text}" in h)]

        for case, distance in ((by_case["0 m"], 0.0), (by_case["10 m"], 10.0)):
            for number, expected in SHAFT_TUTORIAL[(10.0, distance)].items():
                assert abs(value(case, number, "Factor of Safety") - expected["fs"]) <= HALF, (distance, number)
                assert abs(value(case, number, "Resisting Force") - expected["resisting"]) <= HALF
                assert abs(value(case, number, "Driving Force") - expected["driving"]) <= HALF
                assert abs(value(case, number, "Required Support Pressure") - expected["pressure"]) <= HALF
                for joint, force in enumerate(expected["water"], start=1):
                    assert abs(value(case, number, f"Joint Water Force — J{joint}") - force) <= HALF
        # every row: the project computed by hand with its distance
        items = chosen(fields)
        for distance in range(0, 91, 10):
            wet = replace(prop, water=WaterPressure("distance", distance=float(distance)))
            alone = project.with_section("joints", replace(project.section("joints"), properties=(wet,)))
            wedges = {w["number"]: w for w in compute(alone, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]}
            row = by_case[f"{distance} m"]
            assert sorted(wedges) == [2, 4, 5, 7]
            for number, wedge in wedges.items():
                fs = value(row, number, "Factor of Safety")
                assert fs == wedge_value(wedge, items[0], "metric_mpa"), (distance, number)
