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
    # the length is not ticked: its value is that of the project (50 m), so it passes in silence (R01-29)
    cases = [["good", 30.0, 55.0, 50.0], ["empty", 30.0, None, 50.0], [None, None, None, None],
             ["word", "north", 55.0, 50.0], ["range", 30.0, 95.0, 50.0], ["last", 60.0, 50.0, 50.0]]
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
        assert not any("does not use this datum" in n for n in notes)  # R01-29: the same value, nothing ignored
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


# ------------------------------------------------------------ Revision 01, R01-29: a value ignored is an error


#: the data its sheet varies, in the order of its columns (B to O)
TUTORIAL_KEYS = ["excavation.trend", "excavation.plunge", "excavation.unit_weight.rock", "joints.joints[0].dip",
                 "joints.joints[0].dip_direction", "joints.joints[1].dip", "joints.joints[1].dip_direction",
                 "joints.joints[2].dip", "joints.joints[2].dip_direction",
                 "joints.properties[0].parameters.mohr_coulomb[0]", "joints.properties[0].parameters.mohr_coulomb[1]",
                 "joints.properties[0].parameters.mohr_coulomb[2]", "joints.properties[0].waviness",
                 "joints.properties[0].water.pressure"]


def _automation_tutorial(water: str = "none"):
    """Its tutorial of deterministic automation (``_reference``), with the water of its property «none» (as a new
    project is born, and as a constant 0 is read) or «constant» (as its base file keeps it), in MPa."""

    from _reference import AUTOMATION_TUTORIAL_JOINTS, AUTOMATION_TUTORIAL_SECTION

    prop = replace(joint_property("p1", 100.0, 35.0), water=WaterPressure(water, pressure=0.0))
    project = project_with(AUTOMATION_TUTORIAL_SECTION, [(d, dd, "p1") for d, dd in AUTOMATION_TUTORIAL_JOINTS],
                           properties=(prop,))
    return project.with_units("metric_mpa")


def _tutorial_sheet(folder: Path, workspace: Workspace, pid: str) -> Path:
    from _reference import AUTOMATION_TUTORIAL_CASES

    return _sheet(folder, workspace, pid, TUTORIAL_KEYS,
                  [[name, *values] for name, values in AUTOMATION_TUTORIAL_CASES.items()])


def test_r01_29_rf1_the_tutorial_with_no_water_rejects_its_three_tunnels_and_says_what_to_turn_on():
    workspace, pid = _open(_automation_tutorial("none"))
    with _folder() as folder:
        sheet = _tutorial_sheet(folder, workspace, pid)
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs", "required_pressure"])
        why = ("Joint Property «p1» — Water Pressure: the project does not use this datum (The water pressure of the "
               "property is of another type): the row is not computed; to use it, choose «Constant» on the page «Water "
               "Pressure» of the property in «Input Data»")
        assert [e["message"] for e in done["errors"]] == [f"O{row}: {why}" for row in (4, 5, 6)]
        assert done["cases"] == 4 and done["computed"] == 1  # «Project» gives the value of the project: in silence
        assert not [n for n in done["notes"] if n["code"] == "automation.unused"]
        log = Path(done["log"]).read_text(encoding="utf-8").splitlines()
        assert log[0] == "Errors found: 3" and log[1] == f"O4: {why}"
        _, rows = _results(Path(done["output"]))
        by_case = {r[0]: r for r in rows[2:]}
        for name in ("Tunnel A", "Tunnel B", "Tunnel C"):
            assert all(c == "N/A" for c in by_case[name][15:]), name
        assert isinstance(by_case["Project"][15], (float, str)) and by_case["Project"][15] != "N/A"
        spanish = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"],
                       tr=words("es"), results_folder=str(folder / "es"))
        text = Path(spanish["log"]).read_text(encoding="utf-8").splitlines()
        assert text[0] == "Errores encontrados: 3"
        assert text[1] == ("O4: Propiedad de junta «p1» — Presión de agua: el proyecto no usa este dato (La presión de "
                           "agua de la propiedad es de otro tipo): la fila no se calcula; para usarlo, elige "
                           "«Constante» en la página «Presión de agua» de la propiedad en «Datos de entrada»")


def test_r01_29_validation_the_tutorial_with_a_constant_water_gives_its_published_results():
    """Rule 1: with the water of its base file, the three tunnels of its sheet give the factors of safety and the
    required pressures it publishes, and each row what computing that tunnel by hand gives."""

    from _reference import AUTOMATION_TUTORIAL_CASES, AUTOMATION_TUTORIAL_RESULTS, INF

    project = _automation_tutorial("constant")
    workspace, pid = _open(project)
    with _folder() as folder:
        sheet = _tutorial_sheet(folder, workspace, pid)
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs", "required_pressure"])
        assert not done["errors"] and done["computed"] == 4
        assert Path(done["log"]).read_text(encoding="utf-8").startswith("No errors found\n")
        header, rows = _results(Path(done["output"]))
        by_case = {r[0]: r for r in rows[3:]}

        def value(row, number, text):
            return row[next(i for i, h in enumerate(header) if f"[{number}] — {text}" in h)]

        for name, wedges in AUTOMATION_TUTORIAL_RESULTS.items():
            for number, (fs, pressure) in wedges.items():
                # the perimeter wedges to rounding; the end wedges to 1e-3, the difference of the area of their
                # face triangle seen in every comparison with the reference (Revision 01, R01-17)
                tolerance = 1e-3 if number in (9, 10) else 1e-9
                got = value(by_case[name], number, "Factor of Safety")
                if fs == INF:
                    assert got == "Stable", (name, number, got)
                else:
                    assert math.isclose(got, fs, rel_tol=tolerance, abs_tol=1e-12), (name, number, got, fs)
                got = value(by_case[name], number, "Required Support Pressure (MPa)")
                assert math.isclose(got, pressure, rel_tol=tolerance, abs_tol=1e-12), (name, number, got, pressure)
        # each row: the tunnel computed by hand
        units = "metric_mpa"
        for name, values in AUTOMATION_TUTORIAL_CASES.items():
            given = {key: value for key, value in zip(TUTORIAL_KEYS, values)}
            from ogr_infrablock.api import units as unit_systems
            from ogr_infrablock.core.automation.variables import apply, variables

            catalogue = {v.key: v for v in variables(project)}
            alone = apply(project, {k: unit_systems.from_units(v, catalogue[k].quantity, units)
                                    if catalogue[k].quantity else v for k, v in given.items()})
            wedges = {w["number"]: w for w in compute(alone, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]}
            for number, wedge in wedges.items():
                assert value(by_case[name], number, "Factor of Safety") == wedge_value(wedge, chosen(("fs",))[0],
                                                                                      units), (name, number)


def test_r01_29_rf2_every_value_not_applied_is_an_error_and_one_equal_to_the_project_passes_in_silence():
    project = quick_start().with_units("metric_mpa")
    joints = project.section("joints")
    damp = replace(joints.properties[0], water=WaterPressure("none", pressure=12.3))  # kPa: 0.0123 MPa in the sheet
    project = project.with_section("joints", replace(joints, properties=(damp,) + joints.properties[1:]))
    workspace, pid = _open(project)
    keys = ["excavation.trend", "excavation.length.value", "joints.properties[0].water.pressure"]
    length = project.section("excavation").length
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, keys, [])
        rows = read_xlsx(sheet)["Cases"]["rows"]
        rows[0] += ["Unknown", "Notes"]
        rows[1] += ["joints.joints[9].dip", None]  # a datum the project does not have, and a column without a key
        rows[2] += [None, None]
        rows += [["same", 30.0, length, 0.0123, None, "as the project"], ["longer", 30.0, length + 5.0, 0.0123, None,
                                                                          None],
                 ["wet", 30.0, length, 0.05, None, None], ["ghost", 30.0, length, 0.0123, 55.0, None]]
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"])
        assert [e["message"] for e in done["errors"]] == [
            "C5: Tunnel — Length: the project does not use this datum (The tunnel length is not ticked): the row is "
            "not computed; to use it, tick «Tunnel Length» in «Input Data»",
            "D6: Joint Property «rough» — Water Pressure: the project does not use this datum (The water pressure of "
            "the property is of another type): the row is not computed; to use it, choose «Constant» on the page "
            "«Water Pressure» of the property in «Input Data»",
            "E7: the project has no datum «joints.joints[9].dip»: the row is not computed"]
        notes = [n["message"] for n in done["notes"]]
        assert "F2: a column without a key: its values are not read" in notes
        assert not any("the column is left out" in n for n in notes)  # it has a value: an error, not a note
        assert done["computed"] == 2  # «Project» and «same»
        log = Path(done["log"]).read_text(encoding="utf-8")
        assert log.startswith("Errors found: 3\n") and "No errors found" not in log
        _, out = _results(Path(done["output"]))
        by_case = {r[0]: r for r in out[2:]}
        assert by_case["same"][6] != "N/A" and all(c == "N/A" for c in by_case["ghost"][6:])
        # the same columns without the rows that change what is not used: nothing is ignored, no error
        rows = rows[:4]
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"],
                    results_folder=str(folder / "clean"))
        assert not done["errors"] and done["computed"] == 2
        assert Path(done["log"]).read_text(encoding="utf-8").startswith("No errors found\n")


def test_r01_29_decision56_with_every_combination_a_joint_out_of_the_one_in_use_is_used():
    project = combinations_tutorial()  # five joints, 1-2-3 in use
    workspace, pid = _open(project)
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["joints.joints[3].dip"], [["steeper", 70.0]])
        alone = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"])
        assert [e["message"] for e in alone["errors"]] == [
            "B4: Joint 4 — Dip: the project does not use this datum (The joint is not in the combination in use): the "
            "row is not computed; to use it, put the joint in the combination in use in «Input Data», or tick «All "
            "joint combinations»"]
        every = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"],
                     all_combinations=True, results_folder=str(folder / "every"))
        assert not every["errors"] and every["computed"] == 20


def test_r01_29_decision58_the_api_gives_what_to_turn_on_and_the_marks_of_every_combination():
    workspace, pid = _open(combinations_tutorial())
    found = {v["key"]: v for v in call(workspace, "automation_variables", project_id=pid)["variables"]}
    length = found["excavation.length.value"]
    assert not length["used"] and length["action"] == "tick «Tunnel Length» in «Input Data»"
    assert length["templates"]["action"]["code"] == "automation.use.length"
    assert found["excavation.trend"]["action"] == "" and found["excavation.trend"]["templates"]["action"] is None
    assert not found["joints.joints[3].dip"]["used"]
    every = {v["key"]: v for v in call(workspace, "automation_variables", project_id=pid,
                                       all_combinations=True)["variables"]}
    assert every["joints.joints[3].dip"]["used"] and every["joints.joints[3].dip"]["action"] == ""
    # the Python client in Spanish translates the message (the texts of the API are English, as «reason»)
    from ogr_infrablock.client import Api

    api = Api(language="es")
    p = api.project_new()["project_id"]
    spanish = {v["key"]: v for v in api.automation_variables(p)["variables"]}["excavation.length.value"]
    assert spanish["templates"]["action"]["message"] == "marca «Longitud del túnel» en «Datos de entrada»"


def test_decision59_the_results_and_the_log_are_named_in_the_language_of_the_translator():
    # R01-28, RF-6: «<sheet> results» and «<sheet> errors.txt» in Spanish too; in English, as always
    project = quick_start()
    workspace, pid = _open(project)
    with _folder() as folder:
        sheet = _sheet(folder, workspace, pid, ["excavation.trend"], [["T0", 0.0]])
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), tr=words("es"))
        assert Path(done["output"]) == folder / "cases resultados" / "cases resultados.xlsx"
        assert Path(done["log"]) == folder / "cases resultados" / "cases errores.txt"
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet))
        assert Path(done["output"]) == folder / "cases results" / "cases results.xlsx"
        assert Path(done["log"]) == folder / "cases results" / "cases errors.txt"
