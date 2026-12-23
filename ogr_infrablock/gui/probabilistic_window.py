# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the probabilistic analysis (spec 012, RF-2, RF-4 to RF-9, RF-14 to RF-25; plan,
«Muestra elegida», «Gráficas»).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others. The menu «Statistics» (grey with its
reason in a deterministic project, B6): the variables of the joints in «Input Data», those of the bolts, the shotcrete
and the field stress in a dialog of their own, the charts and the CSV. The probability view takes its data from the
API at the datum and percentile of the panel (``probability_state``). A sample chosen (a segment of the view, a double
click on a chart) is the «picked» one: its wedges, computed again by the API, take the place of the mean wedges in every
view until «Show Mean Wedges», a change of the model or a new calculation (decision 25).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from PySide6.QtWidgets import QMenu

from ogr_ui.i18n import tr

from ogr_infrablock.core.probabilistic.analysis import KEY
from ogr_infrablock.core.project.document import State
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.said import text_of

#: the actions of «Statistics» that need the probabilistic analysis, and those that need its result
SETTING_ACTIONS = ("statistics_joint_orientations", "statistics_joint_properties", "statistics_bolts",
                   "statistics_shotcrete", "statistics_field_stress")
RESULT_ACTIONS = ("plot_histogram", "plot_cumulative", "plot_scatter", "export_samples", "export_probability_view")


@dataclass
class ProbabilityState:
    """What the probability view shows (RF-14, RF-16): the datum, the percentile and the segments chosen."""

    datum: str = "pressure"
    percentile: float = 100.0
    segments: list = field(default_factory=list)


class ProbabilisticWindow:
    """The probabilistic part of the main window."""

    def _build_probabilistic(self) -> None:
        self.probability_state = ProbabilityState()
        #: the sample picked: {"sample", "data" (its wedges), "result" (the result it belongs to)} or None
        self.picked = None
        self.chart_windows: list = []
        self.statistics_dialog = None
        self.probability_options_dialog = None
        self._probability_cache = None

    # -------------------------------------------------------- the state of the analysis (RF-2, RF-9)

    def probabilistic_on(self) -> bool:
        return bool(self.document.project.section("settings").analyses.get(KEY))

    def probabilistic_result(self):
        """The probabilistic result of the model in use, or None."""

        document = self.document
        if document.state_of(KEY) is not State.CURRENT:
            return None
        result = document.results.get(KEY)
        return result if result is not None and result.data is not None else None

    def probability_reason(self) -> str:
        """Why there is no probabilistic result to show ("" when there is one)."""

        from ogr_infrablock.core.messages import say

        if not self.probabilistic_on():
            return text_of(say("probabilistic.deterministic"))
        document = self.document
        if document.state_of(KEY) is State.FAILED:
            return text_of(document.results[KEY].error)
        if self.probabilistic_result() is None:
            return text_of(say("probabilistic.no_result"))
        return ""

    def probability_data(self) -> dict | None:
        """RF-14: the probability view at the datum and percentile of the panel (from the API, kept while they and the
        result stay)."""

        result = self.probabilistic_result()
        if result is None:
            return None
        state = self.probability_state
        key = (id(result), state.datum, state.percentile)
        if self._probability_cache is None or self._probability_cache[0] != key:
            view = self.run("probability_view", datum=state.datum, percentile=state.percentile)
            if view is None:
                return None
            self._probability_cache = (key, view)
        return self._probability_cache[1]

    def _show_probabilistic(self) -> None:
        """After every change: the actions of «Statistics» with their reasons (B6), the picked sample dropped when its
        result is no longer the one in use, and the status bar."""

        on = self.probabilistic_on()
        why = text_of_deterministic()
        for key in SETTING_ACTIONS:
            gate(self.actions_by_key[key], on, why)
        reason = self.probability_reason()
        for key in RESULT_ACTIONS:
            gate(self.actions_by_key[key], not reason, reason)
        result = self.probabilistic_result()
        if self.picked is not None and (result is None or self.picked["result"] is not result):
            self.picked = None
        gate(self.actions_by_key["show_mean_wedges"], self.picked is not None, tr("No sample is picked: the views show "
                                                                                  "the mean wedges"))
        gate(self.actions_by_key["deterministic_from_picked"], self.picked is not None,
             tr("Pick a sample first: a segment of the probability view, or a double click on a chart"))
        label = self.status_slot("probabilistic")
        if on and result is None:
            from ogr_infrablock.core.messages import say

            label.setText(text_of(say("probabilistic.not_computed")))
        elif self.picked is not None:
            label.setText(tr("Picked sample {number}").format(number=self.picked["sample"] + 1))
        else:
            label.setText("")
        label.setVisible(bool(label.text()))
        for window in list(self.chart_windows):
            window.follow_result()

    # -------------------------------------------------------- the sample picked (RF-16 to RF-19)

    def pick_sample(self, sample: int | None, segment: int | None = None) -> None:
        """RF-16, RF-18: show the wedges of ``sample`` (from 0) in every view, or the mean wedges with None. Decision 46:
        picked from a ``segment`` of the probability view, its scaled wedges are those placed on that segment."""

        result = self.probabilistic_result()
        if sample is None or result is None:
            self.picked = None
        else:
            data = self.run("probabilistic_sample", sample=int(sample), segment=segment,
                            datum=self.probability_state.datum)
            if data is None:
                return
            self.picked = {"sample": int(sample), "segment": segment, "data": data["wedges"], "inputs": data["inputs"],
                           "result": result}
        self.refresh()

    def picked_wedges(self) -> dict | None:
        """The wedges of the sample picked, when there is one of the result in use (decision 25)."""

        if self.picked is not None and self.picked["result"] is self.probabilistic_result():
            return self.picked["data"]
        return None

    def choose_probability_segment(self, segment: int, add: bool = False) -> None:
        """RF-16: choose ``segment`` (``add``: to those chosen) and show its critical sample at the percentile."""

        self.choose_probability_segments([segment], add)

    def choose_probability_segments(self, segments, add: bool = False) -> None:
        """RF-16 and decision 53: choose ``segments``, one or those of a drag (``add``: one goes into those chosen or
        out of them, several go into them), and show the critical sample of the one with the worst value."""

        state = self.probability_state
        if not add:
            state.segments = sorted(set(segments))
        elif len(segments) == 1:
            state.segments = sorted(set(state.segments) ^ set(segments))
        else:
            state.segments = sorted(set(state.segments) | set(segments))
        view = self.probability_data()
        worst = None if view is None or not state.segments else self.worst_row(view, state.segments)
        if worst is None or worst["sample"] is None:
            self.refresh()
        else:
            self.pick_sample(worst["sample"], worst["segment"])

    def worst_row(self, view: dict, segments) -> dict:
        """The row of ``view`` of the segment with the worst value among ``segments`` (the least factor of safety, the
        largest of any other datum; the first of the equal ones, one without a wedge last)."""

        way = -1.0 if view["datum"] == "fs" else 1.0
        rows = [view["segments"][n - 1] for n in segments]
        return max(rows, key=lambda row: (not math.isnan(row["value"]), 0.0 if math.isnan(row["value"])
                                          else way * row["value"]))

    def probability_menu(self, segment: int, where) -> None:
        """Decision 53: the menu of the right button of the probability view, with the charts of the segments marked
        (that of the pointer, if it is not one of them) and the options of the view."""

        if segment and segment not in self.probability_state.segments:
            self.choose_probability_segment(segment)
        menu = QMenu(self)
        for key in ("plot_histogram", "plot_cumulative", "plot_scatter"):
            menu.addAction(self.actions_by_key[key])
        menu.addSeparator()
        menu.addAction(self.actions_by_key["probability_display_options"])
        self.context_menu = menu
        menu.popup(where)

    def set_probability_datum(self, datum: str) -> None:
        self.probability_state.datum = datum
        self.refresh()

    def set_probability_percentile(self, percentile: float) -> None:
        self.probability_state.percentile = float(percentile)
        self.refresh()

    def do_show_mean_wedges(self) -> None:
        """RF-17: the mean wedges back in every view."""

        self.pick_sample(None)

    def do_deterministic_from_picked(self) -> None:
        """RF-19: a new project, deterministic and without variables, with the values of the sample picked."""

        if self.picked is None:
            return
        done = self.run("probabilistic_model", sample=self.picked["sample"], compute=False)
        if done is None:
            return
        window = self.app._show(done["project_id"])
        window.changed()
        self.model_window = window

    # -------------------------------------------------------- the menu «Statistics» (RF-4 to RF-8)

    def do_statistics_joint_orientations(self) -> None:
        """RF-4: the orientations of the joints with their statistics, in «Input Data»."""

        self.do_input_data("joints")

    def do_statistics_joint_properties(self) -> None:
        """RF-5: the joint properties with their distributions, in «Input Data»."""

        self.do_input_data("properties")

    def _statistics(self, area: str) -> None:
        from ogr_infrablock.gui.statistics_dialog import StatisticsDialog

        if self.statistics_dialog is not None:
            self.statistics_dialog.close()
        self.statistics_dialog = StatisticsDialog(self, area)
        self.statistics_dialog.show()

    def do_statistics_bolts(self) -> None:
        self._statistics("bolts")

    def do_statistics_shotcrete(self) -> None:
        self._statistics("shotcrete")

    def do_statistics_field_stress(self) -> None:
        self._statistics("stress")

    # -------------------------------------------------------- the probability view (RF-14, RF-15)

    def do_probability_view(self) -> None:
        self.set_view("probability")

    def do_probability_display_options(self) -> None:
        from ogr_infrablock.gui.charts import ProbabilityOptionsDialog

        dialog = ProbabilityOptionsDialog(self, self.document.project.section("views").probability)
        self.probability_options_dialog = dialog
        dialog.applied.connect(lambda options: self.run("probability_display_set", **options))
        dialog.applied.connect(lambda _options: self.refresh())
        dialog.show()

    # -------------------------------------------------------- charts and CSV (RF-20 to RF-25)

    def _chart(self, kind: str) -> None:
        from ogr_infrablock.gui.charts import ChartParametersDialog

        dialog = ChartParametersDialog(self, kind)
        self.chart_parameters = dialog
        dialog.accepted.connect(lambda: self.open_chart(kind, dialog.parameters()))
        dialog.open()

    def open_chart(self, kind: str, parameters: dict):
        from ogr_infrablock.gui.charts import ChartWindow

        window = ChartWindow(self, kind, parameters)
        self.chart_windows.append(window)
        window.destroyed.connect(lambda *_: self.chart_windows.remove(window) if window in self.chart_windows else None)
        window.show()
        return window

    def do_plot_histogram(self) -> None:
        self._chart("histogram")

    def do_plot_cumulative(self) -> None:
        self._chart("cumulative")

    def do_plot_scatter(self) -> None:
        self._chart("scatter")

    def export_probabilistic(self, what: str, path=None) -> bool:
        """RF-24: the CSV of the samples or of the probability view (the path is asked for unless given)."""

        from ogr_infrablock.gui import questions

        if path is None:
            path = questions.save_table_path(self, tr("Samples") if what == "samples" else tr("Probability View"))
            if not path:
                return False
        state = self.probability_state
        done = self.run("probabilistic_export", path=str(path), what=what, datum=state.datum,
                        percentile=state.percentile)
        if done is not None:
            self.statusBar().showMessage(tr("Exported to {path}").format(path=done["path"]), 5000)
        return done is not None

    def do_export_samples(self) -> None:
        self.export_probabilistic("samples")

    def do_export_probability_view(self) -> None:
        self.export_probabilistic("view")


def text_of_deterministic() -> str:
    from ogr_infrablock.core.messages import say

    return text_of(say("probabilistic.deterministic"))
