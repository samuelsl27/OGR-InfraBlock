# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 27; spec 003, decision 25; spec 009, decision 45; spec 014, decision 43 (R01-24 of the
Revision 01): with a design standard, which of the values of a wedge are characteristic and which come from the design
values, and what each partial factor acts on.

The factors the program says are checked against the reference program (rule 1), which writes the design weight and the
design water force where this one shows the characteristic ones: the wedges of the quick-start tutorial with Design
Approach 1, combination 1 (variant ``X10`` of the Revision 01), and those of ``data/water_factor_constant.ogrib`` with
a factor of 1.3 on the water (variant ``N14``)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from _gui import folder, program, qapp
from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL_POINTS
from _wedge_projects import quick_start, stress_tutorial
from _xlsx_reader import read
from PySide6.QtCore import Qt
from test_design_water import DATA, WATER, _factors
from test_report_content import _open

from ogr_coreblock.design import FACTORS, NONE, STANDARDS

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.report.content import build_report
from ogr_infrablock.api.report.fields import DESIGN_TEXTS, design_text
from ogr_infrablock.client import Api
from ogr_infrablock.core.excavation.calculation import shown_factors
from ogr_infrablock.core.excavation.model import AnalysisOptions
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.fields import DESIGN_VALUES, FIELD_KEYS
from ogr_infrablock.gui.factor_uses import FACTOR_USES

DA1_1 = STANDARDS["eurocode_7_da1_c1"]
#: the reference program, DA1-1: the weight and the driving force it writes for the wedges [3], [6] and [8], MN
REFERENCE_WEIGHT = {3: 1.347637500003521, 6: 2.839595477244011, 8: 1.426938271993808}
REFERENCE_DRIVING = {3: 0.8822358361610163, 6: 2.45916181976472, 8: 1.426938271993808}
#: the reference program, water ×1.3: the water force on J1, J2 and J3 of the wedge [3], MN
REFERENCE_WATER = (0.04432186843763892, 0.1654114648956852, 0.1210895964580247)
VALUES = ("Design standard: the wedge weight and the joint water force are characteristic values (the calculation takes "
          "them ×{} and ×{}); the other forces, the seismic coefficient and the required support pressure come from the "
          "design values")
STRESSES = "Where the field stress governs, the normal forces on the joints are those of the stresses"
#: the factors that act on nothing in this program (``test_design_water.py`` moves every one)
IDLE = {"permanent_favourable", "variable_unfavourable", "variable_favourable"}


def _codes(result) -> list[str]:
    return [n.code for n in result.notes if n.code.startswith("design.")]


def _numbers(result) -> list:
    return [(w.number, w.weight, w.fs, w.required_pressure, w.driving_force) for w in result.wedges if w.valid]


# ------------------------------------------------------------ RF-1: the values and their factors


def test_rf1_the_weight_times_the_factor_said_is_the_design_weight_of_the_reference_program():
    options = AnalysisOptions(standard=DA1_1)
    factor = shown_factors(options)["weight"]
    assert factor == 1.35
    wedges = {w.number: w for w in compute_wedges(quick_start(standard=DA1_1)).wedges if w.valid}
    for number, weight in REFERENCE_WEIGHT.items():
        assert abs(wedges[number].weight * factor / 1000.0 - weight) <= 1e-4 * weight, number
        # the driving force is a design value already
        assert abs(wedges[number].driving_force / 1000.0 - REFERENCE_DRIVING[number]) <= 1e-4 * weight, number


def test_rf1_the_water_force_times_the_factor_said_is_the_design_one_of_the_reference_program():
    api = Api()
    p = api.project_open(path=str(DATA / "water_factor_constant.ogrib"))["project_id"]
    api.call("settings_set", project_id=p, standards=[{"name": "User Defined 1", "factors": _factors(1.3)}],
             design_standard="User Defined 1")
    data = api.wedges_get(p)["wedges"]
    wedge = next(w for w in data["wedges"] if w["number"] == 3)
    note = next(n for n in data["notes"] if n["code"] == "design.values")
    assert note["fields"] == {"weight": "1", "water": "1.3"}
    for joint, reference in zip(wedge["joints"], REFERENCE_WATER):
        assert abs(joint["water_force"] * 1.3 / 1000.0 - reference) <= 1e-4 * reference


def test_rf1_the_unit_weight_factor_divides():
    standard = NONE.derive("Mine", permanent_unfavourable=1.35, weight_density=1.25)
    assert abs(shown_factors(AnalysisOptions(standard=standard))["weight"] - 1.08) < 1e-12


def test_rf1_the_notes_are_there_only_with_a_standard_and_a_valid_wedge():
    assert _codes(compute_wedges(quick_start())) == []
    result = compute_wedges(quick_start(standard=DA1_1))
    assert _codes(result) == ["design.values"]
    note = next(n for n in result.notes if n.code == "design.values")
    assert note.template.format(**note.fields) == VALUES.format("1.35", "1")  # the water of Eurocode 7 takes 1 here
    # no wedge that is valid: nothing to say
    project = quick_start(standard=DA1_1)
    small = project.with_section("excavation", replace(project.section("excavation"), negligible_volume=1e9))
    result = compute_wedges(small)
    assert result.wedges and not any(w.valid for w in result.wedges) and _codes(result) == []


def test_rf1_where_the_field_stress_governs_the_normal_forces_have_their_own_note():
    project = stress_tutorial(elements=60, points=40)
    project = project.with_section("analysis", replace(project.section("analysis"), standard=DA1_1))
    result = compute_wedges(project)
    assert any(w.stress_governs for w in result.wedges if w.valid)
    assert _codes(result) == ["design.values", "design.stress"]
    without = compute_wedges(project.with_section("stress", replace(project.section("stress"), use=False)))
    assert _codes(without) == ["design.values"]


def test_rf1_a_standard_of_ones_says_it_and_moves_no_number():
    ones = NONE.derive("Ones")
    result = compute_wedges(quick_start(standard=ones))
    assert _numbers(result) == _numbers(compute_wedges(quick_start()))
    assert next(n for n in result.notes if n.code == "design.values").fields == {"weight": "1", "water": "1"}


def test_rf1_each_field_says_what_it_is_only_with_a_standard():
    options = AnalysisOptions(standard=DA1_1)
    assert set(DESIGN_VALUES) <= set(FIELD_KEYS)
    for key in FIELD_KEYS:
        assert design_text(key, AnalysisOptions()) == design_text(key, None) == ""
        assert bool(design_text(key, options)) == (key in DESIGN_VALUES), key
    assert design_text("weight", options).endswith("takes it ×1.35")
    assert design_text("driving_force", options) == DESIGN_TEXTS["design"]
    assert "field stress" in design_text("normal_force", options)


# ------------------------------------------------------------ RF-1: the report, the workbook and the batch


def test_rf1_the_report_and_the_summary_of_the_workbook_say_it():
    for project, said in ((quick_start(standard=DA1_1), True), (quick_start(), False)):
        workspace, pid = _open(project)
        texts = [b.text for b in build_report(workspace, pid, tr=lambda t: t).heading("wedges").blocks
                 if hasattr(b, "text")]
        assert any(VALUES.format("1.35", "1") in t for t in texts) == said, texts
        with folder() as path:
            target = Path(path) / "project.xlsx"
            call(workspace, "workbook_export", project_id=pid, path=str(target))
            rows = read(target)["Summary"]["rows"]
        assert ([VALUES.format("1.35", "1")] in rows) == said


def test_rf1_the_summary_of_a_batch_does_not_repeat_it():
    from test_api_batch import _save

    from ogr_infrablock.api.workspace import Workspace

    with folder() as path:
        file = _save(Path(path) / "design.ogrib", quick_start(standard=DA1_1))
        done = call(Workspace(), "batch_run", paths=[str(file)])
        rows = read(Path(done["summary"]))["Batch Compute"]["rows"]
    assert done["projects"][0]["state"] == "computed"
    assert not any("characteristic" in str(cell) for row in rows for cell in row)


# ------------------------------------------------------------ RF-1: the window


def _window(app):
    window = app.new_project()
    window.resize(1366, 768)
    window.show()
    edited = window.document.project
    for part in ("section", "excavation", "joints"):
        edited = edited.with_section(part, quick_start().section(part))
    window.document.edit("Input data", edited)
    window.changed()
    window.recompute()
    qapp().processEvents()
    return window


def _standard(window, key: str) -> None:
    window.run("settings_set", design_standard=key)
    window.recompute()
    qapp().processEvents()


def _heads(window) -> dict[str, str]:
    table = window.wedge_info_window.table
    return {table.verticalHeaderItem(r).text(): table.verticalHeaderItem(r).toolTip() for r in range(table.rowCount())}


def test_rf1_the_panel_wedge_information_its_filter_and_the_automation_say_it():
    from ogr_ui.i18n import set_language

    text = "Characteristic value: with the design standard, the calculation takes it ×1.35"
    with program() as app:
        window = _window(app)
        app.set_wedge_fields(["volume", "weight", "required_pressure"])
        window.do_wedge_info()
        info = window.wedge_info_window
        assert info.design.isHidden() and _heads(window)["Wedge Weight"] == ""
        assert window.wedges_panel.list.headerItem().toolTip(2) == "Wedge Weight (kN)"
        name = window.wedges_panel.list.headerItem().toolTip(1)
        assert "\n" not in name
        _standard(window, "eurocode_7_da1_c1")
        header = window.wedges_panel.list.headerItem()
        assert header.toolTip(2) == "Wedge Weight (kN)\n" + text
        assert header.toolTip(1) == name
        assert "no partial factor" in header.toolTip(3)
        assert not info.design.isHidden() and info.design.text() == VALUES.format("1.35", "1")
        assert text in _heads(window)["Wedge Weight"] and list(_heads(window).values()).count("") > 1
        window.actions_by_key["filter_wedge_info"].trigger()
        assert text in window.filter_dialog.boxes["weight"].toolTip()
        assert window.filter_dialog.boxes["volume"].toolTip() == ""
        window.filter_dialog.reject()
        window.actions_by_key["automate"].trigger()
        automation = window.automation_dialog
        tips = {automation.fields.item(i).data(Qt.ItemDataRole.UserRole): automation.fields.item(i).toolTip()
                for i in range(automation.fields.count())}
        assert text in tips["weight"] and tips["volume"] == ""
        automation.close()
        set_language("es")
        window.refresh()
        assert "valores característicos" in info.design.text() and "×1.35" in info.design.text()
        assert "Valor característico" in window.wedges_panel.list.headerItem().toolTip(2)
        set_language("en")
        _standard(window, "none")
        assert info.design.isHidden() and _heads(window)["Wedge Weight"] == ""


def test_rf1_the_combination_analyzer_says_it_in_its_header():
    from test_combination_analyzer import five_joints

    with program() as app:
        window = five_joints(app)
        window.run("settings_set", design_standard="eurocode_7_da1_c1")
        window.changed()
        window.actions_by_key["combination_analyzer"].trigger()
        analyzer = window.analyzer
        analyzer.compute()
        tips = [analyzer.table.horizontalHeaderItem(c).toolTip() for c in range(analyzer.table.columnCount())]
        assert any("×1.35" in t for t in tips) and any("no partial factor" in t for t in tips), tips


def test_decision45_bolt_information_says_the_force_is_a_design_value():
    start, end = SUPPORT_TUTORIAL_POINTS
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": list(start), "end": list(end)})
        window.recompute()
        window.actions_by_key["bolt_info"].trigger()
        info = window.bolt_info_window
        assert info.table.rowCount() > 0 and info.design.isHidden()
        _standard(window, "eurocode_7_da1_c1")
        assert not info.design.isHidden() and "is a design value" in info.design.text()


# ------------------------------------------------------------ RF-2 and RF-3: what each factor acts on


def test_rf2_every_factor_has_its_text_in_both_languages_and_the_idle_ones_say_so():
    from ogr_ui.i18n import set_language

    assert set(FACTOR_USES) == {info.key for info in FACTORS}
    with program():
        set_language("en")
        english = {key: use() for key, use in FACTOR_USES.items()}
        set_language("es")
        spanish = {key: use() for key, use in FACTOR_USES.items()}
        set_language("en")
    assert all(english[k] and spanish[k] != english[k] for k in english)
    assert {k for k, t in english.items() if t.startswith("Nothing in this program")} == IDLE
    assert {k for k, t in spanish.items() if t.startswith("A nada en este programa")} == IDLE


def test_rf2_the_settings_show_the_text_of_the_factor_chosen():
    with program() as app:
        window = app.new_project()
        window.actions_by_key["project_settings"].trigger()
        table = window.settings_dialog.page("Design").editor.factors
        for row, info in enumerate(FACTORS):
            table.setCurrentCell(row, 1)
            assert table.use_note.text() == FACTOR_USES[info.key](), info.key
            assert table.item(row, 1).toolTip() == FACTOR_USES[info.key](), info.key
        window.settings_dialog.reject()


def test_rf3_the_bolt_editor_shows_the_factors_of_the_standard_of_the_project():
    anchorage = [info for info in FACTORS if info.group == "anchorage"]
    with program() as app:
        window = _window(app)
        for key, name in (("none", "No standard"), ("eurocode_7_da1_c2", "Eurocode 7, Design Approach 1, Combination 2")):
            _standard(window, key)
            window.actions_by_key["bolt_properties"].trigger()
            editor = window.bolt_dialog.editor
            assert name in editor.tabs.tabText(1), editor.tabs.tabText(1)
            assert editor.factors.rowCount() == len(anchorage) == 3
            for row, info in enumerate(anchorage):
                assert editor.factors.item(row, 1).toolTip() == FACTOR_USES[info.key]()
                expected = window.document.project.section("analysis").standard.factor(info.key)
                assert float(editor.factors.item(row, 4).text()) == expected
            window.bolt_dialog.reject()


def _forces(factors: dict, kind: str, item: dict) -> list:
    """The driving, resisting force and required pressure of the wedges of the quick start with an item of support."""

    api = Api()
    p = api.project_new()["project_id"]
    api.section_set(p, vertices=[list(v) for v in QUICK_START_SECTION])
    api.call("support_add", project_id=p, kind=kind, item=item)
    if kind == "shotcrete_layers":
        found = api.call("support_get", project_id=p)["support"]["shotcrete_properties"]
        api.call("support_properties_set", project_id=p, shotcrete_properties=[{**found[0], "unit_weight": 26.0,
                                                                              "thickness": 0.2}])
    values = [factors.get(info.key, 1.0) for info in FACTORS]
    api.call("settings_set", project_id=p, standards=[{"name": "Mine", "factors": values}], design_standard="Mine")
    return [(w["number"], w["driving_force"], w["weight"]) for w in api.wedges_get(p)["wedges"]["wedges"] if w["valid"]]


def test_rf2_what_the_texts_say_of_the_weight_of_the_shotcrete_and_of_the_pressures_is_so():
    """γG and γγ alike leave the weight of the wedge as it is and raise that of the shotcrete; a pressure takes none."""

    both = {"permanent_unfavourable": 1.35, "weight_density": 1.35}
    start, end = SUPPORT_TUTORIAL_POINTS
    layer = {"start": list(start), "end": list(end)}
    plain, factored = _forces({}, "shotcrete_layers", layer), _forces(both, "shotcrete_layers", layer)
    assert [(n, w) for n, _, w in plain] == [(n, w) for n, _, w in factored]
    assert any(b > a * (1.0 + 1e-6) for (_, a, _), (_, b, _) in zip(plain, factored)), (plain, factored)
    pressure = {"whole": True, "magnitude": 5.0}
    for (_, a, _), (_, b, _) in zip(_forces({}, "pressures", pressure), _forces(both, "pressures", pressure)):
        assert abs(a - b) <= 1e-9 * max(abs(a), 1.0)
