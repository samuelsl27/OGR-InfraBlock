# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-13 to RF-16 (decisions 18 to 22): the batch calculation through the API."""

from __future__ import annotations

import json
import math
import shutil
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _wedge_projects import combinations_tutorial, quick_start
from _xlsx_reader import read as read_xlsx

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import compute, versions
from ogr_infrablock.i18n import words


@contextmanager
def _folder():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-batch-"))
    try:
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _save(path: Path, project) -> Path:
    """A project saved without results (as a user leaves it before a batch)."""

    path.parent.mkdir(parents=True, exist_ok=True)
    fileformat.write_file(path, fileformat.to_bytes(project, {}, *versions()))
    return path


def _three(folder: Path) -> list[tuple[Path, object]]:
    turned = quick_start()
    turned = turned.with_section("excavation", replace(turned.section("excavation"), trend=80.0))
    return [(_save(folder / "a" / "quick start.ogrib", quick_start()), quick_start()),
            (_save(folder / "a" / "turned.ogrib", turned), turned),
            (_save(folder / "b" / "combinations.ogrib", combinations_tutorial().with_units("metric_mpa")),
             combinations_tutorial().with_units("metric_mpa"))]


def test_rf13_rf14_rf15_rnf_a_batch_of_three_gives_what_computing_each_gives_and_changes_none():
    with _folder() as folder:
        projects = _three(folder)
        before = {p: p.read_bytes() for p, _ in projects}
        done = call(Workspace(), "batch_run", paths=[str(folder / "a"), str(projects[2][0])])
        assert [Path(e["path"]) for e in done["projects"]] == [p for p, _ in projects]
        assert all(e["state"] == "computed" for e in done["projects"])
        assert {p: p.read_bytes() for p, _ in projects} == before  # RF-14: no project changes
        summary = read_xlsx(Path(done["summary"]))
        assert Path(done["summary"]) == folder / "a" / "batch summary.xlsx"
        rows = summary["Batch Compute"]["rows"]
        assert rows[0][:4] == ["Project", "Project File", "State", "Minimum Factor of Safety"]
        by_name = {r[0]: r for r in rows[1:]}
        for path, project in projects:
            entry = next(e for e in done["projects"] if Path(e["path"]) == path)
            workbook = path.parent / path.stem / f"{path.stem}.xlsx"
            assert Path(entry["workbook"]) == workbook and workbook.is_file()
            # by hand: the project computed
            wedges = [w for w in compute(project, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]]
            weakest = min(wedges, key=lambda w: w["fs"])
            heaviest = max((w for w in wedges if math.isfinite(w["required_pressure"])),
                           key=lambda w: w["required_pressure"])
            row = by_name[path.stem]
            assert row[3] == weakest["fs"] and row[4] == f"{weakest['name']} [{weakest['number']}]"
            factor = 1000.0 if project.units == "metric_mpa" else 1.0
            assert math.isclose(row[5], heaviest["required_pressure"] / factor, rel_tol=1e-12)
            assert row[6] == ("MPa" if factor > 1 else "kPa")
            # the workbook is that of spec 014: its sheet of wedges has every wedge computed
            sheets = read_xlsx(workbook)
            assert "Wedges" in sheets and len(sheets["Wedges"]["rows"]) == len(wedges) + 1


def test_rf16_a_project_that_does_not_open_is_noted_with_its_reason_and_the_batch_goes_on():
    with _folder() as folder:
        good = _save(folder / "good.ogrib", quick_start())
        (folder / "broken.ogrib").write_text("{not json", encoding="utf-8")
        later = json.loads(good.read_text(encoding="utf-8"))
        later["format_version"] = 999
        (folder / "later.ogrib").write_text(json.dumps(later), encoding="utf-8")
        done = call(Workspace(), "batch_run", paths=[str(folder)], summary_path=str(folder / "out" / "summary.csv"),
                    tr=words("es"))
        states = {Path(e["path"]).name: e for e in done["projects"]}
        assert {k: v["state"] for k, v in states.items()} == {"broken.ogrib": "not_opened", "good.ogrib": "computed",
                                                             "later.ogrib": "not_opened"}
        assert states["later.ogrib"]["reason"].startswith("El fichero es de la versión 999 del formato")
        text = (folder / "out" / "summary.csv").read_text(encoding="utf-8").splitlines()
        assert text[0].startswith("Proyecto,Fichero del proyecto,Estado,FS mínimo")
        assert any(line.startswith("later,") and "No se abrió" in line for line in text)
        assert not (folder / "broken").exists()


def test_rf13_a_cancelled_batch_writes_its_summary_with_the_rest_not_computed():
    with _folder() as folder:
        projects = _three(folder)
        seen = []
        done = call(Workspace(), "batch_run", paths=[str(p) for p, _ in projects],
                    cancelled=lambda: len(seen) >= 1, progress=lambda d, t: seen.append((d, t)))
        assert seen == [(1, 3)] and done["cancelled"]
        assert [e["state"] for e in done["projects"]] == ["computed", "not_computed", "not_computed"]
        assert Path(done["summary"]).is_file()
        for kwargs, code in (({"paths": [str(folder / "nothing")]}, "file.cannot_read"),
                             ({"paths": []}, "batch.empty"),
                             ({"paths": [str(projects[0][0])], "summary_path": str(folder / "s.txt")}, "export.suffix")):
            try:
                result = call(Workspace(), "batch_run", **kwargs)
            except ApiError as error:
                assert error.said.code == code
            else:
                assert result["projects"][0]["state"] == "not_opened" and code == "file.cannot_read"


def test_decision59_the_summary_is_named_in_the_language_of_the_translator():
    # R01-28, RF-6: «batch summary.xlsx» in Spanish too; in English, as always
    with _folder() as folder:
        path = _save(folder / "a" / "quick start.ogrib", quick_start())
        done = call(Workspace(), "batch_run", paths=[str(path)], tr=words("es"))
        assert Path(done["summary"]) == folder / "a" / "resumen del lote.xlsx"
        done = call(Workspace(), "batch_run", paths=[str(path)], tr=words("en"))
        assert Path(done["summary"]) == folder / "a" / "batch summary.xlsx"
