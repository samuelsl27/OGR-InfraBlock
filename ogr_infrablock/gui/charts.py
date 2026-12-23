# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The charts of the probabilistic analysis and the options of its view (spec 012, RF-15, RF-18, RF-20 to RF-23, RF-25;
decisions 23, 25, 27 to 31, 35; plan, «Gráficas»).

A dialog of the parameters of a histogram, a cumulative or a scatter (the datum or the data, the place: one segment,
several or an end wedge, the intervals and what is drawn over), and a window that is not modal with the chart of
matplotlib and its tool bar (zoom and pan), the selector «Segment to View», the boxes of what is drawn over, «Copy
Data» and the statistics under it. A double click on the chart picks the sample nearest the point (RF-18). The data
come from the API (``probabilistic_values``, ``probabilistic_scatter``, ``probabilistic_nearest``), in internal units:
the window shows them in those of the project.
"""

from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.gui.said import said_of, text_of

#: decision 27: the data a result gives, as the reference names them («Data Type»)
RESULT_TEXTS = {"pressure": "Support Pressure", "depth": "Wedge Depth", "weight": "Wedge Weight",
                "fs": "Factor of Safety"}
RESULT_QUANTITIES = {"pressure": "stress", "depth": "length", "weight": "force", "fs": None}
#: the kinds of chart, as the menu names them
KIND_TEXTS = {"histogram": "Histogram", "cumulative": "Cumulative", "scatter": "Scatter"}
#: the boxes on top of the window of a chart; a table, so that the test of the Spanish sees its keys (spec 012,
# correction of 2026-12-12, T28: three of them had no Spanish)
OPTION_TEXTS = {"fit": "Best Fit Distribution", "input": "Input Distribution", "markers": "Markers",
                "failed": "Show Failed Wedges", "regression": "Show Regression Line", "sampler": "Sampler",
                "relative": "Relative Frequency"}
#: the places of a chart (RF-20)
PLACE_TEXTS = {"single": "Single Segment", "multiple": "Multiple Segments", "end": "End Wedge"}
END_TEXTS = {"near": "Near End Wedge", "far": "Far End Wedge"}
#: RF-15: what the probability view writes
VALUES_TEXTS = {"all": "Show All Values", "min_max": "Minimum and Maximum Values", "none": "No Values"}


def column_text(column: dict) -> str:
    """The name of an input column in the active language (its English text with its fields)."""

    text = column["text"]
    fields = {k: (tr(v["term"]) if isinstance(v, dict) else v) for k, v in text["fields"].items()}
    return tr(text["template"]).format(**fields)


def segment_texts(section, units: str) -> list[str]:
    """«Segment 9: (273, 320) to (272, 320)» of each segment, as the reference lists them (capture 097), in the length
    unit of the project and with the least decimals that tell the two ends of every segment apart, the same in the
    whole list (decision 51: with none, a short segment went «from (51, 56) to (51, 56)»)."""

    if not section:
        return []
    points = np.array([_to_shown(p, "length", units) for p in section])
    for places in range(7):
        written = [f"({x:.{places}f}, {y:.{places}f})" for x, y in points]
        if all(a != b for a, b in zip(written, written[1:] + written[:1])):
            break
    return [tr("Segment {number}: {start} to {end}").format(number=k + 1, start=written[k],
                                                            end=written[(k + 1) % len(written)])
            for k in range(len(written))]


def segments_text(numbers) -> str:
    """The numbers of several segments, those that follow one another as a range: «5–16, 20»."""

    runs: list[list[int]] = []
    for number in sorted(numbers):
        if runs and number == runs[-1][1] + 1:
            runs[-1][1] = number
        else:
            runs.append([number, number])
    return ", ".join(str(a) if a == b else f"{a}, {b}" if b == a + 1 else f"{a}–{b}" for a, b in runs)


def _to_shown(values, quantity: str | None, units: str) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    if quantity is None or values.size == 0:
        return values
    from ogr_coreblock.units import from_internal

    return np.asarray(from_internal(values, unit_systems.quantity(quantity), unit_systems.system(units)), dtype=float)


def _symbol(quantity: str | None, units: str) -> str:
    return "" if quantity is None else unit_systems.system(units).symbol(unit_systems.quantity(quantity))


# ------------------------------------------------------------ the parameters (RF-20, RF-22)


class ChartParametersDialog(QDialog):
    """The parameters of a chart of ``kind`` (histogram, cumulative, scatter); ``parameters()`` gives them."""

    def __init__(self, window, kind: str) -> None:
        super().__init__(window)
        self.window_ = window
        self.kind = kind
        self.setWindowTitle(tr("{kind} Plot Parameters").format(kind=tr(KIND_TEXTS[kind])))
        result = window.probabilistic_result()
        self.columns = list(result.data["columns"]) if result is not None else []
        section = window.document.project.section("section")
        self.section = [tuple(v) for v in section.vertices] if section is not None else []
        texts = segment_texts(self.section, window.document.project.units)
        form = QFormLayout()
        self.datum = self._data_combo("datum")
        form.addRow(tr("X-Axis Data") if kind == "scatter" else tr("Data Type"), self.datum)
        self.y_datum = None
        if kind == "scatter":
            self.y_datum = self._data_combo("y_datum")
            self.y_datum.setCurrentIndex(min(1, self.y_datum.count() - 1))
            form.addRow(tr("Y-Axis Data"), self.y_datum)
        # the place
        place = QGroupBox(tr("Location"))
        inside = QVBoxLayout(place)
        self.place_group = QButtonGroup(self)
        self.place_buttons = {}
        for key, text in PLACE_TEXTS.items():
            button = QRadioButton(tr(text))
            button.setObjectName("place_" + key)
            self.place_group.addButton(button)
            self.place_buttons[key] = button
        self.segment = QComboBox()
        self.segment.setObjectName("single_segment")
        for number, text in enumerate(texts, start=1):
            self.segment.addItem(text, number)
        self.segments = QListWidget()
        self.segments.setObjectName("multiple_segments")
        self.segments.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.segments.setMinimumHeight(90)
        self.segments.setMaximumHeight(120)
        chosen = set(window.probability_state.segments)
        for number, text in enumerate(texts, start=1):
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, number)
            self.segments.addItem(item)
            item.setSelected(number in chosen)
        self.segments_hint = QLabel(tr("In the probability view, drag along the segments, or press Ctrl and click, to "
                                       "mark them; the right button draws their charts"))
        self.segments_hint.setObjectName("segments_hint")
        self.segments_hint.setWordWrap(True)
        self.segments_hint.setStyleSheet(f"color: {theme_color('muted')};")
        self.end = QComboBox()
        self.end.setObjectName("end_wedge")
        for key, text in END_TEXTS.items():
            self.end.addItem(tr(text), key)
        inside.addWidget(self.place_buttons["single"])
        inside.addWidget(self.segment)
        inside.addWidget(self.place_buttons["multiple"])
        inside.addWidget(self.segments)
        inside.addWidget(self.segments_hint)
        inside.addWidget(self.place_buttons["end"])
        inside.addWidget(self.end)
        if len(chosen) > 1:
            self.place_buttons["multiple"].setChecked(True)
        else:
            self.place_buttons["single"].setChecked(True)
            if chosen:
                self.segment.setCurrentIndex(self.segment.findData(next(iter(chosen))))
            else:
                self.segment.setCurrentIndex(self.segment.findData(_highest(window)))
        # what is drawn
        self.bins = QSpinBox()
        self.bins.setObjectName("intervals")
        self.bins.setRange(1, 50_000)
        self.bins.setValue(30)
        self.relative = QCheckBox(tr("Relative Frequency"))
        self.relative.setObjectName("relative")
        self.relative.setToolTip(tr("Each bar as its share of the samples plotted (they add up to 1), not as a count"))
        self.fit = QCheckBox(tr("Best Fit Distribution"))
        self.input_distribution = QCheckBox(tr("Plot Input Distribution"))
        self.markers = QCheckBox(tr("Attach Markers to Distribution"))
        self.failed = QCheckBox(tr("Show Failed Wedges"))
        self.regression = QCheckBox(tr("Show Regression Line"))
        self.regression.setChecked(True)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(place)
        options = QFormLayout()
        if kind != "scatter":
            options.addRow(tr("Number of Intervals"), self.bins)
        layout.addLayout(options)
        for box in ((self.relative, self.fit, self.input_distribution, self.markers, self.failed) if kind == "histogram" else
                    (self.markers,) if kind == "cumulative" else (self.failed, self.regression)):
            layout.addWidget(box)
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setStyleSheet(f"color: {theme_color('muted')};")
        layout.addWidget(self.note)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.datum.currentIndexChanged.connect(self._follow)
        if self.y_datum is not None:
            self.y_datum.currentIndexChanged.connect(self._follow)
        self.place_group.buttonToggled.connect(lambda *_: self._follow())
        self._follow()
        open_at_content_size(self, QSize(420, 0))  # its wrapped texts whole: without it the list lies on the hint

    def showEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().showEvent(event)
        marked = self.segments.selectedItems()
        if marked:  # those marked in the view, in sight: a list scrolls only once it has its size
            self.segments.scrollToItem(marked[0], QListWidget.ScrollHint.PositionAtTop)

    def _data_combo(self, name: str) -> QComboBox:
        combo = QComboBox()
        combo.setObjectName(name)
        for key, text in RESULT_TEXTS.items():
            combo.addItem(tr(text), "result:" + key)
        for column in self.columns:
            combo.addItem(column_text(column), "column:" + column["name"])
        return combo

    @staticmethod
    def _split(data: str) -> tuple[str, str]:
        """(``result`` or ``column``, its key) of an item of a combo of data."""

        kind, _, key = data.partition(":")
        return kind, key

    def _follow(self) -> None:
        """B6: what cannot be drawn is grey with its reason; the places of an input are those of the failures."""

        kind, key = self._split(self.datum.currentData())
        place = self.place()
        for name, widget in (("single", self.segment), ("multiple", self.segments), ("end", self.end)):
            widget.setEnabled(place == name)
        result = kind == "result"
        self.fit.setEnabled(result)
        self.fit.setToolTip("" if result else tr("The best fit is of a result: an input has its input distribution"))
        scalar = not result and next((c for c in self.columns if c["name"] == key), {}).get("distribution") is not None
        self.input_distribution.setEnabled(scalar)
        self.input_distribution.setToolTip("" if scalar else tr(
            "Only an input variable with a distribution of its own (not the dip of a Fisher orientation)"))
        self.note.setText("" if result else tr("An input variable is plotted in the samples with a wedge in the place"))

    def place(self) -> str:
        return next(key for key, button in self.place_buttons.items() if button.isChecked())

    def location(self) -> dict:
        place = self.place()
        if place == "end":
            return {"end": self.end.currentData()}
        if place == "multiple":
            numbers = [item.data(Qt.ItemDataRole.UserRole) for item in self.segments.selectedItems()]
            return {"segments": sorted(numbers) or [self.segment.currentData()]}
        return {"segments": [self.segment.currentData()]}

    def parameters(self) -> dict:
        kind, key = self._split(self.datum.currentData())
        out = {"place": self.place(), **self.location(), "bins": self.bins.value(), "fit": self.fit.isChecked(),
               "input": self.input_distribution.isChecked(), "markers": self.markers.isChecked(),
               "failed": self.failed.isChecked(), "regression": self.regression.isChecked(),
               "relative": self.relative.isChecked(),
               "datum": key if kind == "result" else None, "column": key if kind == "column" else None}
        if self.y_datum is not None:
            y_kind, y_key = self._split(self.y_datum.currentData())
            out["y"] = y_key
        return out


def _highest(window) -> int:
    """The segment where the probability view has its largest value (the crown, in the reference's tutorial)."""

    view = window.probability_data()
    if view is None:
        return 1
    values = [(row["value"], row["segment"]) for row in view["segments"]
              if row["value"] is not None and math.isfinite(row["value"])]
    return min(values, key=lambda pair: (-pair[0], pair[1]))[1] if values else 1  # the first of the largest


# ------------------------------------------------------------ the window of a chart (RF-18, RF-20 to RF-23, RF-25)


class ChartWindow(QDialog):
    """The chart of ``kind`` with ``parameters`` (those of :class:`ChartParametersDialog`), not modal."""

    def __init__(self, window, kind: str, parameters: dict) -> None:
        super().__init__(window)
        import matplotlib

        matplotlib.use("QtAgg", force=False)
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
        from matplotlib.figure import Figure

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setModal(False)
        self.window_ = window
        self.kind = kind
        self.parameters = dict(parameters)
        self.data: dict | None = None
        self.sampler: float | None = None
        self.figure = Figure(figsize=(6.4, 4.2), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setObjectName("chart_canvas")
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        self.segment = QComboBox()
        self.segment.setObjectName("segment_to_view")
        section = window.document.project.section("section")
        vertices = [tuple(v) for v in section.vertices] if section is not None else []
        for number, text in enumerate(segment_texts(vertices, window.document.project.units), start=1):
            self.segment.addItem(text, number)
        single = parameters.get("place") == "single"
        if single:
            self.segment.setCurrentIndex(self.segment.findData(parameters["segments"][0]))
        else:  # it said «Segment 1» of a chart of others
            self.segment.setPlaceholderText(self._place_text())
            self.segment.setCurrentIndex(-1)
        self.segment.setEnabled(single)
        self.segment.setToolTip("" if single else tr("The chart is of several segments or of an end wedge"))
        self.boxes = {}
        names = {"histogram": ("relative", "fit", "input", "markers", "failed"), "cumulative": ("markers", "sampler"),
                 "scatter": ("failed", "regression")}[kind]
        top = QHBoxLayout()
        top.addWidget(QLabel(tr("Segment To View")))
        top.addWidget(self.segment, 1)
        for name in names:
            box = QCheckBox(tr(OPTION_TEXTS[name]))
            box.setObjectName("option_" + name)
            box.setChecked(bool(parameters.get(name, name == "sampler")))
            box.toggled.connect(self.draw)
            self.boxes[name] = box
            top.addWidget(box)
        self.copy = QPushButton(tr("Copy Data"))
        self.copy.setObjectName("copy_data")
        self.copy.clicked.connect(self.copy_data)
        top.addWidget(self.copy)
        self.footer = QLabel()
        self.footer.setObjectName("chart_footer")
        self.footer.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas, 1)
        layout.addWidget(self.footer)
        self.segment.currentIndexChanged.connect(self._segment_changed)
        self.canvas.mpl_connect("button_press_event", self._clicked)
        self.resize(760, 560)
        self.fetch()

    # -------------------------------------------------------- the data
    def title(self) -> str:
        return self.windowTitle()

    def _name(self, datum: str | None, column: str | None) -> tuple[str, str | None]:
        """The name of a datum or an input column and its quantity."""

        if column is None:
            return tr(RESULT_TEXTS[datum]), RESULT_QUANTITIES[datum]
        result = self.window_.probabilistic_result()
        found = next((c for c in result.data["columns"] if c["name"] == column), None) if result else None
        return (column_text(found), found["quantity"]) if found else (column, None)

    def _place_text(self) -> str:
        """The end wedge, the segments or the segment of the chart, in words."""

        p = self.parameters
        if p.get("end"):
            return tr(END_TEXTS[p["end"]])
        if len(p["segments"]) > 1:
            return tr("Segments {numbers}").format(numbers=segments_text(p["segments"]))
        return self.segment.itemText(self.segment.findData(p["segments"][0]))

    def _place_arguments(self) -> dict:
        p = self.parameters
        return {"end": p["end"]} if p.get("end") else {"segments": list(p["segments"])}

    def fetch(self) -> None:
        """The data of the chart from the API (none without a result: the chart says why)."""

        p = self.parameters
        reason = self.window_.probability_reason()
        if reason:
            self.data = None
            self.footer.setText(reason)
            self.figure.clear()
            self.canvas.draw_idle()
            return
        if self.kind == "scatter":
            x = p["datum"] or p["column"]
            self.data = self.window_.run("probabilistic_scatter", x=x, y=p["y"], **self._place_arguments())
        else:
            self.data = self.window_.run("probabilistic_values", datum=p["datum"] or "pressure", column=p["column"],
                                         bins=int(p["bins"]), fit=p["datum"] is not None,
                                         input_distribution=p["column"] is not None, **self._place_arguments())
        units = self.window_.document.project.units
        name, _ = self._name(p["datum"], p["column"])
        place = self._place_text()
        self.setWindowTitle(tr("{kind}: {datum} — {place}").format(kind=tr(KIND_TEXTS[self.kind]), datum=name,
                                                                    place=place))
        self._units = units
        self.draw()

    def follow_result(self) -> None:
        """After a calculation or a change of the model: the chart of the result in use (or why there is none)."""

        self.fetch()

    def _segment_changed(self) -> None:
        """RF-22: the same chart on another segment, without making it again."""

        if self.parameters.get("place") == "single":
            self.parameters["segments"] = [self.segment.currentData()]
            self.fetch()

    # -------------------------------------------------------- drawing
    def _colours(self):
        return theme_color("canvas_bg"), theme_color("ink"), theme_color("accent"), theme_color("error")

    def draw(self, *_args) -> None:
        figure = self.figure
        figure.clear()
        background, ink, accent, error = self._colours()
        figure.set_facecolor(background)
        axes = figure.add_subplot(111)
        axes.set_facecolor(background)
        for spine in axes.spines.values():
            spine.set_color(ink)
        axes.tick_params(colors=ink)
        axes.xaxis.label.set_color(ink)
        axes.yaxis.label.set_color(ink)
        self.axes = axes
        if self.data is None:
            self.canvas.draw_idle()
            return
        p = self.parameters
        units = self.window_.document.project.units
        name, quantity = self._name(p["datum"], p["column"])
        unit = _symbol(quantity, units)
        label = f"{name} ({unit})" if unit else name
        if self.kind == "scatter":
            self._draw_scatter(axes, label, ink, accent, error)
        elif self.kind == "histogram":
            self._draw_histogram(axes, label, quantity, ink, accent, error)
        else:
            self._draw_cumulative(axes, label, quantity, ink, accent)
        self.canvas.draw_idle()

    def _footer(self, statistics: dict, quantity: str | None, extra: str = "") -> None:
        units = self.window_.document.project.units

        def shown(value: float) -> str:
            if value is None or not math.isfinite(value):
                return "—"
            return f"{float(_to_shown([value], quantity, units)[0]):.5g}"

        line = tr("SAMPLED: mean={mean} s.d.={std} min={minimum} max={maximum}").format(
            mean=shown(statistics["mean"]), std=shown(statistics["std"]), minimum=shown(statistics["minimum"]),
            maximum=shown(statistics["maximum"]))
        excluded = tr("{count} samples: {finite} plotted, {stable} infinitely stable and {none} without a wedge left "
                      "out").format(count=statistics["count"], finite=statistics["finite_count"],
                                    stable=statistics["infinite_count"], none=statistics["invalid_count"])
        self.footer.setText("\n".join(t for t in (line, extra, excluded) if t))

    def _draw_histogram(self, axes, label, quantity, ink, accent, error) -> None:
        data = self.data
        units = self.window_.document.project.units
        extra = ""
        relative = self.boxes["relative"].isChecked()
        if data["edges"]:
            edges = _to_shown(data["edges"], quantity, units)
            # decision 52: the API gives counts; as proportions, bars, failed ones and curve divided by the samples plotted
            total = float(sum(data["counts"])) if relative else 1.0
            counts = np.asarray(data["counts"], dtype=float) / total
            widths = np.diff(edges)
            axes.bar(edges[:-1], counts, width=widths, align="edge", color=accent, alpha=0.55, edgecolor=ink,
                     linewidth=0.6)
            if self.boxes["failed"].isChecked() and data["failed"]:
                axes.bar(edges[:-1], np.asarray(data["failed"], dtype=float) / total, width=widths, align="edge", color=error,
                         alpha=0.85, edgecolor=ink, linewidth=0.6)
            curve = np.asarray(data["curve"], dtype=float) / total
            show_curve = (self.boxes["fit"].isChecked() and data.get("fit")) or (
                self.boxes["input"].isChecked() and self.parameters["column"] is not None)
            if show_curve and curve.size:
                centres = (edges[:-1] + edges[1:]) / 2.0
                axes.plot(centres, curve, color=ink, linewidth=1.6,
                          marker="v" if self.boxes["markers"].isChecked() else None)
            if data.get("fit") and data["fit"]["kind"] != "none" and self.boxes["fit"].isChecked():
                fit = data["fit"]
                mean, std, low, high = fit["params"]
                shown = _to_shown([mean, mean - low, mean + high], quantity, units)
                spread = _to_shown([std], quantity, units)[0] if quantity else std
                extra = tr("FIT: {kind} mean={mean} s.d.={std} min={minimum} max={maximum}").format(
                    kind=_distribution_name(fit["kind"]), mean=f"{shown[0]:.5g}", std=f"{spread:.5g}",
                    minimum=f"{shown[1]:.5g}", maximum=f"{shown[2]:.5g}")
        # spec 012, decisions 41 and 42: why there are no bars, or no fit (that one only with its box checked)
        notes = [text_of(said_of(note)) for note in data.get("notes", ())
                 if note["code"] != "probabilistic.constant_values" or self.boxes["fit"].isChecked()]
        extra = "\n".join(t for t in (extra, *notes) if t)
        axes.set_xlabel(label)
        axes.set_ylabel(tr("Relative Frequency") if relative else tr("Frequency"))
        self._footer(data["statistics"], quantity, extra)

    def _draw_cumulative(self, axes, label, quantity, ink, accent) -> None:
        data = self.data["cumulative"]
        units = self.window_.document.project.units
        values = _to_shown(data["values"], quantity, units)
        probabilities = np.asarray(data["probabilities"], dtype=float)
        if values.size:
            axes.step(values, probabilities, where="post", color=accent, linewidth=1.6,
                      marker="o" if self.boxes["markers"].isChecked() else None, markersize=2)
            if self.boxes["sampler"].isChecked() and self.sampler is not None:
                axes.axvline(self.sampler, color=ink, linestyle=":")
                below = float(np.searchsorted(values, self.sampler, side="right")) / values.size
                axes.set_title(tr("{value:.5g}: probability {probability:.3f}").format(value=self.sampler,
                                                                                       probability=below), color=ink)
        axes.set_xlabel(label)
        axes.set_ylabel(tr("Cumulative Probability"))
        axes.set_ylim(0.0, 1.0)
        self._footer(data["statistics"], quantity)

    def _draw_scatter(self, axes, label, ink, accent, error) -> None:
        data = self.data
        p = self.parameters
        units = self.window_.document.project.units
        _, x_quantity = self._name(p["datum"], p["column"])
        y_name, y_quantity = self._name(p["y"] if p["y"] in RESULT_TEXTS else None,
                                        None if p["y"] in RESULT_TEXTS else p["y"])
        xs = _to_shown(data["x"], x_quantity, units)
        ys = _to_shown(data["y"], y_quantity, units)
        failed = np.asarray(data["failed"], dtype=bool)
        if xs.size:
            colours = np.where(failed & self.boxes["failed"].isChecked(), error, accent)
            axes.scatter(xs, ys, s=10, c=list(colours))
            if self.boxes["regression"].isChecked() and math.isfinite(data["beta"]):
                line_x = np.array([xs.min(), xs.max()])
                beta = (_to_shown([data["beta"]], y_quantity, units)[0] if y_quantity else data["beta"])
                if x_quantity:
                    beta = beta / (_to_shown([1.0], x_quantity, units)[0] or 1.0)
                alpha = _to_shown([data["alpha"]], y_quantity, units)[0] if y_quantity else data["alpha"]
                axes.plot(line_x, alpha + beta * line_x, color=ink, linewidth=1.2)
        unit = _symbol(y_quantity, units)
        axes.set_xlabel(label)
        axes.set_ylabel(f"{y_name} ({unit})" if unit else y_name)
        self.footer.setText(tr("Correlation coefficient = {r} · alpha = {alpha} · beta = {beta}").format(
            r="—" if not math.isfinite(data["correlation"]) else f"{data['correlation']:.4f}",
            alpha="—" if not math.isfinite(data["alpha"]) else f"{data['alpha']:.5g}",
            beta="—" if not math.isfinite(data["beta"]) else f"{data['beta']:.5g}"))

    # -------------------------------------------------------- picking and copying (RF-18, RF-25)
    def _clicked(self, event) -> None:
        if event.inaxes is None or event.xdata is None:
            return
        if self.kind == "cumulative" and not event.dblclick:
            self.sampler = float(event.xdata)
            self.draw()
            return
        if event.dblclick:
            self.pick_at(float(event.xdata), None if event.ydata is None else float(event.ydata))

    def pick_at(self, x: float, y: float | None = None) -> int | None:
        """RF-18: the sample nearest the point (x, y) of the chart, in the units shown, picked in every view."""

        p = self.parameters
        units = self.window_.document.project.units
        _, quantity = self._name(p["datum"], p["column"])
        internal = _from_shown(x, quantity, units)
        arguments = {"value": internal, "datum": p["datum"] or "pressure", "column": p["column"],
                     **self._place_arguments()}
        if self.kind == "scatter" and y is not None:
            y_quantity = RESULT_QUANTITIES.get(p["y"]) if p["y"] in RESULT_TEXTS else self._name(None, p["y"])[1]
            low, high = self.axes.get_xlim()
            y_low, y_high = self.axes.get_ylim()
            arguments.update(y=p["y"], y_value=_from_shown(y, y_quantity, units),
                             x_scale=abs(_from_shown(high, quantity, units) - _from_shown(low, quantity, units)) or 1.0,
                             y_scale=abs(_from_shown(y_high, y_quantity, units)
                                         - _from_shown(y_low, y_quantity, units)) or 1.0)
        found = self.window_.run("probabilistic_nearest", **arguments)
        sample = None if found is None else found["sample"]
        if sample is not None:
            self.window_.pick_sample(sample)
        return sample

    def data_text(self) -> str:
        """RF-25: the data of the chart as text separated by tabs, sorted in a histogram and a cumulative."""

        if self.data is None:
            return ""
        if self.kind == "scatter":
            return "\n".join(f"{x!r}\t{y!r}" for x, y in zip(self.data["x"], self.data["y"]))
        values = sorted(v for v in self.data["values"] if v is not None and math.isfinite(v))
        return "\n".join(repr(v) for v in values)

    def copy_data(self) -> None:
        QGuiApplication.clipboard().setText(self.data_text())
        self.window_.statusBar().showMessage(tr("The data of the chart are on the clipboard"), 5000)


def _distribution_name(key: str) -> str:
    """The name of a kind of distribution of OGR-CoreBlock 010 in the active language (its editors' names)."""

    from ogr_coreblock.ui.editors.distribution import distribution_name

    from ogr_infrablock.core.probabilistic.model import KINDS

    return distribution_name(KINDS[key])


def _from_shown(value: float, quantity: str | None, units: str) -> float:
    if quantity is None:
        return float(value)
    from ogr_coreblock.units import to_internal

    return float(np.asarray(to_internal(np.array([value]), unit_systems.quantity(quantity),
                                        unit_systems.system(units))).reshape(-1)[0])


# ------------------------------------------------------------ the options of the probability view (RF-15)


class ProbabilityOptionsDialog(QDialog):
    """RF-15: the options of the probability view; ``applied(options)`` with «Apply» and «OK»; not modal."""

    applied = Signal(dict)

    def __init__(self, window, options) -> None:
        super().__init__(window)
        self.setWindowTitle(tr("Probability Display Options"))
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._colour = options.colour
        form = QFormLayout()
        self.values = QComboBox()
        self.values.setObjectName("probability_values")
        for key, text in VALUES_TEXTS.items():
            self.values.addItem(tr(text), key)
        form.addRow(tr("Display"), self.values)
        self.size_mode = QComboBox()
        self.size_mode.setObjectName("size_mode")
        self.size_mode.addItem(tr("% of Extents"), "extent")
        self.size_mode.addItem(tr("Length in Model"), "model")
        self.size = QDoubleSpinBox()
        self.size.setObjectName("largest_size")
        self.size.setRange(0.01, 1e6)
        self.size.setDecimals(2)
        size = QHBoxLayout()
        size.addWidget(self.size)
        size.addWidget(self.size_mode)
        holder = QWidget()
        holder.setLayout(size)
        size.setContentsMargins(0, 0, 0, 0)
        form.addRow(tr("Size of Largest Value"), holder)
        self.opposite = QCheckBox(tr("Draw on Opposite Side"))
        self.fill = QCheckBox(tr("Fill"))
        self.hatch = QCheckBox(tr("Hatch"))
        self.colour = QPushButton(tr("Colour..."))
        self.colour.setObjectName("probability_colour")
        self.colour.clicked.connect(self._choose_colour)
        form.addRow(self.opposite)
        form.addRow(self.fill)
        form.addRow(self.hatch)
        form.addRow(tr("Colour"), self.colour)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Apply
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        buttons.button(QDialogButtonBox.StandardButton.Apply).setText(tr("Apply"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply)
        buttons.accepted.connect(self._ok)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.set_options(options)

    def set_options(self, options) -> None:
        self.values.setCurrentIndex(self.values.findData(options.values))
        self.size_mode.setCurrentIndex(self.size_mode.findData(options.size_mode))
        self.size.setValue(options.size)
        self.opposite.setChecked(not options.outward)
        self.fill.setChecked(options.fill)
        self.hatch.setChecked(options.hatch)
        self._colour = options.colour
        self.colour.setStyleSheet(f"background-color: {self._colour};")

    def _choose_colour(self) -> None:
        chosen = QColorDialog.getColor(QColor(self._colour), self, tr("Colour"))
        if chosen.isValid():
            self._colour = chosen.name()
            self.colour.setStyleSheet(f"background-color: {self._colour};")

    def options(self) -> dict:
        return {"values": self.values.currentData(), "size_mode": self.size_mode.currentData(),
                "size": float(self.size.value()), "outward": not self.opposite.isChecked(),
                "fill": self.fill.isChecked(), "hatch": self.hatch.isChecked(), "colour": self._colour}

    def apply(self) -> None:
        self.applied.emit(self.options())

    def _ok(self) -> None:
        self.apply()
        self.accept()
