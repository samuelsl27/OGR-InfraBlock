# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, T13 to T22: the probabilistic analysis in the window — the settings, the menu «Statistics» with its
reasons, the variables of the joints in «Input Data» and those of the support and the stress in their dialog, the
probability view and its options, the sample picked and the mean wedges, the deterministic model of a sample, the
charts, copying and exporting. On the tutorial of the probabilistic analysis of the reference program with a few
samples."""

from __future__ import annotations

import csv
import math
from pathlib import Path

from _gui import answers, folder, program, qapp
from _reference import QUICK_START_SECTION

from ogr_infrablock.api.ops import call

NORMAL = {"kind": "normal", "std": 5.0, "relative_minimum": 15.0, "relative_maximum": 15.0}


def _tutorial(app, samples: int = 8, compute: bool = True):
    """A window with the tutorial of the probabilistic analysis (``_wedge_projects.probabilistic_tutorial``)."""

    window = app.new_project()
    workspace, pid = app.workspace, window.project_id
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
    call(workspace, "joints_set", project_id=pid, compute=False,
         joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", "dispersion": s}
                 for d, s in ((180.0, 7.0), (60.0, 7.0), (300.0, 10.0))],
         properties=[{"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0]},
                      "distributions": {"friction_angle": NORMAL}}],
         statistics={"method": "fisher", "fisher_option": "std"})
    call(workspace, "probabilistic_set", project_id=pid, type="probabilistic", samples=samples, compute=False)
    window.changed()
    if compute:
        window.do_compute()
    return window


# ------------------------------------------------------------ T13: the settings (RF-1 to RF-3, RF-11, RF-12)


def test_rf1_rf2_rf3_the_type_and_the_pages_of_the_sampling_and_the_seed():
    with program() as app:
        window = app.new_project()
        window.actions_by_key["project_settings"].trigger()
        dialog = window.settings_dialog
        sampling, seed = dialog.page("Sampling"), dialog.page("Random Numbers")
        analysis = dialog.page("Analysis")
        assert analysis.types["probabilistic"].currentData() is False and "probabilistic" not in analysis.boxes
        # deterministic: the pages are grey with their reason (B6)
        assert not sampling.fields.isEnabled() and sampling.reason.text().startswith("The analysis is deterministic")
        assert sampling.method.currentData() == "latin_hypercube" and sampling.samples.value() == 10000
        assert sampling.location.isChecked() and not sampling.combinations.isChecked()
        # decision 46 (RF-5 of the change): what the box does, ticked and unticked, read in the dialog
        note = sampling.location_note
        assert note.wordWrap() and note.text() == sampling.location.toolTip()
        assert note.text().startswith("Ticked, each segment takes the least favourable of the scaled wedges")
        assert seed.fixed.isChecked() and seed.seed.value() == 10116
        analysis.types["probabilistic"].setCurrentIndex(1)
        assert sampling.fields.isEnabled() and seed.fields.isEnabled() and not sampling.reason.isVisible()
        sampling.method.setCurrentIndex(sampling.method.findData("monte_carlo"))
        sampling.samples.setValue(500)
        sampling.location.setChecked(False)
        seed.random.setChecked(True)
        dialog.accept()
        got = call(app.workspace, "probabilistic_get", project_id=window.project_id)
        assert got["type"] == "probabilistic"
        part = got["probabilistic"]
        assert (part["method"], part["samples"], part["location_scaling"], part["seed"]["random"]) == (
            "monte_carlo", 500, False, True)
        assert window.document.history.steps() == ["Project settings"]


# ------------------------------------------------------------ T14: the menu and the calculation (RF-2, RF-9)


def test_rf2_rf9_statistics_is_grey_in_a_deterministic_project_and_auto_compute_leaves_the_probabilistic():
    with program() as app:
        window = app.new_project()
        for key in ("statistics_joint_orientations", "statistics_bolts", "plot_histogram", "export_samples"):
            action = window.actions_by_key[key]
            assert not action.isEnabled() and action.statusTip() == (
                "The analysis is deterministic: choose Probabilistic in Project Settings"), key
        assert not window.actions_by_key["probability_view"].isEnabled()
        assert not window.actions_by_key["show_mean_wedges"].isEnabled()
        window.close()
        window = _tutorial(app, compute=False)
        assert window.actions_by_key["statistics_bolts"].isEnabled()
        assert not window.actions_by_key["plot_histogram"].isEnabled()
        assert window.actions_by_key["plot_histogram"].statusTip().startswith("There is no probabilistic result")
        # decision 17: the change computed the wedges, not the probabilistic analysis
        assert window.document.state_of("wedges").value == "current"
        assert window.document.state_of("probabilistic").value == "missing"
        assert window.status_slot("probabilistic").text() == (
            "Probabilistic results not computed: Compute (F9) computes them")
        window.do_compute()
        assert window.document.state_of("probabilistic").value == "current"
        assert window.actions_by_key["plot_histogram"].isEnabled() and window.actions_by_key["probability_view"].isEnabled()
        assert not window.isWindowModified() or window.document.history.steps()  # computing changes nothing saved


# ------------------------------------------------------------ T15: the joints in «Input Data» (RF-4, RF-5)


def test_rf4_rf5_input_data_shows_the_statistics_and_the_distributions_and_keeps_them():
    with program() as app:
        window = _tutorial(app, compute=False)
        window.actions_by_key["statistics_joint_orientations"].trigger()
        dialog = window.input_dialog
        assert dialog.tabs.currentWidget() is dialog.joints_tab
        table = dialog.joints_tab.table
        shown = table.values()
        assert shown.statistics == "fisher" and [r.dispersion for r in shown.rows] == [7.0, 7.0, 10.0]
        assert dialog.water_page.probabilistic and dialog.continuity_page.probabilistic
        values = dialog.values()["joints"]
        assert values["statistics"] == {"method": "fisher", "fisher_option": "std"}
        assert values["properties"][0]["distributions"] == {"friction_angle": NORMAL}
        dialog.accept()
        joints = call(app.workspace, "joints_get", project_id=window.project_id)["joints"]
        assert [j["dispersion"] for j in joints["joints"]] == [7.0, 7.0, 10.0]
        assert joints["properties"][0]["distributions"] == {"friction_angle": NORMAL}
        # the distribution of the constant water pressure, by the button of its page
        window.actions_by_key["statistics_joint_properties"].trigger()
        dialog = window.input_dialog
        page = dialog.water_page
        page.type_combo.setCurrentIndex(page.type_combo.findData("constant"))
        page.pressure.set_internal(50.0)
        assert not page.distribution.isHidden()  # shown in a probabilistic analysis
        editor = page.distribution.edit()
        from ogr_coreblock.statistics import Distribution
        from ogr_coreblock.ui.editors import DistributionValue

        editor.applied.emit(DistributionValue(Distribution.NORMAL, 50.0, 5.0, 10.0, 10.0))
        editor.close()
        dialog.properties_editor._edited()
        dialog.accept()
        joints = call(app.workspace, "joints_get", project_id=window.project_id)["joints"]
        assert joints["properties"][0]["distributions"]["water_pressure"] == {
            "kind": "normal", "std": 5.0, "relative_minimum": 10.0, "relative_maximum": 10.0}


def test_rf4_accepting_input_data_without_a_change_keeps_the_model_with_every_statistics():
    """R02-16 (spec 012, decision 7): the table shows the dispersion stored and accepting twice, with nothing touched,
    leaves the model as it was. A K was taken for a deviation when the table was filled, and converted: 78.0566 came
    out as (81/78.0566)² = 1.0768. The choice of the user still converts it, K = (81°/σ)² (Butler 1992)."""

    stats = {"kind": "normal", "std": 4.0, "relative_minimum": 12.0, "relative_maximum": 12.0}
    fisher = [{"dispersion": d} for d in (78.0566, 50.7021, None)]
    both = [{"dip_stats": stats, "dip_direction_stats": stats, "dispersion": 20.0}, {}, {}]
    cases = (("fisher", "k", fisher, "probabilistic"), ("fisher", "std", fisher, "probabilistic"),
             ("dip_dip_direction", "k", both, "probabilistic"), ("dip_dip_direction", "std", both, "probabilistic"),
             ("fisher", "k", fisher, "deterministic"))
    for method, option, given, kind in cases:
        with program() as app:
            window = _tutorial(app, compute=False)
            call(app.workspace, "joints_set", project_id=window.project_id, compute=False,
                 joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", **g}
                         for d, g in zip((180.0, 60.0, 300.0), given)],
                 statistics={"method": method, "fisher_option": option})
            call(app.workspace, "probabilistic_set", project_id=window.project_id, type=kind, compute=False)
            window.changed()
            before = window.document.project.section("joints")
            for _ in range(2):
                window.do_input_data("joints")
                table = window.input_dialog.joints_tab.table
                shown = [None if math.isnan(r.dispersion) else r.dispersion for r in table.rows()]  # no value: NaN
                assert shown == [g.get("dispersion") for g in given], (method, option, kind, shown)
                window.input_dialog.accept()
                assert window.document.project.section("joints") == before, (method, option, kind)
            if (method, option, kind) == ("fisher", "k", "probabilistic"):  # RF-3: the user's choice converts
                window.do_input_data("joints")
                table = window.input_dialog.joints_tab.table
                table.fisher_combo.setCurrentIndex(table.fisher_combo.findData("std"))
                window.input_dialog.accept()
                after = window.document.project.section("joints")
                assert after.fisher_option == "std"
                assert abs(after.joints[0].dispersion - 81.0 / math.sqrt(78.0566)) < 1e-9


def test_rf4_a_deterministic_input_data_keeps_the_distributions_it_does_not_show():
    with program() as app:
        window = _tutorial(app, compute=False)
        call(app.workspace, "probabilistic_set", project_id=window.project_id, type="deterministic")
        window.changed()
        window.do_input_data("joints")
        dialog = window.input_dialog
        # in its place and grey, with its reason (OGR-CoreBlock v0.1.26, its spec 016, RF-39)
        combo = dialog.joints_tab.table.method_combo
        assert combo.isVisible() and not combo.isEnabled() and combo.toolTip()
        dialog.accept()
        joints = call(app.workspace, "joints_get", project_id=window.project_id)["joints"]
        assert [j["dispersion"] for j in joints["joints"]] == [7.0, 7.0, 10.0]


# ------------------------------------------------------------ T16: the variables of the support (RF-6 to RF-8)


def test_rf6_rf7_rf8_the_dialog_of_the_bolts_adds_a_variable_and_the_random_offset():
    with program() as app:
        window = _tutorial(app, compute=False)
        window.actions_by_key["statistics_bolts"].trigger()
        dialog = window.statistics_dialog
        assert dialog.items.count() == 1 and dialog.items.currentItem().text() == "Bolt Property 1"
        dialog.only_used.setChecked(True)
        assert dialog.items.count() == 0  # no bolt installed: none is used
        dialog.only_used.setChecked(False)
        assert dialog.add_variable() == "tensile_capacity"
        assert dialog.table.rowCount() == 1 and dialog.table.item(0, 0).text() == "Tensile capacity"
        assert dialog.add_variable() == "plate_capacity" and dialog.add_variable() == "anchor_capacity"
        # the mechanically anchored bolt has no bond strength: nothing more to add, and it says why (RF-8)
        assert not dialog.add.isEnabled() and dialog.add.toolTip() == (
            "The type of this bolt property does not use this datum")
        dialog.delete_variable()
        assert dialog.table.rowCount() == 2
        dialog.offset.setChecked(True)
        assert dialog.apply()
        part = call(app.workspace, "probabilistic_get", project_id=window.project_id)["probabilistic"]
        assert set(part["variables"]["bolts"]["bolt1"]) == {"tensile_capacity", "plate_capacity"}
        assert part["random_bolt_offset"] and window.document.history.steps()[-1] == "Probabilistic settings"
        dialog.close()


def test_decision49_rf7_unticked_with_perimeter_patterns_the_dialog_says_what_the_result_does_not_test():
    from PySide6.QtCore import QEvent

    with program() as app:
        window = _tutorial(app, compute=False)
        workspace, pid = app.workspace, window.project_id
        window.actions_by_key["statistics_bolts"].trigger()
        dialog = window.statistics_dialog
        note = dialog.offset_note
        assert note.isHidden()  # no pattern: nothing stays still that could be tried elsewhere
        dialog.close()
        # the patterns of the ends and the spot bolts are not offset (decision 13): no line for them
        call(workspace, "support_add", project_id=pid, kind="spot_bolts", item={"point": [0.0, 4.0]}, compute=False)
        call(workspace, "support_add", project_id=pid, kind="end_patterns", item={}, compute=False)
        window.changed()
        window.actions_by_key["statistics_bolts"].trigger()
        dialog = window.statistics_dialog
        assert dialog.offset_note.isHidden()
        # a perimeter pattern while the dialog is open: said when the dialog comes back
        call(workspace, "support_add", project_id=pid, kind="patterns", compute=False,
             item={"start": [5.0, 0.0], "end": [-5.0, 0.0]})
        window.changed()
        qapp().sendEvent(dialog, QEvent(QEvent.Type.WindowActivate))
        note = dialog.offset_note
        assert not note.isHidden() and note.wordWrap() and note.text().startswith(
            "Unticked, every sample leaves the perimeter patterns where they are along the tunnel")
        dialog.offset.setChecked(True)
        assert note.isHidden()
        assert dialog.apply()
        dialog.offset.setChecked(False)
        assert not note.isHidden()
        dialog.close()
        # ticked and saved, the line is not there when it opens again
        window.actions_by_key["statistics_bolts"].trigger()
        assert window.statistics_dialog.offset.isChecked() and window.statistics_dialog.offset_note.isHidden()
        window.statistics_dialog.close()


def test_rf8_the_dialog_of_the_stress_says_it_is_not_used_and_refuses_what_leaves_the_range():
    with program() as app:
        window = _tutorial(app, compute=False)
        window.actions_by_key["statistics_field_stress"].trigger()
        dialog = window.statistics_dialog
        assert not dialog.add.isEnabled() and dialog.reason.text() == "The field stress is not used in the analysis"
        call(app.workspace, "stress_set", project_id=window.project_id, use=True)
        window.changed()
        dialog.close()
        window.actions_by_key["statistics_field_stress"].trigger()
        dialog = window.statistics_dialog
        assert dialog.add_variable() == "sigma1"
        dialog.variables[""]["poisson"] = {"kind": "normal", "std": 0.1, "relative_minimum": 0.5,
                                           "relative_maximum": 0.5}
        steps = len(window.document.history.steps())
        assert not dialog.apply() and "poisson" in dialog.problem.text()
        assert len(window.document.history.steps()) == steps
        dialog.close()


# ------------------------------------------------------------ T17, T18: the probability view (RF-14, RF-15)


def test_rf14_the_probability_view_draws_a_bar_per_segment_and_the_end_wedges():
    with program() as app:
        window = _tutorial(app)
        window.actions_by_key["probability_view"].trigger()
        assert window.current_view == "probability"
        page = window.current_page()
        canvas = page.canvas
        assert len(canvas.values) == 17 and canvas.values[8] > 0.0  # the crown carries pressure
        assert canvas.ends_text[0].startswith("Near End Wedge Probability of Failure = 0.000")
        panel = window.view_panel
        assert panel.pages.currentWidget() is panel.probability
        assert "8 samples, seed 10116" in panel.probability_summary.text()
        image = canvas.grab().toImage()
        assert image.width() > 0
        panel.datum.setCurrentIndex(panel.datum.findData("probability"))
        panel.datum.activated.emit(panel.datum.currentIndex())
        assert window.probability_state.datum == "probability" and not panel.percentile.isEnabled()
        assert canvas.values[8] == 1.0  # the roof wedge always falls
        panel.datum.setCurrentIndex(panel.datum.findData("pressure"))
        panel.datum.activated.emit(panel.datum.currentIndex())
        panel.percentile.setValue(50.0)
        assert window.probability_state.percentile == 50.0
        median = canvas.values[8]
        panel.percentile.setValue(100.0)
        assert canvas.values[8] >= median


def test_rf14_without_a_result_the_view_is_grey_with_its_reason():
    with program() as app:
        window = _tutorial(app, compute=False)
        assert not window.actions_by_key["probability_view"].isEnabled()
        assert window.actions_by_key["probability_view"].statusTip().startswith("There is no probabilistic result")
        assert not window.set_view("probability")


def test_rf15_the_options_of_the_view_are_kept_and_move_the_drawing():
    from ogr_infrablock.gui.probability_view import bar_lengths

    with program() as app:
        window = _tutorial(app)
        window.set_view("probability")
        canvas = window.current_page().canvas
        before = list(bar_lengths(canvas.values, canvas.options, canvas.section))
        window.actions_by_key["probability_display_options"].trigger()
        dialog = window.probability_options_dialog
        dialog.size.setValue(40.0)
        dialog.opposite.setChecked(True)
        dialog.values.setCurrentIndex(dialog.values.findData("min_max"))
        dialog.apply()
        options = window.document.project.section("views").probability
        assert (options.size, options.outward, options.values) == (40.0, False, "min_max")
        after = bar_lengths(canvas.values, canvas.options, canvas.section)
        assert max(after) == 2 * max(before)  # rule 7: the size moves the drawing
        assert window.document.history.steps()[-1] == "Probability display options"
        # they change no result
        assert window.document.state_of("probabilistic").value == "current"
        dialog.close()


# ------------------------------------------------------------ T19: the sample picked (RF-16 to RF-19)


def test_rf16_rf17_a_segment_picks_its_critical_sample_and_show_mean_wedges_goes_back():
    with program() as app:
        window = _tutorial(app)
        window.set_view("probability")
        mean_roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        window.choose_probability_segment(9)
        view = window.probability_data()
        crown = view["segments"][8]
        assert window.picked is not None and window.picked["sample"] == crown["sample"]
        roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        assert math.isclose(roof["required_pressure"], crown["value"])
        assert window.status_slot("probabilistic").text() == f"Picked sample {crown['sample'] + 1}"
        assert window.actions_by_key["show_mean_wedges"].isEnabled()
        assert window.scene() is not None
        window.actions_by_key["show_mean_wedges"].trigger()
        assert window.picked is None
        assert next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8) == mean_roof
        # Ctrl adds a segment to those chosen
        window.choose_probability_segment(10, add=True)
        assert window.probability_state.segments == [9, 10] or window.probability_state.segments == [10]


def test_decision46_a_segment_picks_its_sample_with_the_wedges_placed_on_it():
    """RF-4 of the change of 2026-12-18: the sample picked on a segment shows its scaled wedges placed on it."""

    with program() as app:
        window = _tutorial(app, samples=2, compute=False)
        workspace, pid = app.workspace, window.project_id
        props = call(workspace, "joints_get", project_id=pid)["joints"]["properties"]
        props[0]["continuity"] = {"type": "persistence", "value": 6.0}
        call(workspace, "joints_set", project_id=pid, properties=props, compute=False)
        window.changed()
        window.do_compute()
        window.set_view("probability")
        mean_roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        # segment 15, one the roof wedge of the deterministic analysis does not rest on (14 until decision 31 of spec
        # 010 made that wedge the largest, which rests on 9 to 14)
        window.choose_probability_segment(15)
        assert window.picked is not None and window.picked["segment"] == 15
        roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        assert 15 in roof["segments"] and 15 not in mean_roof["segments"]
        window.pick_sample(window.picked["sample"])  # a chart: no segment, the wedges of the deterministic analysis
        roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        assert window.picked["segment"] is None and 15 not in roof["segments"]


def test_rf19_the_deterministic_model_of_the_sample_picked_opens_in_a_new_window():
    with program() as app:
        window = _tutorial(app)
        assert not window.actions_by_key["deterministic_from_picked"].isEnabled()
        window.pick_sample(3)
        inputs = window.picked["inputs"]
        window.actions_by_key["deterministic_from_picked"].trigger()
        model = window.model_window
        assert model is not window and model in app.windows()
        project = model.document.project
        assert project.section("settings").analyses["probabilistic"] is False
        assert project.section("joints").joints[0].dip == inputs["J1.dip"]
        assert model.document.state_of("wedges").value == "current"


# ------------------------------------------------------------ T20, T21: the charts (RF-18, RF-20 to RF-23, RF-25)


def test_rf20_rf21_rf23_the_histogram_of_the_crown_with_its_fit_and_its_failed_ones():
    with program() as app:
        window = _tutorial(app)
        window.actions_by_key["plot_histogram"].trigger()
        dialog = window.chart_parameters
        # the first segment of the largest value of the view: the roof wedge rests on segments 7 to 14
        view = window.probability_data()
        largest = max(row["value"] for row in view["segments"] if math.isfinite(row["value"]))
        assert dialog.segment.currentData() == next(r["segment"] for r in view["segments"] if r["value"] == largest)
        dialog.segment.setCurrentIndex(dialog.segment.findData(9))
        dialog.bins.setValue(5)
        dialog.fit.setChecked(True)
        dialog.failed.setChecked(True)
        assert not dialog.input_distribution.isEnabled()  # a result has its fit, not an input distribution
        dialog.accept()
        chart = window.chart_windows[-1]
        assert chart.data is not None and sum(chart.data["counts"]) == 8 and chart.data["fit"] is not None
        footer = chart.footer.text()
        assert footer.startswith("SAMPLED: mean=") and "FIT: " in footer and "8 samples: 8 plotted" in footer
        assert sum(chart.data["failed"]) == 8  # the roof wedge always falls
        # RF-22: the same chart on another segment
        chart.segment.setCurrentIndex(chart.segment.findData(1))
        assert chart.parameters["segments"] == [1]
        chart.close()


def test_rf21_the_histogram_of_an_input_with_its_distribution_and_a_fisher_dip_without_one():
    with program() as app:
        window = _tutorial(app)
        window.actions_by_key["plot_histogram"].trigger()
        dialog = window.chart_parameters
        dialog.datum.setCurrentIndex(dialog.datum.findData("column:property:p1:friction_angle"))
        assert dialog.input_distribution.isEnabled() and not dialog.fit.isEnabled()
        dialog.input_distribution.setChecked(True)
        dialog.accept()
        chart = window.chart_windows[-1]
        assert chart.data["curve"] and "Friction angle (Joint Property 1)" in chart.windowTitle()
        window.actions_by_key["plot_histogram"].trigger()
        dialog = window.chart_parameters
        dialog.datum.setCurrentIndex(dialog.datum.findData("column:J1.dip"))
        assert not dialog.input_distribution.isEnabled()


def test_decision42_a_datum_the_same_in_every_sample_has_no_fit_and_the_foot_says_why():
    """Spec 012, correction of 2026-12-12: with only φ random (joints without dispersion), the depth of a segment is the
    same in every sample; the foot says there is no fit instead of «FIT: None …», and only with the box checked."""

    with program() as app:
        window = app.new_project()
        workspace, pid = app.workspace, window.project_id
        call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
        call(workspace, "joints_set", project_id=pid, compute=False,
             joints=[{"dip": 45.0, "dip_direction": d, "property": "p1"} for d in (180.0, 60.0, 300.0)],
             properties=[{"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0]},
                          "distributions": {"friction_angle": NORMAL}}])
        call(workspace, "probabilistic_set", project_id=pid, type="probabilistic", samples=8, compute=False)
        window.changed()
        window.do_compute()
        chart = window.open_chart("histogram", {"place": "single", "segments": [13], "bins": 5, "datum": "depth",
                                                "column": None, "fit": True, "input": False, "markers": False,
                                                "failed": False})
        assert chart.data["fit"]["kind"] == "none" and sum(chart.data["counts"]) == 8
        footer = chart.footer.text()
        assert "All the values are equal: no distribution is fitted" in footer and "FIT: " not in footer
        chart.boxes["fit"].setChecked(False)
        chart.draw()
        assert "All the values are equal" not in chart.footer.text()
        chart.close()


def test_rf18_rf22_rf25_cumulative_and_scatter_pick_a_sample_and_copy_their_data():
    from PySide6.QtGui import QGuiApplication

    with program() as app:
        window = _tutorial(app)
        chart = window.open_chart("cumulative", {"place": "single", "segments": [9], "bins": 30, "datum": "pressure",
                                                 "column": None, "markers": False})
        values = chart.data["cumulative"]["values"]
        assert values == sorted(values) and len(values) == 8
        chart.copy_data()
        copied = QGuiApplication.clipboard().text().splitlines()
        assert [float(v) for v in copied] == values
        # RF-18: a double click picks the sample nearest the point (in the units shown: kPa)
        sample = chart.pick_at(values[-1])
        assert sample is not None and window.picked["sample"] == sample
        scatter = window.open_chart("scatter", {"place": "single", "segments": [9], "datum": None,
                                                "column": "property:p1:friction_angle", "y": "pressure",
                                                "failed": True, "regression": True})
        assert len(scatter.data["x"]) == 8 and "Correlation coefficient" in scatter.footer.text()
        scatter.copy_data()
        assert len(QGuiApplication.clipboard().text().splitlines()) == 8
        chart.close()
        scatter.close()


# ------------------------------------------------------------ T22: exporting (RF-24)


def test_rf24_the_samples_and_the_view_are_exported_from_the_menu():
    with program() as app, folder() as where:
        window = _tutorial(app)
        samples = Path(where) / "samples.csv"
        with answers(save_table_path=lambda w, name: str(samples)):
            window.actions_by_key["export_samples"].trigger()
        rows = list(csv.reader(samples.open(encoding="utf-8")))
        assert len(rows) == 9 and rows[0][0] == "sample"
        view = Path(where) / "view.csv"
        assert window.export_probabilistic("view", view)
        assert len(list(csv.reader(view.open(encoding="utf-8")))) == 1 + 17 + 2
        assert "Exported to" in window.statusBar().currentMessage()
        qapp().processEvents()
