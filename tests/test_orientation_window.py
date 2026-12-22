# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, T11 to T17: the orientation of the tunnel in the window — the actions and their reasons, the plot of the
axis (contours, bars, curve, the axis marked, the alignment, out of date), its panel, the pointer (what it says, the
double click, the minimum and the maximum, the cross dragged), the settings, the analyzer and the data of the user. On
the square section of spec 012 with the joints of the quick-start tutorial and a small sweep."""

from __future__ import annotations

import csv

from _gui import folder, menu_tree, program, qapp

from ogr_infrablock.api.ops import call

SQUARE = [[0.0, 0.0], [10.0, 0.0], [10.0, 8.0], [0.0, 8.0]]
QUICK = ((60.0, 30.0), (60.0, 150.0), (60.0, 270.0))
FIVE = ((45.0, 180.0), (45.0, 60.0), (45.0, 300.0), (65.0, 0.0), (30.0, 135.0))


def _window(app, joints=QUICK, compute: bool = False, **sweep):
    """A window with the square section, these joints (φ 35°), the axis 45/0 and a sweep of 4 trends (0–90°) and 3
    plunges (0–20°) unless ``sweep`` says otherwise."""

    window = app.new_project()
    workspace, pid = app.workspace, window.project_id
    call(workspace, "section_set", project_id=pid, vertices=SQUARE, compute=False)
    call(workspace, "joints_set", project_id=pid, compute=False,
         joints=[{"dip": d, "dip_direction": dd, "property": "p1"} for d, dd in joints],
         properties=[{"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [0.0, 35.0, 0.0]}}])
    call(workspace, "excavation_set", project_id=pid, trend=45.0, compute=False)
    sweep.setdefault("trend", {"maximum": 90.0, "intervals": 3})
    sweep.setdefault("plunge", {"maximum": 20.0, "intervals": 2})
    call(workspace, "orientation_set", project_id=pid, **sweep)
    window.changed()
    if compute:
        assert window.compute_orientations()
    return window


def _plot(window):
    window.set_view("axis_plot")
    return window.page("axis_plot")


# ------------------------------------------------------------ T11: the actions (RF-10, RF-14)


def test_rf10_the_actions_are_in_their_menus_and_grey_with_their_reasons():
    with program() as app:
        window = _window(app)
        actions = window.actions_by_key
        assert actions["tunnel_axis_plot"].shortcut().toString() == "Ctrl+9"
        analysis = [a.data() for a in window.menus["analysis"].actions() if a.data()]
        for key in ("tunnel_orientation_analyzer", "axis_plot_settings", "axis_plot_user_data", "compute_orientations",
                    "export_axis_plot"):
            assert key in analysis, key
        view = [a.data() for a in menu_tree(window.menus["view"]) if a.data()]
        for key in ("tunnel_axis_plot", "axis_plot_contours", "axis_plot_bars", "axis_plot_minimum",
                    "axis_plot_maximum"):
            assert key in view, key
        # B6: what cannot be used says why
        assert not actions["export_axis_plot"].isEnabled()
        assert actions["export_axis_plot"].statusTip().startswith("The sweep of orientations has not been computed")
        assert not actions["axis_plot_contours"].isEnabled()
        assert actions["axis_plot_contours"].statusTip() == "Only in the plot of the axis"
        # the selector has the plot, which can always be shown (its page offers to compute)
        selector = window.view_selector
        index = selector.findData("axis_plot")
        assert selector.itemText(index) == "Tunnel Axis Plot" and selector.model().item(index).isEnabled()
        actions["tunnel_axis_plot"].trigger()
        assert window.current_view == "axis_plot" and actions["tunnel_axis_plot"].isChecked()
        assert actions["axis_plot_contours"].statusTip().startswith("The sweep of orientations has not been computed")


# ------------------------------------------------------------ T12: the view (RF-11 to RF-13, RF-16, RF-18)


def test_rf11_rf13_rf16_without_a_result_the_page_says_why_and_computes_the_contours():
    with program() as app:
        window = _window(app)
        page = _plot(window)
        assert page.empty.isVisibleTo(page) and not page.canvas.isVisibleTo(page)
        assert page.reason.text().startswith("The sweep of orientations has not been computed")
        page.compute.click()
        assert window.orientation_state().value == "current"
        assert page.canvas.isVisibleTo(page) and page.kind == "contour"
        assert page.plot["datum"] == "max_pressure"  # RF-16
        # RF-13: the cross at the axis of the model, 45/0
        assert page.cross[0].get_xdata()[0] == 45.0 and page.cross[1].get_ydata()[0] == 0.0
        from matplotlib.text import Text

        assert any(text.get_text() == "Max. Pressure for FS=1.000, kPa" for text in page.figure.findobj(Text))
        # the commands of the plot follow it
        assert window.actions_by_key["axis_plot_contours"].isChecked()
        assert window.actions_by_key["axis_plot_minimum"].isEnabled()
        # «Compute» of the main window does not compute the sweep (decision 16)
        assert window.actions_by_key["compute"].statusTip() != ""


def test_rf11_the_counts_are_bars_by_default_and_the_view_can_switch():
    with program() as app:
        window = _window(app, compute=True)
        page = _plot(window)
        window.set_axis_plot_datum("falling")
        assert page.kind == "bars" and page.marker.get_text() == "Tunnel"
        assert window.actions_by_key["axis_plot_bars"].isChecked()
        window.actions_by_key["axis_plot_contours"].trigger()
        assert page.kind == "contour"
        window.actions_by_key["axis_plot_bars"].trigger()
        window.set_axis_plot_datum("min_fs")
        assert page.kind == "bars"  # what the user chose stays


def test_rf12_rf18_one_angle_is_a_curve_with_bubbles_and_the_alignment():
    with program() as app:
        window = _window(app, axis="trend", trace=[{"trend": 30.0, "plunge": 0.0, "label": "Ramp A"}])
        assert window.compute_orientations()
        page = _plot(window)
        assert page.kind == "curve"
        assert page.marker.get_data()[0][0] == 45.0  # the red dot at the trend of the axis
        for key in ("axis_plot_contours", "axis_plot_bars"):
            action = window.actions_by_key[key]
            assert not action.isEnabled() and action.statusTip() == "One angle is swept: the plot is a curve"
        assert any(a.get_text() == "Ramp A" for a in page.axes.texts)
        before = len(page.axes.collections)
        window.set_axis_plot_bubble("weight")
        assert len(page.axes.collections) == before + 1
        assert window.view_panel.axis_bubble.isEnabled()


def test_rf9_rf19_a_result_out_of_date_is_drawn_with_a_warning():
    with program() as app:
        window = _window(app, compute=True)
        page = _plot(window)
        assert not page.banner.isVisibleTo(page)
        window.run("excavation_set", rock_unit_weight=20.0, compute=False)
        window.changed()
        assert page.canvas.isVisibleTo(page) and page.banner.text().startswith("Out of date")
        # moving the axis leaves it current (decision 16)
        window.run("excavation_set", rock_unit_weight=27.0, compute=False)
        window.apply_axis(trend=60.0)
        assert not page.banner.isVisibleTo(page)


# ------------------------------------------------------------ T13: the panel (RF-10 to RF-12, RF-16)


def test_rf10_rf12_the_panel_chooses_the_datum_and_says_the_extremes():
    with program() as app:
        window = _window(app, compute=True)
        _plot(window)
        panel = window.view_panel
        assert panel.pages.currentWidget() is panel.axis_plot
        assert panel.axis_datum.count() == 15 and panel.axis_datum.currentData() == "max_pressure"
        assert panel.axis_datum.currentText() == "Max. Pressure for FS=1.000"
        summary = panel.axis_summary.text()
        assert "4 orientations" not in summary and "12 orientations × 1 combinations: 12 calculations" in summary
        assert "Maximum: " in summary and "at trend" in summary
        assert not panel.axis_bubble.isEnabled()
        assert panel.axis_bubble.toolTip() == "Only in a curve: sweep one angle in the settings"
        panel.axis_datum.setCurrentIndex(panel.axis_datum.findData("volume"))
        panel.axis_datum.activated.emit(panel.axis_datum.currentIndex())
        assert window.axis_plot_state.datum == "volume" and window.page("axis_plot").plot["datum"] == "volume"


# ------------------------------------------------------------ T14: the pointer (RF-13 to RF-15)


def test_rf14_rf15_the_pointer_says_the_node_and_a_double_click_moves_the_axis():
    with program() as app:
        window = _window(app, compute=True)
        page = _plot(window)
        text = page.readout_at(31.0, 9.0)
        assert text.startswith("Trend 30°, plunge 10°: ") and text.endswith("kPa")
        page.double_clicked(61.234, 9.96)
        excavation = window.document.project.section("excavation")
        assert (excavation.trend, excavation.plunge) == (61.2, 10.0)
        assert window.document.history.steps()[-1] == "Tunnel axis"
        assert window.orientation_state().value == "current"
        assert page.cross[0].get_xdata()[0] == 61.2
        menu = page.context_menu()
        assert [a.data() for a in menu.actions()] == ["axis_plot_minimum", "axis_plot_maximum"]
        window.actions_by_key["axis_plot_maximum"].trigger()
        plot = window.axis_plot_data()
        excavation = window.document.project.section("excavation")
        assert (excavation.trend, excavation.plunge) == (plot["maximum"]["trend"], plot["maximum"]["plunge"])


def test_rf13_the_cross_and_the_dot_are_dragged():
    with program() as app:
        window = _window(app, compute=True)
        page = _plot(window)
        qapp().processEvents()
        page.canvas.draw()
        x, y = page.axes.transData.transform((45.0, 0.0))
        assert page.near_marker(x, y + 40) and not page.near_marker(x + 60, y + 40)
        page.dragging = True
        page.drag_to(30.0, 10.0)
        assert page.cross[0].get_xdata()[0] == 30.0
        page.drop_at(30.0, 10.0)
        excavation = window.document.project.section("excavation")
        assert (excavation.trend, excavation.plunge) == (30.0, 10.0) and not page.dragging
        # in a curve, the dot moves only the angle swept (decision 21)
        window.run("orientation_set", axis="trend")
        window.compute_orientations()
        page.drop_at(80.0, None)
        excavation = window.document.project.section("excavation")
        assert (excavation.trend, excavation.plunge) == (80.0, 10.0)


# ------------------------------------------------------------ T15: the settings (RF-3, RF-4, RF-10, RF-18, RF-21)


def test_rf3_rf18_rf21_the_settings_say_what_they_cost_refuse_what_is_wrong_and_apply_in_one_step():
    with program() as app:
        window = _window(app)
        window.actions_by_key["axis_plot_settings"].trigger()
        dialog = window.axis_plot_settings_dialog
        form = dialog.form
        _minimum, maximum, intervals = form.boxes["trend"]
        assert maximum.value() == 90.0 and intervals.value() == 3
        assert form.cost.text().startswith("12 calculations of the wedges")
        assert not form.every.isEnabled() and form.every.toolTip() == "There are three joints: one combination only"
        intervals.setValue(9)
        assert form.cost.text().startswith("30 calculations of the wedges")
        maximum.setValue(-10.0)
        ok = dialog.buttons.button(dialog.buttons.StandardButton.Ok)
        assert not ok.isEnabled() and "the maximum must be greater than the minimum" in ok.toolTip()
        maximum.setValue(180.0)
        assert ok.isEnabled()
        dialog.add_trace_point(40.0, 5.0, "Bend")
        dialog.combine.setCurrentIndex(dialog.combine.findData("mean"))
        assert dialog.apply()
        part = window.document.project.section("orientation")
        assert part.trend.maximum == 180.0 and part.trend.intervals == 9 and part.combine == "mean"
        assert part.trace[0].label == "Bend" and window.document.history.steps()[-1] == "Tunnel orientation settings"
        dialog.defaults()
        assert form.boxes["trend"][1].value() == 360.0 and form.boxes["trend"][2].value() == 36
        dialog.close()


def test_rf3_in_a_shaft_only_the_trend_is_swept():
    with program() as app:
        window = _window(app)
        window.run("settings_set", mode="shaft")
        window.refresh()
        window.actions_by_key["axis_plot_settings"].trigger()
        form = window.axis_plot_settings_dialog.form
        item = form.axis.model().item(form.axis.findData("trend_plunge"))
        assert not item.isEnabled() and item.toolTip().startswith("In a vertical shaft only the trend is swept")
        window.axis_plot_settings_dialog.close()


# ------------------------------------------------------------ T16: the analyzer (RF-6 to RF-9, RF-20)


def test_rf6_rf7_rf8_the_analyzer_lists_uses_copies_and_exports():
    with program() as app:
        window = _window(app)
        window.actions_by_key["tunnel_orientation_analyzer"].trigger()
        analyzer = window.orientation_analyzer
        assert analyzer.critical_label.text() == "Press Compute Critical Orientations"
        assert not analyzer.use_button.isEnabled()
        analyzer.datum.setCurrentIndex(analyzer.datum.findData("min_fs"))
        assert analyzer.compute()
        found = analyzer.found
        assert found["datum"] == "min_fs" and found["rows"] and analyzer.table.rowCount() == len(found["rows"])
        headers = [analyzer.table.horizontalHeaderItem(c).text() for c in range(analyzer.table.columnCount())]
        assert headers == ["Combination", "Joints", "Tunnel Trend", "Tunnel Plunge", "Min. Factor of Safety"]
        assert analyzer.table.item(0, 0).font().bold() and analyzer.critical_label.text().startswith("Minimum value")
        analyzer.critical["maximum"].setChecked(True)
        assert analyzer.found["critical"] == "maximum"
        analyzer.table.sortItems(2)
        analyzer.table.selectRow(0)
        row = analyzer.selected_row()
        assert analyzer.use_button.isEnabled()
        analyzer.use_selected()
        excavation = window.document.project.section("excavation")
        assert (excavation.trend, excavation.plunge) == (row["trend"], row["plunge"])
        assert window.document.history.steps()[-1] == "Use orientation"
        analyzer.copy()
        assert qapp().clipboard().text().splitlines()[0].startswith("Combination\tJoints")
        with folder() as where:
            path = where / "list.csv"
            assert analyzer.export(str(path))
            rows = list(csv.reader(open(path, encoding="utf-8")))
            assert rows[0][-1] == "Min. Factor of Safety" and len(rows) == 1 + len(analyzer.found["rows"])
        # RF-9: out of date after a change of the model
        window.run("excavation_set", rock_unit_weight=20.0, compute=False)
        window.changed()
        assert analyzer.state.text().startswith("Out of date")
        analyzer.close()


def test_rf4_rf20_with_every_combination_the_analyzer_explains_the_least_pressure():
    with program() as app:
        window = _window(app, joints=FIVE, trend={"minimum": 30.0, "maximum": 60.0, "intervals": 1},
                         plunge={"maximum": 10.0, "intervals": 1})
        window.actions_by_key["tunnel_orientation_analyzer"].trigger()
        analyzer = window.orientation_analyzer
        assert analyzer.form.every.isEnabled()
        analyzer.form.every.setChecked(True)
        assert analyzer.form.cost.text().startswith("40 calculations")
        assert analyzer.compute()
        assert window.document.project.section("orientation").all_combinations
        assert analyzer.note.text().startswith("With every combination this list is of each combination apart")
        analyzer.critical["maximum"].setChecked(True)
        assert analyzer.note.text() == ""
        analyzer.close()


# ------------------------------------------------------------ T17: the data of the user (RF-17)


def test_rf17_a_datum_of_the_user_is_checked_as_it_is_written_and_reaches_the_lists():
    with program() as app:
        window = _window(app, compute=True)
        window.actions_by_key["axis_plot_user_data"].trigger()
        dialog = window.user_data_dialog
        assert dialog.variables.count() == 17 and dialog.functions.count() == 14 and dialog.operators.count() == 7
        assert "(kPa)" in dialog.variables.item(14).text()
        dialog.name.setText("Index")
        dialog.expression.setText("max_pressure * ")
        assert not dialog.save_button.isEnabled() and dialog.check.text().startswith("Equation: the expression is "
                                                                                     "not valid")
        dialog.expression.setText("max_pressure * foo")
        assert "«foo» is not a datum (character 16)" in dialog.check.text()
        dialog.expression.setText("max_pressure * ")
        dialog.insert(dialog.variables.item(13))  # apex_height
        assert dialog.expression.text() == "max_pressure * apex_height" and dialog.save_button.isEnabled()
        assert dialog.save()
        assert window.document.history.steps()[-1] == "Tunnel orientation settings"
        assert dialog.list.count() == 1 and dialog.list.item(0).text() == "Index: max_pressure * apex_height"
        panel = window.view_panel
        _plot(window)
        assert panel.axis_datum.findData("Index") == 15
        window.set_axis_plot_datum("Index")
        assert window.page("axis_plot").plot["datum"] == "Index"
        dialog.name.setText("volume")
        assert not dialog.save_button.isEnabled() and "is already a datum" in dialog.check.text()
        dialog.list.setCurrentRow(0)
        assert dialog.delete()
        assert dialog.list.count() == 0 and window.plot_datum() == "max_pressure"
        dialog.close()
