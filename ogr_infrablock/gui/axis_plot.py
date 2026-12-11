# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The view «Tunnel Axis Plot» (spec 013, RF-10 to RF-16, RF-18; decisions 20 to 26; plan, «La vista»).

A page of the selector (Ctrl+9) with a chart of matplotlib: with trend and plunge swept, the contours of the datum over
the plane trend–plunge with its legend in a strip under it (the default for real data), or 3D bars turned with the
mouse (the default for counts); with one angle swept, a curve, with a second datum as the size of its bubbles. The axis
of the model is marked: a cross on the contours, a flag on the bars, a red dot on the curve. A double click, «Go to
Minimum/Maximum» of its context menu and the cross or the dot dragged put that orientation in the model (decision 20);
the pointer says the trend, the plunge and the value of the nearest node with the combination that gives it
(decision 24). The orientations of a real alignment are drawn over the contours and the curve (RF-18). A result out of
date is drawn with a warning over it (decision 25); without one, the page says why and offers to compute it.
"""

from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout, QWidget

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops.orientation import shown, unit_symbol, value_cell
from ogr_infrablock.core.orientation.data import BY_KEY

#: decision 26: the colours of the values, and those of «Grayscale»
COLOURS, GREYS = "turbo", "Greys"
#: decision 20: how near the cross or the dot a press starts to drag it (pixels)
GRAB_PIXELS = 8.0
#: decision 23: the size of the bubbles of the curve (points²), from the least to the largest value
BUBBLE_SIZES = (20.0, 400.0)


def datum_title(plot: dict) -> str:
    """The name of the datum with its unit (B5): «Max. Pressure for FS=1.000, kPa»."""

    text = tr(BY_KEY[plot["datum"]].text).format(fs=f"{plot_design(plot):.3f}") if plot["datum"] in BY_KEY \
        else plot["datum"]
    symbol = unit_symbol(plot["quantity"], plot["units"])
    return f"{text}, {symbol}" if symbol else text


def plot_design(plot: dict) -> float:
    """The design factor of safety the name of the plot carries."""

    text = plot["text"]
    if "FS=" in text:
        return float(text.rsplit("FS=", 1)[1])
    if "FS < " in text:
        return float(text.rsplit("FS < ", 1)[1])
    return 1.0


def angle_in(value: float, angles) -> float:
    """A trend moved by whole turns into the range swept, when it fits (the axis 350° in a range −30°…60° is −10°)."""

    low, high = min(angles), max(angles)
    for turns in (0, -1, 1, -2, 2):
        candidate = value + 360.0 * turns
        if low - 1e-9 <= candidate <= high + 1e-9:
            return candidate
    return value


class AxisPlotPage(QWidget):
    """The page of the selector; ``refresh()`` draws what the window says (``axis_plot_data``)."""

    key = "axis_plot"

    def __init__(self, host, controls: bool = False) -> None:
        import matplotlib

        matplotlib.use("QtAgg", force=False)
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
        from matplotlib.figure import Figure

        super().__init__()
        self.host = host
        self.views: list = []
        self.setObjectName("axis_plot_view")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.banner = QLabel()
        self.banner.setObjectName("axis_plot_banner")
        self.banner.setWordWrap(True)
        self.banner.setVisible(False)
        layout.addWidget(self.banner)
        self.empty = QWidget()
        inside = QVBoxLayout(self.empty)
        inside.addStretch(1)
        self.reason = QLabel()
        self.reason.setObjectName("axis_plot_reason")
        self.reason.setWordWrap(True)
        self.reason.setAlignment(Qt.AlignmentFlag.AlignCenter)
        inside.addWidget(self.reason)
        row = QHBoxLayout()
        row.addStretch(1)
        self.compute = QPushButton(tr("Compute Orientations"))
        self.compute.setObjectName("axis_plot_compute")
        self.compute.clicked.connect(lambda: host.compute_orientations())
        row.addWidget(self.compute)
        row.addStretch(1)
        inside.addLayout(row)
        inside.addStretch(1)
        layout.addWidget(self.empty)
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setObjectName("axis_plot_canvas")
        self.canvas.setMinimumSize(200, 160)
        layout.addWidget(self.canvas, 1)
        self.plot: dict | None = None
        self.kind = ""
        self.axes = None
        self.cross: list = []
        self.marker = None
        self.dragging = False
        self.readout = ""
        self.canvas.mpl_connect("motion_notify_event", self._moved)
        self.canvas.mpl_connect("button_press_event", self._pressed)
        self.canvas.mpl_connect("button_release_event", self._released)

    def active_view(self):
        return None

    # -------------------------------------------------------- drawing

    def refresh(self, force: bool = False) -> None:
        host = self.host
        reason = host.orientation_reason()
        plot = None if reason else host.axis_plot_data()
        self.plot = plot
        self.empty.setVisible(plot is None)
        self.canvas.setVisible(plot is not None)
        self.reason.setText(reason)
        self.figure.clear()
        self.cross, self.marker, self.axes = [], None, None
        if plot is None:
            self.banner.setVisible(False)
            self.canvas.draw_idle()
            return
        notes = []
        if plot["state"] == "stale":
            notes.append(tr("Out of date: the model has changed since the orientations were computed (Compute "
                            "Orientations computes them again)"))
        from ogr_infrablock.gui.said import said_of, text_of

        notes += [text_of(said_of(note)) for note in plot["notes"]]
        self.banner.setText("\n".join(notes))
        self.banner.setVisible(bool(notes))
        if plot["state"] == "stale":
            self.banner.setStyleSheet(f"color: {theme_color('error')};")
        else:
            self.banner.setStyleSheet("")
        self.kind = host.chart_kind(plot)
        background, ink = theme_color("canvas_bg"), theme_color("ink")
        self.figure.set_facecolor(background)
        {"contour": self._draw_contours, "bars": self._draw_bars, "curve": self._draw_curve}[self.kind](plot, ink,
                                                                                                      background)
        self.canvas.draw_idle()

    def _colours(self) -> str:
        return GREYS if self.host.display().grayscale else COLOURS

    def _shown(self, plot: dict) -> np.ndarray:
        values = np.asarray(plot["values"], dtype=float)
        if plot["quantity"] is None:
            return values
        out = values.copy()
        finite = np.isfinite(values)
        out[finite] = [shown(v, plot["quantity"], plot["units"]) for v in values[finite]]
        return out

    def _style(self, axes, ink: str, background: str) -> None:
        axes.set_facecolor(background)
        axes.tick_params(colors=ink)
        for spine in getattr(axes, "spines", {}).values():
            spine.set_color(ink)
        axes.xaxis.label.set_color(ink)
        axes.yaxis.label.set_color(ink)

    def _draw_contours(self, plot: dict, ink: str, background: str) -> None:
        from matplotlib.ticker import MaxNLocator

        axes = self.figure.add_subplot(111)
        self.axes = axes
        self._style(axes, ink, background)
        trends, plunges = np.asarray(plot["trends"]), np.asarray(plot["plunges"])
        values = self._shown(plot)
        finite = values[np.isfinite(values)]
        masked = np.ma.masked_invalid(values.T)
        if finite.size:
            low, high = float(finite.min()), float(finite.max())
            if high - low <= 1e-12 * max(1.0, abs(high)):
                low, high = low - 0.5, high + 0.5
            levels = MaxNLocator(nbins=16).tick_values(low, high)
            filled = axes.contourf(trends, plunges, masked, levels=levels, cmap=self._colours(), extend="neither")
            axes.contour(trends, plunges, masked, levels=levels, colors=ink, linewidths=0.4)
            bar = self.figure.colorbar(filled, ax=axes, orientation="horizontal", pad=0.14, fraction=0.06)
            bar.set_label(datum_title(plot), color=ink)
            bar.ax.tick_params(colors=ink)
        axes.set_xlim(trends.min(), trends.max())
        axes.set_ylim(plunges.min(), plunges.max())
        axes.set_xlabel(tr("Trend (°)"))
        axes.set_ylabel(tr("Plunge (°)"))
        current = plot["current"]
        x, y = angle_in(current["trend"], trends), current["plunge"]
        accent = theme_color("error")
        self.cross = [axes.axvline(x, color=accent, linewidth=1.2, linestyle="--"),
                      axes.axhline(y, color=accent, linewidth=1.2, linestyle="--")]
        self._draw_trace(axes, ink, both=True)

    def _draw_trace(self, axes, ink: str, both: bool) -> None:
        """RF-18: the orientations of a real alignment, with their labels."""

        trace = self.host.document.project.section("orientation").trace
        plot = self.plot
        for point in trace:
            if both:
                x, y = angle_in(point.trend, plot["trends"]), point.plunge
            elif len(plot["plunges"]) == 1:
                x, y = angle_in(point.trend, plot["trends"]), None
            else:
                x, y = point.plunge, None
            if y is None:
                y = self._value_along(x)
                if y is None:
                    continue
            axes.plot([x], [y], marker="o", markersize=5, color=ink, markerfacecolor="white", linestyle="none")
            if point.label:
                axes.annotate(point.label, (x, y), textcoords="offset points", xytext=(5, 5), color=ink, fontsize=8)

    def _draw_bars(self, plot: dict, ink: str, background: str) -> None:
        from matplotlib import colormaps
        from matplotlib.colors import Normalize

        axes = self.figure.add_subplot(111, projection="3d")
        self.axes = axes
        axes.set_facecolor(background)
        trends, plunges = np.asarray(plot["trends"]), np.asarray(plot["plunges"])
        values = self._shown(plot)
        finite = np.isfinite(values)
        width = (trends.max() - trends.min()) / max(1, len(trends) - 1) * 0.8
        depth = (plunges.max() - plunges.min()) / max(1, len(plunges) - 1) * 0.8
        top = float(values[finite].max()) if finite.any() else 1.0
        low = float(min(0.0, values[finite].min())) if finite.any() else 0.0
        norm = Normalize(vmin=low, vmax=top if top > low else low + 1.0)
        colours = colormaps[self._colours()]
        i, j = np.nonzero(finite)
        if len(i):
            heights = values[i, j]
            axes.bar3d(trends[i] - width / 2, plunges[j] - depth / 2, np.zeros(len(i)), width, depth, heights,
                       color=colours(norm(heights)), shade=True, edgecolor=ink, linewidth=0.2)
        axes.set_xlabel(tr("Trend (°)"))
        axes.set_ylabel(tr("Plunge (°)"))
        axes.set_zlabel(datum_title(plot))
        for axis in (axes.xaxis, axes.yaxis, axes.zaxis):
            axis.label.set_color(ink)
        axes.tick_params(colors=ink)
        current = plot["current"]
        x, y = angle_in(current["trend"], trends), current["plunge"]
        accent = theme_color("error")
        axes.plot([x, x], [y, y], [0.0, top * 1.1], color=accent, linewidth=2.0)
        self.marker = axes.text(x, y, top * 1.15, tr("Tunnel"), color=accent, fontweight="bold")

    def _curve_data(self, plot: dict) -> tuple[np.ndarray, np.ndarray, str]:
        if len(plot["trends"]) == 1:
            return np.asarray(plot["plunges"], dtype=float), self._shown(plot)[0, :], tr("Plunge (°)")
        return np.asarray(plot["trends"], dtype=float), self._shown(plot)[:, 0], tr("Trend (°)")

    def _value_along(self, x: float) -> float | None:
        xs, ys, _label = self._curve_data(self.plot)
        good = np.isfinite(ys)
        if not good.any() or x < xs.min() - 1e-9 or x > xs.max() + 1e-9:
            return None
        return float(np.interp(x, xs[good], ys[good]))

    def _draw_curve(self, plot: dict, ink: str, background: str) -> None:
        axes = self.figure.add_subplot(111)
        self.axes = axes
        self._style(axes, ink, background)
        xs, ys, label = self._curve_data(plot)
        accent, line = theme_color("error"), theme_color("accent")
        axes.plot(xs, ys, color=line, linewidth=1.6, marker="o", markersize=3)
        bubble = self.host.axis_plot_state.bubble
        if bubble is not None:
            other = self.host.axis_plot_data(bubble)
            if other is not None:
                sizes = np.asarray(other["values"], dtype=float).reshape(-1)
                good = np.isfinite(sizes) & np.isfinite(ys)
                if good.any():
                    low, high = sizes[good].min(), sizes[good].max()
                    scale = (sizes[good] - low) / (high - low) if high > low else np.full(good.sum(), 0.5)
                    axes.scatter(xs[good], ys[good], s=BUBBLE_SIZES[0] + scale * (BUBBLE_SIZES[1] - BUBBLE_SIZES[0]),
                                 color=line, alpha=0.35, edgecolors=ink, linewidths=0.5)
        axes.set_xlabel(label)
        axes.set_ylabel(datum_title(plot))
        current = plot["current"]
        x = current["plunge"] if len(plot["trends"]) == 1 else angle_in(current["trend"], xs)
        y = self._value_along(x)
        if y is not None:
            (self.marker,) = axes.plot([x], [y], marker="o", markersize=11, color=accent, markeredgecolor=ink,
                                       markeredgewidth=1.5, linestyle="none", zorder=5)
        self._draw_trace(axes, ink, both=False)

    # -------------------------------------------------------- the pointer (RF-13 to RF-15)

    def node_at(self, x: float, y: float | None) -> tuple[int, int] | None:
        """The node of the grid nearest a point of the plot (data coordinates); in a curve, of its abscissa."""

        plot = self.plot
        if plot is None or x is None:
            return None
        trends, plunges = np.asarray(plot["trends"]), np.asarray(plot["plunges"])
        if self.kind == "curve":
            if len(trends) == 1:
                return 0, int(np.argmin(np.abs(plunges - x)))
            return int(np.argmin(np.abs(trends - x))), 0
        if y is None:
            return None
        return int(np.argmin(np.abs(trends - x))), int(np.argmin(np.abs(plunges - y)))

    def readout_at(self, x: float, y: float | None) -> str:
        """RF-15 (decision 24): trend, plunge and value of the node nearest the point, with its combination."""

        node = self.node_at(x, y)
        if node is None:
            return ""
        plot = self.plot
        i, j = node
        value = plot["values"][i][j]
        datum = plot["datum"]
        text = value_cell(value, datum, plot["quantity"], plot["units"], tr)
        line = tr("Trend {trend}°, plunge {plunge}°: {value}").format(trend=f"{plot['trends'][i]:g}",
                                                                      plunge=f"{plot['plunges'][j]:g}", value=text)
        which = plot["combination"][i][j]
        if len(plot["combinations"]) > 1 and which >= 0:
            line += " — " + tr("joints {joints}").format(joints=", ".join(str(n) for n in plot["combinations"][which]))
        return line

    def _event_point(self, event) -> tuple[float | None, float | None]:
        if self.axes is None or event.inaxes is not self.axes or self.kind == "bars":
            return None, None
        return event.xdata, event.ydata

    def _moved(self, event) -> None:
        x, y = self._event_point(event)
        if self.dragging and x is not None:
            self.drag_to(x, y)
            return
        text = self.readout_at(x, y) if x is not None else ""
        self.readout = text
        self.canvas.setToolTip(text)
        self.host.view_panel.show_readout(text)

    def _pressed(self, event) -> None:
        x, y = self._event_point(event)
        if event.button == 3:
            self.context_menu().popup(self.canvas.mapToGlobal(self.canvas.rect().center()) if event.guiEvent is None
                                      else event.guiEvent.globalPosition().toPoint())
            return
        if x is None or event.button != 1:
            return
        if event.dblclick:
            self.double_clicked(x, y)
            return
        if self.near_marker(event.x, event.y):
            self.dragging = True

    def _released(self, event) -> None:
        if not self.dragging:
            return
        self.dragging = False
        x, y = self._event_point(event)
        if x is None:
            x, y = self._dragged
        self.drop_at(x, y)

    def near_marker(self, px: float, py: float) -> bool:
        """Whether a press (pixels of the canvas) is on the cross or on the dot of the axis (decision 20)."""

        if self.axes is None or self.plot is None or self.kind == "bars":
            return False
        current = self.plot["current"]
        if self.kind == "contour":
            x, y = self.axes.transData.transform((angle_in(current["trend"], self.plot["trends"]), current["plunge"]))
            return abs(px - x) <= GRAB_PIXELS or abs(py - y) <= GRAB_PIXELS
        if self.marker is None:
            return False
        xs, ys = self.marker.get_data()
        x, y = self.axes.transData.transform((xs[0], ys[0]))
        return math.hypot(px - x, py - y) <= GRAB_PIXELS * 1.5

    def drag_to(self, x: float, y: float | None) -> None:
        """Move the cross or the dot with the pointer (the model changes when it is let go)."""

        self._dragged = (x, y)
        if self.kind == "contour" and len(self.cross) == 2:
            self.cross[0].set_xdata([x, x])
            if y is not None:
                self.cross[1].set_ydata([y, y])
        elif self.kind == "curve" and self.marker is not None:
            value = self._value_along(x)
            if value is not None:
                self.marker.set_data([x], [value])
        self.canvas.draw_idle()

    def drop_at(self, x: float, y: float | None) -> None:
        """RF-13: the orientation where the cross or the dot was let go, in the model."""

        self.dragging = False
        self.double_clicked(x, y)

    def double_clicked(self, x: float, y: float | None) -> None:
        """RF-14: the orientation of the point of the plot in the model (in a curve, its angle only: decision 21)."""

        plot = self.plot
        if plot is None or x is None:
            return
        if self.kind == "curve":
            if len(plot["trends"]) == 1:
                self.host.set_axis_from_plot(None, x)
            else:
                self.host.set_axis_from_plot(x, None)
            return
        if y is not None:
            self.host.set_axis_from_plot(x, y)

    def context_menu(self) -> QMenu:
        """RF-14: «Go to Minimum» and «Go to Maximum» (the actions of «View»)."""

        menu = QMenu(self)
        for key in ("axis_plot_minimum", "axis_plot_maximum"):
            menu.addAction(self.host.actions_by_key[key])
        return menu
