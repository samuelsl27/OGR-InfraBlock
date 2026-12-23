# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The panel of the view (spec 011, RF-12 to RF-14, RF-16, RF-17; decision 5; plan, «Panel de la vista»).

A dock on the right, between the panel of the axis and that of the wedges, whose content follows the view: in the 3D
views, «Wedge Visibility» (a drop-down and, for the wedges chosen, a box for each), «Bolt Visibility» (the visibility
of the designers and a mode of failure), «Wedge Translation» (a slider from −100 % to 100 % of the diagonal of the
wedges and a button that takes them back), «Contours» (what is drawn on the joint faces and the triangles), the linked
cameras of «Multi Perspective» and what the measure gives; in the support designers, the wedges and the bolts they draw
(decision 57, R01-07); in the other views it says it has no options. It never edits the project: it changes what the
window shows (``view_state``) through the window.

Decision 56 (R01-07): the panel is as tall as the page it shows, at its width, and no taller: its pages are in a zone
that scrolls when the column is short, and the height of the column left goes to the list of the wedges.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSizePolicy,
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
#: decision 57 (R01-07): which end wedges the end support designer shows, the commands of «View» (spec 009)
END_TEXTS = {"near": "Near End Wedge", "far": "Far End Wedge", "both": "Both End Wedges"}
#: the end wedges each choice shows (``end_shown`` of the window)
END_CHOICES = {"near": ("near",), "far": ("far",), "both": ("near", "far")}
#: the views whose panel shows the wedges and the bolts they draw (decision 57)
DESIGNERS = ("perimeter", "end")
CONTOUR_TEXTS = {"none": "No Contours", "normal_stress": "Normal Stress", "shear_stress": "Shear Stress",
                 "sigma1": "Sigma 1", "sigma3": "Sigma 3", "sigma_x": "Sigma X", "sigma_y": "Sigma Y",
                 "tau_xy": "Tau XY", "water": "Water Pressure"}

#: spec 012, decision 53 (R01-12): the segments chosen whose data are given one by one; of more, those of the worst
SEGMENTS_LISTED = 3

#: decision 67 (R01-10, RF-4): what the box and the command say
CENTRAL_TIP = ("The automatic legend without the 2 % of the area with the least values and the 2 % with the greatest: a "
               "stress peak at a corner does not squash the rest into one colour")


#: decision 60 (R01-08, RF-3): the modes of failure of the legend of the force diagrams, in this order
LEGEND_MODES = ("tensile", "pullout", "stripping", "shear", "compression", "user_defined", "simple_force")


def diagram_legend(grayscale: bool = False) -> str:
    """Decision 60: the legend of the force diagrams, a square in the colour of each mode and its name (never the
    colour alone, B4), the colours grey with the grayscale of the display options (spec 011, RF-19)."""

    from ogr_infrablock.gui.view3d_pages import FAILURE_COLOURS, grey

    parts = []
    for mode in LEGEND_MODES:
        colour = grey(FAILURE_COLOURS[mode]) if grayscale else FAILURE_COLOURS[mode]
        # a name is never split between two lines (R01-08, ux-review: «User-» and «defined» apart)
        name = tr(BOLT_FAILURES[mode]).replace(" ", "&nbsp;").replace("-", "&#8209;")
        parts.append(f'<span style="color:{colour}">&#9632;</span>&nbsp;{name}')
    return " &nbsp; ".join(parts)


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
        self.none.setContentsMargins(6, 4, 6, 4)  # the margins of the other pages (R01-07: seen once it is one line)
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
        # decision 57: the end support designer chooses its end wedges instead
        self.ends = QComboBox()
        self.ends.setObjectName("end_wedge_visibility")
        for key, text in END_TEXTS.items():
            self.ends.addItem(tr(text), key)
        self.chosen = QListWidget()
        self.chosen.setObjectName("chosen_wedges")
        self.chosen.setMaximumHeight(130)
        inside.addWidget(self.wedges)
        inside.addWidget(self.ends)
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
        # decision 60 (R01-08, RF-3): the force diagrams and the intersections, with the colours of the modes
        self.diagrams = QCheckBox(tr("Bolt Force Diagrams"))
        self.diagrams.setObjectName("bolt_force_diagrams")
        self.diagrams.setToolTip(tr("The tensile force each bolt can apply along it, coloured by the mode of failure"))
        self.crosses = QCheckBox(tr("Bolt–Joint Intersections"))
        self.crosses.setObjectName("bolt_intersections")
        self.crosses.setToolTip(tr("A cross where each bolt that acts leaves its wedge"))
        self.legend = QLabel()
        self.legend.setObjectName("diagram_legend")
        self.legend.setWordWrap(True)
        self.legend.setTextFormat(Qt.TextFormat.RichText)
        inside.addWidget(self.diagrams)
        inside.addWidget(self.legend)
        inside.addWidget(self.crosses)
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
        # decision 67 (R01-10, RF-4)
        self.central = QCheckBox(tr("Fit Legend to Central Range"))
        self.central.setObjectName("contour_central")
        self.contour_options = QPushButton(tr("Contour Options..."))
        inside.addRow(self.contour)
        inside.addRow(self.mesh)
        inside.addRow(self.central)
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
        # decision 56: the pages in a zone that scrolls, as tall as the page shown at most
        self.area = QScrollArea()
        self.area.setObjectName("view_panel_area")
        self.area.setWidgetResizable(True)
        self.area.setFrameShape(QFrame.Shape.NoFrame)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.area.setWidget(self.pages)
        self.setWidget(self.area)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        #: the height asked for the page shown, at the width it had (decision 56)
        self._asked: tuple | None = None

        self.wedges.activated.connect(lambda _i: window.set_wedge_visibility(self.wedges.currentData()))
        self.ends.activated.connect(lambda _i: window.show_end_wedges(END_CHOICES[self.ends.currentData()]))
        self.chosen.itemChanged.connect(self._chosen_changed)
        self.bolts.activated.connect(lambda _i: window.set_bolt_visibility(self.bolts.currentData()))
        self.failure.activated.connect(lambda _i: window.set_bolt_failure(self.failure.currentData()))
        self.diagrams.toggled.connect(lambda on: self._filling or window.do_bolt_force_diagrams(on))
        self.crosses.toggled.connect(lambda on: self._filling or window.do_bolt_intersections(on))
        self.slider.valueChanged.connect(lambda value: window.set_separation(value / 100.0))
        self.reset.clicked.connect(lambda: window.do_reset_translation())
        self.contour.activated.connect(lambda _i: window.set_contour(self.contour.currentData()))
        self.mesh.toggled.connect(lambda on: window.set_contour_mesh(on))
        self.central.toggled.connect(lambda on: self._filling or window.do_contour_central(on))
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
        from ogr_infrablock.gui.charts import segments_text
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
        if len(state.segments) > SEGMENTS_LISTED:
            # spec 012, decision 53: a drag marks dozens; only the worst of them, or the panel would not hold them
            worst = window.worst_row(view, state.segments)
            places = [(tr("Segments {numbers}; the worst, segment {worst}").format(
                numbers=segments_text(state.segments), worst=worst["segment"]), worst)]
        else:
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

        key = self.window_.current_view
        try:
            self._show_page(key)
        finally:
            self._fit()

    def _show_page(self, key: str) -> None:
        window = self.window_
        from ogr_infrablock.gui.views_window import VIEWS_3D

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
        designer = key in DESIGNERS and getattr(window, "view_mode", "section") == key
        if key not in VIEWS_3D and not designer:
            self.pages.setCurrentWidget(self.none)
            return
        self.pages.setCurrentWidget(self.options)
        state = window.view_state
        self._filling = True
        try:
            # decision 57: in the designers, the wedges and the bolts they draw; the rest is of the 3D views
            for part in (self.failure, self.translation_group, self.contours_group, self.diagrams, self.crosses):
                part.setVisible(not designer)
            self.diagrams.setChecked(state.force_diagrams)
            self.crosses.setChecked(state.intersections)
            self.legend.setText(diagram_legend(window.display().grayscale))
            self.legend.setVisible(state.force_diagrams and not designer)
            end = key == "end"
            self.wedges_group.setTitle(tr("End Wedge Visibility") if end else tr("Wedge Visibility"))
            self.wedges.setVisible(not end)
            self.ends.setVisible(end)
            shown = tuple(getattr(window, "end_shown", ("near",)))
            choice = next((k for k, ends in END_CHOICES.items() if ends == shown), "near")
            self.ends.setCurrentIndex(self.ends.findData(choice))
            self.wedges.setCurrentIndex(WEDGE_VISIBILITY.index(state.wedges))
            several = key in ("wedges3d", "front_perspective", "perimeter", "end")
            self.wedges_group.setEnabled(several)
            self.wedges_group.setToolTip("" if several else tr("Each wedge has its own view here"))
            self.chosen.clear()
            for number, title in ([] if end else window.visible_choices()):
                item = QListWidgetItem(swatch(wedge_colour(number)), title)
                item.setData(Qt.ItemDataRole.UserRole, number)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if number in state.chosen else Qt.CheckState.Unchecked)
                self.chosen.addItem(item)
            # decision 56: the boxes only with «Chosen Wedges», which is what they are for
            self.chosen.setVisible(state.wedges == "chosen" and not end)
            # decision 36 of spec 009 (R01-08, RF-7): the designers' visibility in a designer, the 3D one elsewhere
            visibility = window.app.designer_bolt_visibility() if designer else window.app.bolt_visibility()
            self.bolts.setCurrentIndex(list(BOLT_TEXTS).index(visibility))
            self.failure.setCurrentIndex(list(FAILURE_TEXTS).index(state.bolt_failure))
            self.failure.setEnabled(visibility != "none")
            self.slider.blockSignals(True)
            self.slider.setValue(round(state.separation * 100.0))
            self.slider.blockSignals(False)
            self.percent.setText(f"{round(state.separation * 100.0)} %")
            self.contour.setCurrentIndex(list(CONTOUR_TEXTS).index(state.contour))
            self.mesh.blockSignals(True)
            self.mesh.setChecked(state.mesh)
            self.mesh.blockSignals(False)
            # decision 56 (R01-07): the triangles and the options of the contours only with some contour, as the
            # boxes of «Chosen Wedges»: grey and in view they took the height of the list of the wedges
            self.mesh.setVisible(state.contour != "none")
            self.contour_options.setVisible(state.contour != "none")
            self.central.setVisible(state.contour != "none")
            self.central.setChecked(state.central)
            fixed = window.contour_central_reason()
            self.central.setEnabled(not fixed)
            self.central.setToolTip(fixed or tr(CENTRAL_TIP))
            self.contour_note.setText(window.contour_note)
            self.contour_note.setVisible(bool(window.contour_note))
            self.linked.setVisible(key == "multi")
            if designer:
                self.measure.setVisible(False)
                return
            self.linked.blockSignals(True)
            self.linked.setChecked(state.linked)
            self.linked.blockSignals(False)
            self.measure.setText(window.measure_text())
            self.measure.setVisible(bool(self.measure.text()))
        finally:
            self._filling = False

    # -------------------------------------------------------- the height of the panel (decision 56)

    def _need(self) -> int:
        """The height of the page shown at the width of the zone."""

        page = self.pages.currentWidget()
        width = max(60, self.area.viewport().width())
        layout = page.layout()
        if layout is None:
            return page.heightForWidth(width) if page.hasHeightForWidth() else page.sizeHint().height()
        need = layout.totalHeightForWidth(width) if layout.hasHeightForWidth() else layout.sizeHint().height()
        return max(need, layout.minimumSize().height())

    def _fit(self) -> None:
        """The zone no taller than the page shown; when that changes, the window gives the panel its height from the
        list of the wedges (``resizeDocks``), which keeps its least (the table's minimum)."""

        page = self.pages.currentWidget()
        for index in range(self.pages.count()):  # a stack measures every page: the others count for nothing
            other = self.pages.widget(index)
            policy = QSizePolicy.Policy.Preferred if other is page else QSizePolicy.Policy.Ignored
            other.setSizePolicy(policy, policy)
        self.pages.updateGeometry()
        need = self._need()
        frame = 2 * self.area.frameWidth()
        # as wide as the widest page needs, as before the zone: the column does not change its width with the view,
        # and a page is never cut at the side
        widest = max(self.pages.widget(i).minimumSizeHint().width() for i in range(self.pages.count()))
        self.area.setMinimumWidth(widest + self.area.verticalScrollBar().sizeHint().width() + frame)
        self.area.setMaximumHeight(need + frame)
        self.area.setMinimumHeight(min(need, 3 * self.fontMetrics().lineSpacing()) + frame)
        asked = (page, need)
        if asked == self._asked:
            return
        self._asked = asked
        # once the new limits have reached the layout of the column (after this turn of the event loop): asked
        # now, the column would still measure the panel by its old maximum and leave a gap
        QTimer.singleShot(0, self._ask_height)

    def _ask_height(self) -> None:
        window = self.window_
        if self._asked is None or not self.isVisible() or self.isFloating() or not window.isVisible():
            return
        # the new maximum of the zone, through the layout of the panel, before the column is asked
        self.layout().invalidate()
        self.layout().activate()
        title = max(0, self.height() - self.area.height())
        window.resizeDocks([self], [self.area.maximumHeight() + title], Qt.Orientation.Vertical)
        window.layout().activate()
        # the zone lays out its scroll bars again at the size it got (a bar shown while it was short stays otherwise)
        QApplication.sendEvent(self.area, QResizeEvent(self.area.size(), self.area.size()))

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().resizeEvent(event)
        if self.pages.currentWidget() is not None:
            self._fit()

    def _chosen_changed(self, item) -> None:
        if self._filling:
            return
        number = item.data(Qt.ItemDataRole.UserRole)
        self.window_.choose_wedge(number, item.checkState() == Qt.CheckState.Checked)

    def retranslate(self) -> None:
        self.setWindowTitle(tr("View Panel"))
