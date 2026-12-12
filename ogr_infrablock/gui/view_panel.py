# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The panel of the view (spec 011, RF-12 to RF-14, RF-16, RF-17; decision 5; plan, «Panel de la vista»).

A dock on the right, between the panel of the axis and that of the wedges, whose content follows the view: in the 3D
views, «Wedge Visibility» (a drop-down and, for the wedges chosen, a box for each), «Bolt Visibility» (the visibility
of the designers and a mode of failure), «Wedge Translation» (a slider from −100 % to 100 % of the diagonal of the
wedges and a button that takes them back), «Contours» (what is drawn on the joint faces and the triangles), the linked
cameras of «Multi Perspective» and what the measure gives; in the other views it says it has no options. It never edits
the project: it changes what the window shows (``view_state``) through the window.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.i18n import tr

from ogr_infrablock.gui.bolt_info import FAILURE_TEXTS as BOLT_FAILURES
from ogr_infrablock.gui.view3d_pages import WEDGE_VISIBILITY, WEDGE_VISIBILITY_TEXTS
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedges_panel import swatch

#: RF-13 (decision 19): the visibility of the bolts, that of the designers (spec 009)
BOLT_TEXTS = {"crossing": "Bolts Crossing Wedges", "all": "All Bolts", "none": "No Bolts"}
#: RF-13: the modes of failure of a bolt that can be shown alone, as «Bolt Information» names them (spec 009)
FAILURE_TEXTS = {None: "Any mode of failure", **{k: v for k, v in BOLT_FAILURES.items() if k != "none"}}
#: RF-17 (decision 24): what the contours draw on the joint faces
CONTOUR_TEXTS = {"none": "No Contours", "normal_stress": "Normal Stress", "shear_stress": "Shear Stress",
                 "sigma1": "Sigma 1", "sigma3": "Sigma 3", "sigma_x": "Sigma X", "sigma_y": "Sigma Y",
                 "tau_xy": "Tau XY", "water": "Water Pressure"}


class ViewPanel(QDockWidget):
    """``show_view(window)`` shows the options of the view the window shows."""

    def __init__(self, window) -> None:
        super().__init__(tr("View Panel"), window)
        self.window_ = window
        self.setObjectName("view_panel")
        self.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.pages = QStackedWidget()
        self.none = QLabel(tr("This view has no options here: they are in its menu and in «View»"))
        self.none.setWordWrap(True)
        self.none.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.pages.addWidget(self.none)
        self.options = QWidget()
        box = QVBoxLayout(self.options)
        box.setContentsMargins(4, 4, 4, 4)
        # RF-12: the wedges shown
        self.wedges_group = QGroupBox(tr("Wedge Visibility"))
        inside = QVBoxLayout(self.wedges_group)
        self.wedges = QComboBox()
        self.wedges.setObjectName("wedge_visibility")
        for key in WEDGE_VISIBILITY:
            self.wedges.addItem(tr(WEDGE_VISIBILITY_TEXTS[key]), key)
        self.chosen = QListWidget()
        self.chosen.setObjectName("chosen_wedges")
        self.chosen.setMaximumHeight(130)
        inside.addWidget(self.wedges)
        inside.addWidget(self.chosen)
        box.addWidget(self.wedges_group)
        # RF-13: the bolts shown
        self.bolts_group = QGroupBox(tr("Bolt Visibility"))
        inside = QVBoxLayout(self.bolts_group)
        self.bolts = QComboBox()
        self.bolts.setObjectName("bolt_visibility")
        for key, text in BOLT_TEXTS.items():
            self.bolts.addItem(tr(text), key)
        self.failure = QComboBox()
        self.failure.setObjectName("bolt_failure")
        for key, text in FAILURE_TEXTS.items():
            self.failure.addItem(tr(text), key)
        inside.addWidget(self.bolts)
        inside.addWidget(self.failure)
        box.addWidget(self.bolts_group)
        # RF-14: the separation of the wedges
        self.translation_group = QGroupBox(tr("Wedge Translation"))
        inside = QHBoxLayout(self.translation_group)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setObjectName("wedge_translation")
        self.slider.setRange(-100, 100)
        self.slider.setPageStep(10)
        self.slider.setToolTip(tr("Out of the excavation to the right, into it to the left; Shift or Ctrl and the "
                                  "wheel over the view move the wedges in large or small steps"))
        self.percent = QLabel()
        self.percent.setMinimumWidth(44)
        self.reset = QPushButton(tr("Reset"))
        self.reset.setObjectName("reset_translation")
        self.reset.setToolTip(tr("Every wedge back to its place"))
        inside.addWidget(self.slider, 1)
        inside.addWidget(self.percent)
        inside.addWidget(self.reset)
        box.addWidget(self.translation_group)
        # RF-17: the contours on the joint faces
        self.contours_group = QGroupBox(tr("Contours"))
        inside = QFormLayout(self.contours_group)
        self.contour = QComboBox()
        self.contour.setObjectName("contour")
        for key, text in CONTOUR_TEXTS.items():
            self.contour.addItem(tr(text), key)
        self.mesh = QCheckBox(tr("Show triangles"))
        self.contour_options = QPushButton(tr("Contour Options..."))
        inside.addRow(self.contour)
        inside.addRow(self.mesh)
        inside.addRow(self.contour_options)
        self.contour_note = QLabel()
        self.contour_note.setWordWrap(True)
        inside.addRow(self.contour_note)
        box.addWidget(self.contours_group)
        # RF-10: the cameras of «Multi Perspective»
        self.linked = QCheckBox(tr("Linked cameras"))
        self.linked.setObjectName("linked_cameras")
        self.linked.setToolTip(tr("Turning one wedge turns the others"))
        box.addWidget(self.linked)
        # RF-16: what the measure gives
        self.measure = QLabel()
        self.measure.setObjectName("measure_text")
        self.measure.setWordWrap(True)
        self.measure.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.measure)
        box.addStretch(1)
        self.pages.addWidget(self.options)
        self._build_probability(window)
        self._build_axis_plot(window)
        self._build_report(window)
        self.setWidget(self.pages)

        self.wedges.activated.connect(lambda _i: window.set_wedge_visibility(self.wedges.currentData()))
        self.chosen.itemChanged.connect(self._chosen_changed)
        self.bolts.activated.connect(lambda _i: window.app.set_bolt_visibility(self.bolts.currentData()))
        self.failure.activated.connect(lambda _i: window.set_bolt_failure(self.failure.currentData()))
        self.slider.valueChanged.connect(lambda value: window.set_separation(value / 100.0))
        self.reset.clicked.connect(lambda: window.do_reset_translation())
        self.contour.activated.connect(lambda _i: window.set_contour(self.contour.currentData()))
        self.mesh.toggled.connect(lambda on: window.set_contour_mesh(on))
        self.contour_options.clicked.connect(lambda: window.do_contour_options())
        self.linked.toggled.connect(lambda on: setattr(window.view_state, "linked", on))
        self._filling = False

    def _build_probability(self, window) -> None:
        """Spec 012, RF-14 to RF-16: the datum and the percentile of the probability view, its options and what the
        segment chosen and the end wedges give (B5: the percentile and the design FS written beside the numbers)."""

        from PySide6.QtWidgets import QDoubleSpinBox

        from ogr_infrablock.gui.probability_view import DATUM_TEXTS

        self.probability = QWidget()
        box = QVBoxLayout(self.probability)
        box.setContentsMargins(4, 4, 4, 4)
        form = QFormLayout()
        self.datum = QComboBox()
        self.datum.setObjectName("probability_datum")
        for key, text in DATUM_TEXTS.items():
            self.datum.addItem(tr(text), key)
        self.percentile = QDoubleSpinBox()
        self.percentile.setObjectName("probability_percentile")
        self.percentile.setRange(0.0, 100.0)
        self.percentile.setDecimals(1)
        self.percentile.setSuffix(" %")
        self.percentile.setKeyboardTracking(False)
        form.addRow(tr("Data"), self.datum)
        form.addRow(tr("Percentile"), self.percentile)
        box.addLayout(form)
        self.probability_options = QPushButton(tr("Probability Display Options..."))
        box.addWidget(self.probability_options)
        self.probability_summary = QLabel()
        self.probability_summary.setObjectName("probability_summary")
        self.probability_summary.setWordWrap(True)
        self.probability_summary.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.probability_summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.probability_summary, 1)
        self.pages.addWidget(self.probability)
        self.datum.activated.connect(lambda _i: window.set_probability_datum(self.datum.currentData()))
        self.percentile.valueChanged.connect(lambda value: None if self._filling else
                                             window.set_probability_percentile(value))
        self.probability_options.clicked.connect(lambda: window.do_probability_display_options())

    def _build_axis_plot(self, window) -> None:
        """Spec 013, RF-10 to RF-12, RF-15, RF-16, RF-19: the settings and the data of the plot of the axis, contours or
        bars, the bubbles of the curve, «Compute» and what the pointer and the extremes say (B5, B6)."""

        from PySide6.QtWidgets import QToolButton

        self.axis_plot = QWidget()
        box = QVBoxLayout(self.axis_plot)
        box.setContentsMargins(4, 4, 4, 4)
        row = QHBoxLayout()
        self.axis_settings = QPushButton(tr("Settings..."))
        self.axis_settings.setObjectName("axis_plot_settings_button")
        self.axis_user_data = QPushButton(tr("User Data..."))
        self.axis_user_data.setObjectName("axis_plot_user_data_button")
        row.addWidget(self.axis_settings)
        row.addWidget(self.axis_user_data)
        box.addLayout(row)
        row = QHBoxLayout()
        self.axis_kinds = []
        for key in ("axis_plot_contours", "axis_plot_bars"):
            button = QToolButton()
            button.setDefaultAction(window.actions_by_key[key])
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            button.setObjectName(key + "_button")
            row.addWidget(button)
            self.axis_kinds.append(button)
        row.addStretch(1)
        box.addLayout(row)
        form = QFormLayout()
        self.axis_datum = QComboBox()
        self.axis_datum.setObjectName("axis_plot_datum")
        self.axis_bubble = QComboBox()
        self.axis_bubble.setObjectName("axis_plot_bubble")
        form.addRow(tr("Data to Plot"), self.axis_datum)
        form.addRow(tr("Bubble Size"), self.axis_bubble)
        box.addLayout(form)
        self.axis_compute = QPushButton(tr("Compute Orientations"))
        self.axis_compute.setObjectName("axis_plot_compute_button")
        box.addWidget(self.axis_compute)
        self.axis_readout = QLabel()
        self.axis_readout.setObjectName("axis_plot_readout")
        self.axis_readout.setWordWrap(True)
        self.axis_readout.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.axis_readout)
        self.axis_summary = QLabel()
        self.axis_summary.setObjectName("axis_plot_summary")
        self.axis_summary.setWordWrap(True)
        self.axis_summary.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.axis_summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.axis_summary, 1)
        self.pages.addWidget(self.axis_plot)
        self.axis_settings.clicked.connect(lambda: window.do_axis_plot_settings())
        self.axis_user_data.clicked.connect(lambda: window.do_axis_plot_user_data())
        self.axis_compute.clicked.connect(lambda: window.compute_orientations())
        self.axis_datum.activated.connect(lambda _i: window.set_axis_plot_datum(self.axis_datum.currentData()))
        self.axis_bubble.activated.connect(lambda _i: window.set_axis_plot_bubble(self.axis_bubble.currentData()))

    def show_readout(self, text: str) -> None:
        """RF-15: what the pointer says over the plot."""

        self.axis_readout.setText(text)
        self.axis_readout.setVisible(bool(text))

    def _show_axis_plot(self) -> None:
        from ogr_infrablock.api.ops.orientation import value_cell

        window = self.window_
        state = window.axis_plot_state
        datum = window.plot_datum()
        got = window.run("orientation_get")
        data = [] if got is None else got["data"]
        self._filling = True
        try:
            for combo, with_none in ((self.axis_datum, False), (self.axis_bubble, True)):
                combo.clear()
                if with_none:
                    combo.addItem(tr("None"), None)
                for item in data:
                    text = tr(item["text"]).format(fs=item["fs"]) if not item["user"] else item["text"]
                    combo.addItem(text, item["key"])
            self.axis_datum.setCurrentIndex(max(0, self.axis_datum.findData(datum)))
            self.axis_bubble.setCurrentIndex(max(0, self.axis_bubble.findData(state.bubble))
                                             if state.bubble is not None else 0)
        finally:
            self._filling = False
        plot = window.axis_plot_data()
        curve = plot is not None and window.chart_kind(plot) == "curve"
        self.axis_bubble.setEnabled(curve)
        self.axis_bubble.setToolTip("" if curve else tr("Only in a curve: sweep one angle in the settings"))
        if got is not None:
            size = tr("{orientations} orientations × {combinations} combinations: {calculations} calculations").format(
                orientations=got["trends"] * got["plunges"], combinations=got["combinations"],
                calculations=got["calculations"])
        else:
            size = ""
        lines = [size]
        reason = window.orientation_reason()
        if plot is None:
            lines.append(reason)
        else:
            if plot["state"] == "stale":
                lines.append(tr("Out of date: compute the orientations again"))
            if len(plot["combinations"]) > 1:
                how = {"worst": tr("the worst combination"), "best": tr("the best combination"),
                       "mean": tr("the mean of the combinations")}[plot["combine"]]
                lines.append(tr("Every combination: each orientation shows {how}").format(how=how))
            for key, title in (("minimum", tr("Minimum")), ("maximum", tr("Maximum"))):
                place = plot[key]
                if place is None:
                    continue
                value = value_cell(place["value"], plot["datum"], plot["quantity"], plot["units"], tr)
                lines.append(tr("{title}: {value} at trend {trend}°, plunge {plunge}°").format(
                    title=title, value=value, trend=f"{place['trend']:g}", plunge=f"{place['plunge']:g}"))
            if window.chart_kind(plot) == "bars":
                lines.append(tr("Turn the chart with the mouse; the values under the pointer are in the contour "
                                "view"))
                if window.document.project.section("orientation").trace:
                    lines.append(tr("The alignment is drawn over the contours and the curve, not over the bars"))
        self.axis_summary.setText("\n".join(line for line in lines if line))
        self.show_readout(getattr(window.current_page(), "readout", "") if window.current_page() else "")

    def _show_probability(self) -> None:
        from ogr_infrablock.gui.probability_view import DATUM_TEXTS, value_text

        window = self.window_
        state = window.probability_state
        self._filling = True
        try:
            self.datum.setCurrentIndex(self.datum.findData(state.datum))
            self.percentile.setValue(state.percentile)
            # decision 22: the probability of failure has no percentile
            self.percentile.setEnabled(state.datum != "probability")
            self.percentile.setToolTip("" if state.datum != "probability" else
                                       tr("The probability of failure has no percentile"))
        finally:
            self._filling = False
        view = window.probability_data()
        if view is None:
            self.probability_summary.setText(window.probability_reason())
            return
        units = window.document.project.units
        lines = [tr("Probabilistic analysis: {samples} samples, seed {seed}").format(samples=view["samples"],
                                                                                     seed=view["seed"]),
                 tr("Failure: FS < {design} (design factor of safety)").format(design=f"{view['design_fs']:g}")]
        if state.datum != "probability":
            lines.append(tr("{datum} at the percentile {percentile:g}").format(datum=tr(DATUM_TEXTS[state.datum]),
                                                                              percentile=state.percentile))
        places = [(tr("Segment {number}").format(number=n), view["segments"][n - 1]) for n in state.segments]
        places += [(tr("Near End Wedge"), view["ends"]["near"]), (tr("Far End Wedge"), view["ends"]["far"])]
        for name, row in places:
            lines.append("")
            lines.append(name)
            lines.append(tr("Valid: {valid} of {samples}; failed: {failed}").format(**row))
            lines.append(tr("Probability of failure: {value}").format(value=f"{row['probability_of_failure']:.3f}"))
            sliding = row["probability_of_sliding"]
            lines.append(tr("Probability of sliding: {value}").format(value="—" if sliding != sliding else
                                                                      f"{sliding:.3f}"))
            if state.datum != "probability":
                lines.append(tr("Value: {value}").format(value=value_text(row["value"], state.datum, units)))
        self.probability_summary.setText("\n".join(lines))

    def _build_report(self, window) -> None:
        """Spec 014, RF-4, RF-7, RF-9 (decision 29): what the report shows and where it goes, each a button of its
        action (the same text, reason and tip), and what the report is now."""

        from PySide6.QtWidgets import QSizePolicy, QToolButton

        self.report = QWidget()
        box = QVBoxLayout(self.report)
        box.setContentsMargins(4, 4, 4, 4)
        self.report_buttons = []
        for key in ("report_headings", "report_wedge_data", "report_images", "save_report", "print_report",
                    "copy_report", "open_report_browser"):
            button = QToolButton()
            button.setDefaultAction(window.actions_by_key[key])
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            button.setObjectName(key + "_button")
            box.addWidget(button)
            self.report_buttons.append(button)
        self.report_summary = QLabel()
        self.report_summary.setObjectName("report_summary")
        self.report_summary.setWordWrap(True)
        self.report_summary.setAlignment(Qt.AlignmentFlag.AlignTop)
        box.addWidget(self.report_summary, 1)
        self.pages.addWidget(self.report)

    def show_view(self) -> None:
        """The options of the view the window shows, as they are (B6: what cannot be used says why)."""

        window = self.window_
        from ogr_infrablock.gui.views_window import VIEWS_3D

        key = window.current_view
        if key == "probability":
            self.pages.setCurrentWidget(self.probability)
            self._show_probability()
            return
        if key == "axis_plot":  # spec 013
            self.pages.setCurrentWidget(self.axis_plot)
            self._show_axis_plot()
            return
        if key == "report":  # spec 014
            self.pages.setCurrentWidget(self.report)
            self.report_summary.setText(window.report_status())
            return
        if key not in VIEWS_3D:
            self.pages.setCurrentWidget(self.none)
            return
        self.pages.setCurrentWidget(self.options)
        state = window.view_state
        self._filling = True
        try:
            self.wedges.setCurrentIndex(WEDGE_VISIBILITY.index(state.wedges))
            several = key in ("wedges3d", "front_perspective")
            self.wedges_group.setEnabled(several)
            self.wedges_group.setToolTip("" if several else tr("Each wedge has its own view here"))
            scene = window.scene()
            self.chosen.clear()
            for wedge in scene.wedges:
                if not wedge.drawable:
                    continue
                from ogr_infrablock.gui.wedge_fields import wedge_title

                item = QListWidgetItem(swatch(wedge_colour(wedge.number)), wedge_title(wedge.data))
                item.setData(Qt.ItemDataRole.UserRole, wedge.number)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if wedge.number in state.chosen else Qt.CheckState.Unchecked)
                self.chosen.addItem(item)
            self.chosen.setEnabled(state.wedges == "chosen")
            self.chosen.setToolTip("" if state.wedges == "chosen" else tr("Choose «Chosen Wedges» to tick them"))
            self.bolts.setCurrentIndex(list(BOLT_TEXTS).index(window.app.bolt_visibility()))
            self.failure.setCurrentIndex(list(FAILURE_TEXTS).index(state.bolt_failure))
            self.failure.setEnabled(window.app.bolt_visibility() != "none")
            self.slider.blockSignals(True)
            self.slider.setValue(round(state.separation * 100.0))
            self.slider.blockSignals(False)
            self.percent.setText(f"{round(state.separation * 100.0)} %")
            self.contour.setCurrentIndex(list(CONTOUR_TEXTS).index(state.contour))
            self.mesh.blockSignals(True)
            self.mesh.setChecked(state.mesh)
            self.mesh.blockSignals(False)
            self.mesh.setEnabled(state.contour != "none")
            self.contour_options.setEnabled(state.contour != "none")
            self.contour_note.setText(window.contour_note)
            self.contour_note.setVisible(bool(window.contour_note))
            self.linked.setVisible(key == "multi")
            self.linked.blockSignals(True)
            self.linked.setChecked(state.linked)
            self.linked.blockSignals(False)
            self.measure.setText(window.measure_text())
            self.measure.setVisible(bool(self.measure.text()))
        finally:
            self._filling = False

    def _chosen_changed(self, item) -> None:
        if self._filling:
            return
        number = item.data(Qt.ItemDataRole.UserRole)
        self.window_.choose_wedge(number, item.checkState() == Qt.CheckState.Checked)

    def retranslate(self) -> None:
        self.setWindowTitle(tr("View Panel"))
