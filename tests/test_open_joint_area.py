# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, RF-25 and RF-26 (decision 31), and spec 014, decision 42 (R01-38): the part of the joints of a wedge that
opens in tension with the field stress, and the warning above 25 %.

The percentage is checked around a circular tunnel against the stresses of Kirsch (1898) on its joints, and against the
example of the theory manual, whose joints open whole or not at all (rule 1)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _wedge_projects import quick_start, stress_tutorial
from test_stress_opened import TENSION, _by_kirsch, _manual, _tunnel
from test_wedges_stress import MANUAL_TENSOR, _imposed, _roof, _shapes

from ogr_infrablock.api.report.fields import open_area_text, open_warning_text
from ogr_infrablock.core.stress.sampling import joint_samples
from ogr_infrablock.core.wedges.compute import compute_wedges

FIELD = (3000.0, 200.0, 1000.0)
ENGLISH = "{percent} % of its joint area opens in tension: its factor of safety with field stress may be too high."
SPANISH = ("Se abre por tracción el {percent} % del área de sus juntas: su FS con tensiones puede ser demasiado alto. "
           "Diseña con el FS sin tensiones, {fs}.")


def _spanish(text: str) -> str:
    from ogr_ui.i18n import package_translations

    from ogr_infrablock.i18n import spanish

    return {**package_translations("es"), **spanish()}.get(text, text)


def _open_tunnel(only: bool = False, **changes):
    """The tunnel of ``test_stress_opened.py``, whose roof opens; ``only``: only the stressed factor of safety."""

    project = _tunnel(0.0, *FIELD)
    return project.with_section("stress", replace(project.section("stress"), stressed_only=only, **changes))


def _roof_of(result):
    return next(w for w in result.wedges if w.valid and w.name.startswith("Roof"))


# ------------------------------------------------------------ RF-25: the percentage


def test_rf25_the_percentage_around_a_circular_tunnel_is_that_of_the_stresses_of_kirsch():
    for tensile, about in ((0.0, 78.0), (50.0, 73.0), (100.0, 69.0)):
        project = _tunnel(0.0, *FIELD, tensile=tensile)
        roof = _roof_of(compute_wedges(project))
        shape = next(s for s in _shapes(project) if s.number == roof.number)
        _, expected = _by_kirsch(project, roof, shape, FIELD, 0.0, tensile)
        assert abs(100.0 * expected - about) < 1.0, (tensile, expected)
        assert abs(roof.open_joint_area - 100.0 * expected) < 2.0, (tensile, roof.open_joint_area, expected)


def test_rf25_the_joints_of_the_manual_open_whole_or_not_at_all():
    for tensile, percent in ((100.0, 100.0), (200.0, 0.0)):  # 150 kPa of tension
        project = _manual(0.0, tensile=tensile)
        _, result = _imposed(project, _roof(project), TENSION)
        assert abs(result.open_area[0] - percent) < 1e-9, (tensile, result.open_area)


def test_rf25_the_percentage_is_of_the_area_that_gives_no_strength():
    project = _manual(0.0, tensile=100.0)
    shape = _roof(project)
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
    held = samples.centroids[:, 2] > np.median(samples.centroids[:, 2])
    _, result = _imposed(project, shape, np.where(held[:, None, None], MANUAL_TENSOR, TENSION))
    inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=1, keepdims=True)
    closed = result.tensile_resistance[0] / (100.0 * (inward @ result.direction[0]))  # T = σt·A·sin θ
    expected = 100.0 * (1.0 - closed.sum() / shape.size.joint_area.sum())
    assert 10.0 < expected < 90.0 and abs(result.open_area[0] - expected) < 1e-9


def test_rf25_only_the_valid_perimeter_wedges_with_field_stress_have_it():
    assert all(w.open_joint_area is None and not w.open_joint_warning for w in compute_wedges(quick_start()).wedges)
    project = stress_tutorial()
    result = compute_wedges(project.with_section("analysis", replace(project.section("analysis"), end_wedges=True)))
    assert {w.kind for w in result.wedges} == {"perimeter", "end"}
    for wedge in result.wedges:
        assert (wedge.open_joint_area is None) == (wedge.kind == "end" or not wedge.valid), wedge.number
        assert wedge.data()["open_joint_area"] == wedge.open_joint_area


def test_rf25_the_percentage_is_written_without_decimals_and_a_little_is_not_zero():
    roof = _roof_of(compute_wedges(_open_tunnel()))

    def cell(percent):
        return open_area_text(replace(roof, open_joint_area=percent, stress_governs=False).data())

    assert [cell(p) for p in (0.0, 0.3, 0.7, 12.4, 99.8)] == ["0 %", "< 1 %", "1 %", "12 %", "100 %"]
    assert open_area_text(replace(roof, valid=False).data()) == ""


# ------------------------------------------------------------ RF-26: the warning


def test_rf26_a_wedge_warns_above_25_percent_as_written_while_its_stressed_factor_governs():
    roof = _roof_of(compute_wedges(_open_tunnel()))
    assert roof.stress_governs and roof.open_joint_warning and roof.data()["open_joint_warning"] is True
    for percent, warns in ((25.0, False), (25.4, False), (25.6, True), (26.0, True)):
        wedge = replace(roof, open_joint_area=percent)
        assert wedge.open_joint_warning is warns, percent
        assert bool(open_warning_text(wedge.data())) is warns, percent
    assert not replace(roof, stress_governs=False).open_joint_warning
    assert not replace(roof, valid=False).open_joint_warning
    # an infinitely stable wedge with the stresses warns too: it is not known that it is
    assert "Design with" in open_warning_text(replace(roof, fs=math.inf, fs_with_stress=math.inf).data())


def test_rf26_the_warning_gives_the_factor_without_stress_only_where_it_is_the_lower_one():
    result = compute_wedges(_open_tunnel(only=True))
    lower, higher = [], []
    for wedge in (w for w in result.wedges if w.open_joint_warning):
        percent = f"{wedge.open_joint_area:.0f}"
        text = open_warning_text(wedge.data())
        if wedge.fs_without_stress < wedge.fs:
            lower.append(wedge.number)
            assert text == ENGLISH.format(percent=percent) + (
                f" Design with the one without field stress, {wedge.fs_without_stress:.3f}.")
            assert open_warning_text(wedge.data(), _spanish) == SPANISH.format(
                percent=percent, fs=f"{wedge.fs_without_stress:.3f}")
        else:
            higher.append(wedge.number)
            assert text == ENGLISH.format(percent=percent)
            assert open_warning_text(wedge.data(), _spanish) == SPANISH.format(percent=percent, fs="").split(" Diseña")[0]
    assert lower and higher, (lower, higher)
    # the same in the notes of the result, with the numbers of the wedges
    notes = {n.code: n for n in result.notes}
    assert notes["stress.opened"].fields["wedges"] == ", ".join(str(n) for n in sorted(lower + higher))
    assert notes["stress.opened_design"].fields["wedges"] == ", ".join(str(n) for n in sorted(lower))
    for code in ("stress.opened", "stress.opened_design"):
        assert _spanish(notes[code].template) != notes[code].template, code


def test_rf26_no_note_where_little_opens():
    result = compute_wedges(stress_tutorial())
    assert not any(w.open_joint_warning for w in result.wedges)
    assert not any(n.code.startswith("stress.opened") for n in result.notes)


def test_rf25_rf26_a_result_kept_without_the_datum_says_neither():
    result = compute_wedges(_open_tunnel())
    old = {k: v for k, v in _roof_of(result).data().items() if not k.startswith("open_joint")}
    assert open_area_text(old) == "" and open_warning_text(old) == ""


# ------------------------------------------------------------ the API, the window and the report


def test_rf25_rf26_the_api_gives_the_percentage_and_the_warning():
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Document, Workspace

    workspace = Workspace()
    pid = workspace.add(Document(_open_tunnel()))
    wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    roof = next(w for w in wedges if w["valid"] and w["name"].startswith("Roof"))
    assert 76.0 < roof["open_joint_area"] < 80.0 and roof["open_joint_warning"] is True


def _cells(project, tr=lambda t: t):
    """The row of the open area in the table of the wedges of the report, by the heading of each wedge."""

    from test_report_content import _open

    from ogr_infrablock.api.report.content import Grid, build_report

    workspace, pid = _open(project)
    heading = build_report(workspace, pid, tr=tr).heading("wedges")
    table = next(b for b in heading.blocks if isinstance(b, Grid))
    rows = {row[0]: dict(zip(table.header[1:], row[1:])) for row in table.rows}
    notes = [b.text for b in heading.blocks if hasattr(b, "text")]
    return rows.get(tr("Open Joint Area")), notes


def test_decision42_the_table_of_the_report_has_a_row_with_the_open_area_and_its_warning():
    project = _open_tunnel()
    roof = _roof_of(compute_wedges(project))
    percent = f"{roof.open_joint_area:.0f}"
    row, notes = _cells(project)
    assert row[f"{roof.name} [{roof.number}]"] == f"{percent} %: FS may be too high; design with 0.000", row
    assert any(f"open in tension: {roof.number}. " in n for n in notes), notes
    row, _ = _cells(project, _spanish)
    assert f"{percent} %: el FS puede ser demasiado alto; diseña con 0.000" in row.values(), row
    # a tutorial where little opens: the percentages alone; without field stress, no row
    row, _ = _cells(stress_tutorial())
    assert row and all(text.endswith("%") or text == "—" for text in row.values()), row
    assert _cells(quick_start())[0] is None


def test_rf26_the_panel_and_wedge_information_say_it():
    from _gui import program, qapp
    from ogr_ui.i18n import set_language

    project = _open_tunnel()
    roof = _roof_of(compute_wedges(project))
    percent = f"{roof.open_joint_area:.0f}"
    with program() as app:
        window = app.new_project()
        window.resize(1366, 768)
        window.show()
        edited = window.document.project
        for part in ("section", "excavation", "joints", "stress"):
            edited = edited.with_section(part, project.section(part))
        window.document.edit("Input data", edited)
        window.changed()
        window.recompute()
        qapp().processEvents()

        def text_of(number):
            return window.wedges_panel.row_text(window.wedges_panel.numbers().index(number))

        # always in view, next to the factors with and without the field stress, whatever the fields chosen
        lines = text_of(roof.number).splitlines()
        at = next(i for i, line in enumerate(lines) if "Field stress: FS" in line)
        assert lines[at + 1].strip() == ENGLISH.format(percent=percent) + (
            " Design with the one without field stress, 0.000."), lines
        window.actions_by_key["wedge_info"].trigger()
        table = window.wedge_info_window.table
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        row = labels.index("Open Joint Area")
        assert labels[row - 1] == "Field Stress"
        cells = [table.item(row, c).text() for c in range(table.columnCount())]
        assert f"{percent} %: FS may be too high; design with 0.000" in cells, cells
        window.wedge_info_window.close()
        set_language("es")
        window.refresh()
        assert SPANISH.format(percent=percent, fs="0.000") in text_of(roof.number)
        set_language("en")
        # without the stresses, nothing
        window.run("stress_set", use=False, compute=False)
        window.recompute()
        qapp().processEvents()
        assert "opens in tension" not in text_of(roof.number)
