# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the orientation of the tunnel (spec 013, RF-6 to RF-21; plan, «Acciones»).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others. The sweep is computed only when the
user asks (the button of the panel of the plot, «Analysis → Compute Orientations» or the analyzer: decision 16), in the
background with progress and Cancel. The plot of the axis (a page of the selector, Ctrl+9) takes its data from the API
at the datum the panel chooses (``axis_plot_state``); a double click, «Go to Minimum/Maximum» and the cross dragged put
the axis in the model in a step «Tunnel axis» (decision 20).
"""

from __future__ import annotations

from dataclasses import dataclass

from ogr_ui.i18n import tr

from ogr_infrablock.core.orientation.analysis import KEY
from ogr_infrablock.core.orientation.data import DEFAULT_DATUM
from ogr_infrablock.core.project.document import State
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.said import text_of

#: the commands of «View» that act on the plot of the axis (grey elsewhere, B6)
PLOT_COMMANDS = ("axis_plot_contours", "axis_plot_bars", "axis_plot_minimum", "axis_plot_maximum")


@dataclass
class AxisPlotState:
    """What the plot of the axis shows (RF-11, RF-12, RF-16): the datum, contours or bars («auto»: by the datum,
    decision 22) and the datum of the size of the bubbles of the curve (None: none, decision 23)."""

    datum: str = DEFAULT_DATUM
    chart: str = "auto"
    bubble: str | None = None


class OrientationWindow:
    """The orientation part of the main window."""

    def _build_orientation(self) -> None:
        self.axis_plot_state = AxisPlotState()
        self.orientation_analyzer = None
        self.axis_plot_settings_dialog = None
        self.user_data_dialog = None
        self._plot_cache = None

    # -------------------------------------------------------- the result (RF-9, RF-19)

    def orientation_state(self) -> State:
        return self.document.state_of(KEY)

    def orientation_reason(self) -> str:
        """Why there is no sweep to show ("" when there is one, current or out of date)."""

        from ogr_infrablock.core.messages import say

        state = self.orientation_state()
        if state is State.FAILED:
            return text_of(self.document.results[KEY].error)
        if state is State.MISSING:
            return text_of(say("orientation.no_result"))
        return ""

    def orientation_data(self) -> list[dict]:
        """The data the drop-downs list (those of the program, then those of the user)."""

        got = self.run("orientation_get")
        return [] if got is None else got["data"]

    def plot_datum(self) -> str:
        """The datum of the plot: the one chosen, or the default one when that was a datum of the user since deleted."""

        state = self.axis_plot_state
        names = {d.name for d in self.document.project.section(KEY).user_data}
        from ogr_infrablock.core.orientation.data import BY_KEY

        if state.datum not in BY_KEY and state.datum not in names:
            state.datum = DEFAULT_DATUM
        if state.bubble is not None and state.bubble not in BY_KEY and state.bubble not in names:
            state.bubble = None
        return state.datum

    def axis_plot_data(self, datum: str | None = None) -> dict | None:
        """RF-11 to RF-16: the plot of the datum (the panel's by default) from the API, kept while it and the result
        and the project stay."""

        if self.orientation_reason():
            return None
        datum = datum or self.plot_datum()
        document = self.document
        key = (id(document.results.get(KEY)), id(document.project), datum)
        if self._plot_cache is not None and key in self._plot_cache:
            return self._plot_cache[key]
        plot = self.run("orientation_plot", datum=datum)
        if plot is None:
            return None
        if self._plot_cache is None or next(iter(self._plot_cache))[:2] != key[:2]:
            self._plot_cache = {}
        self._plot_cache[key] = plot
        return plot

    def chart_kind(self, plot: dict | None = None) -> str:
        """Decision 22: «curve» with one angle swept; else contours or bars, as the panel says («auto»: bars for the
        counts)."""

        plot = plot if plot is not None else self.axis_plot_data()
        if plot is None:
            return "contour"
        if len(plot["trends"]) == 1 or len(plot["plunges"]) == 1:
            return "curve"
        chart = self.axis_plot_state.chart
        if chart == "auto":
            return "bars" if plot["integer"] else "contour"
        return chart

    def compute_orientations(self) -> bool:
        """RF-19, RF-21: the sweep in the background, with progress and Cancel; the previous result stays when
        cancelled."""

        from ogr_ui.background import TaskCancelled, run_task

        from ogr_infrablock.api.ops import call
        from ogr_infrablock.core.messages import ProjectError
        from ogr_infrablock.gui.calculation_notice import noticed

        workspace, project_id = self.app.workspace, self.project_id
        done = False
        try:
            # spec 013, decision 38: what the sweep says while it runs, in the progress dialog
            run_task(self, lambda progress: noticed(self, lambda: call(workspace, "orientation_compute",
                                                                       project_id=project_id, progress=progress)),
                     tr("Computing the orientations"))
            done = True
        except TaskCancelled:
            self.statusBar().showMessage(tr("The orientations were not computed: cancelled"), 10000)
        except ProjectError as error:
            self.statusBar().showMessage(text_of(error.said), 10000)
        if self.close_when_done:  # closed while it computed: now that it has stopped (spec 001, RF-16)
            self.close()
            return done
        self.refresh()
        return done

    def _show_orientation(self) -> None:
        """After every change: the commands of the plot with their reasons (B6) and the dialogs that follow the model."""

        plot_view = getattr(self, "current_view", "") == "axis_plot"
        why_view = tr("Only in the plot of the axis")
        reason = self.orientation_reason()
        plot = None if reason or not plot_view else self.axis_plot_data()
        kind = self.chart_kind(plot) if plot is not None else ""
        for key in ("axis_plot_contours", "axis_plot_bars"):
            action = self.actions_by_key[key]
            if not plot_view:
                gate(action, False, why_view)
            elif reason:
                gate(action, False, reason)
            elif kind == "curve":
                gate(action, False, tr("One angle is swept: the plot is a curve"))
            else:
                gate(action, True, "")
            action.setChecked(kind == ("contour" if key == "axis_plot_contours" else "bars"))
        for key in ("axis_plot_minimum", "axis_plot_maximum"):
            gate(self.actions_by_key[key], plot_view and plot is not None,
                 why_view if not plot_view else (reason or tr("No orientation has a value of this datum")))
        gate(self.actions_by_key["export_axis_plot"], not reason, reason)
        for dialog in (self.orientation_analyzer, self.axis_plot_settings_dialog, self.user_data_dialog):
            if dialog is not None and dialog.isVisible():
                dialog.follow_model()

    # -------------------------------------------------------- the plot of the axis (RF-10 to RF-16)

    def set_axis_plot_datum(self, datum: str) -> None:
        self.axis_plot_state.datum = datum
        self.refresh()

    def set_axis_plot_bubble(self, datum: str | None) -> None:
        self.axis_plot_state.bubble = datum
        self.refresh()

    def set_axis_from_plot(self, trend: float | None = None, plunge: float | None = None) -> None:
        """Decision 20: an orientation of the plot in the model (one step «Tunnel axis», rounded to 0.1°); in a shaft,
        or in a sweep of one angle, only what the plot varies (decision 21)."""

        project = self.document.project
        excavation = project.section("excavation")
        axis = {}
        if trend is not None:
            value = round(float(trend) % 360.0, 1) % 360.0
            if value != excavation.trend:
                axis["trend"] = value
        if plunge is not None and not project.section("analysis").shaft:
            value = min(90.0, max(0.0, round(float(plunge), 1)))
            if value != excavation.plunge:
                axis["plunge"] = value
        if axis:
            self.apply_axis(**axis)

    def go_to_extreme(self, which: str) -> None:
        """RF-14: the orientation of the least or the largest value of the plot."""

        plot = self.axis_plot_data()
        place = None if plot is None else plot[which]
        if place is None:
            return
        self.set_axis_from_plot(*self._varied(plot, place["trend"], place["plunge"]))

    @staticmethod
    def _varied(plot: dict, trend: float, plunge: float) -> tuple[float | None, float | None]:
        """Decision 21: in a curve only the angle the sweep varies changes."""

        if len(plot["trends"]) == 1:
            return None, plunge
        if len(plot["plunges"]) == 1:
            return trend, None
        return trend, plunge

    def do_tunnel_axis_plot(self) -> None:
        self.set_view("axis_plot")

    def do_axis_plot_contours(self) -> None:
        self.axis_plot_state.chart = "contour"
        self.refresh()

    def do_axis_plot_bars(self) -> None:
        self.axis_plot_state.chart = "bars"
        self.refresh()

    def do_axis_plot_minimum(self) -> None:
        self.go_to_extreme("minimum")

    def do_axis_plot_maximum(self) -> None:
        self.go_to_extreme("maximum")

    def do_compute_orientations(self) -> None:
        self.compute_orientations()

    def do_export_axis_plot(self, path: str | None = None) -> bool:
        """RF-7: the grid of the plot (its datum) to CSV, in the units of the project."""

        from pathlib import Path

        from ogr_infrablock.gui import questions

        if not path:
            path = questions.save_table_path(self, tr("Tunnel Axis Plot"))  # spec 014, RF-16
            if not path:
                return False
        done = self.run("orientation_export", path=str(path), what="grid", datum=self.plot_datum())
        if done is None:
            return False
        self.statusBar().showMessage(tr("Exported to {name}").format(name=Path(path).name), 5000)
        return True

    # -------------------------------------------------------- the dialogs (RF-3, RF-4, RF-6 to RF-9, RF-17, RF-18)

    def do_tunnel_orientation_analyzer(self) -> None:
        from ogr_infrablock.gui.orientation_dialogs import OrientationAnalyzer

        self._open_orientation_dialog("orientation_analyzer", OrientationAnalyzer)

    def do_axis_plot_settings(self) -> None:
        from ogr_infrablock.gui.orientation_dialogs import AxisPlotSettingsDialog

        self._open_orientation_dialog("axis_plot_settings_dialog", AxisPlotSettingsDialog)

    def do_axis_plot_user_data(self) -> None:
        from ogr_infrablock.gui.orientation_dialogs import UserDataDialog

        self._open_orientation_dialog("user_data_dialog", UserDataDialog)

    def _open_orientation_dialog(self, name: str, kind) -> None:
        """A dialog that is not modal, made once and forgotten when it closes (as the analyzer of combinations)."""

        if getattr(self, name) is None:
            dialog = kind(self)
            dialog.destroyed.connect(lambda *_: setattr(self, name, None))
            setattr(self, name, dialog)
        dialog = getattr(self, name)
        dialog.show()
        dialog.raise_()
