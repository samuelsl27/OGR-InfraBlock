# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Copying and exporting the view in front (spec 011, RF-22; decision 29; plan, «Exportar y copiar»).

The whole view (every panel of a view of several), at a scale of its size on the screen (1× to 4×): the view of the
section and of the designers painted again on a scaled painter (a PNG) or on an SVG generator (vector); the stereonet
with its own image (OGR-CoreBlock 014); a page of 3D views with the picture of each view at its scaled size
(OGR-CoreBlock 015) and its texts painted over. The informe of spec 014 takes its figures from here.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

#: the scales offered (RF-22)
SCALES = (1, 2, 3, 4)


def front_widget(window) -> QWidget:
    """The widget of the view in front."""

    return window.stack.currentWidget()


def svg_possible(window) -> bool:
    """SVG is vector: the section, the designers and the stereonet (decision 29)."""

    return window.current_view in ("section", "perimeter", "end", "stereonet")


def view_image(window, scale: float = 1.0) -> QImage:
    """The view in front as an image at ``scale`` times its size on the screen."""

    widget = front_widget(window)
    size = widget.size()
    width, height = max(1, round(size.width() * scale)), max(1, round(size.height() * scale))
    if window.current_view == "stereonet":
        return widget.stereonet.render_image(width, height)
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor(theme_color("canvas_bg")))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    if window.current_view in ("section", "perimeter", "end"):
        painter.scale(scale, scale)
        widget.render(painter, QPoint(0, 0))
    else:
        _paint_page(painter, widget, scale)
    painter.end()
    return image


def _paint_page(painter: QPainter, page, scale: float) -> None:
    """A page of 3D views: each view at its place with its picture at the scale, and the other widgets (the data of
    each wedge) painted over."""

    covered = []
    for view in page.views:
        if not view.isVisible():
            continue
        top_left = view.canvas.mapTo(page, QPoint(0, 0))
        canvas = view.canvas
        w, h = max(1, round(canvas.width() * scale)), max(1, round(canvas.height() * scale))
        picture = canvas.render_image(w, h)
        painter.drawImage(QPointF(top_left.x() * scale, top_left.y() * scale), picture)
        covered.append(view)
    for label in page.findChildren(QLabel):
        if not label.isVisible() or not label.text():
            continue
        at = label.mapTo(page, QPoint(0, 0))
        painter.save()
        painter.translate(at.x() * scale, at.y() * scale)
        painter.scale(scale, scale)
        label.render(painter, QPoint(0, 0))
        painter.restore()


def save_view(window, path: str, scale: float = 1.0) -> None:
    """RF-22: the view in front to ``path``: PNG, or SVG where the view is vector (decision 29)."""

    widget = front_widget(window)
    if path.lower().endswith(".svg"):
        if not svg_possible(window):
            raise ValueError("the 3D views are saved as PNG")
        if window.current_view == "stereonet":
            widget.stereonet.save_image(path, widget.width(), widget.height())
            return
        from PySide6.QtSvg import QSvgGenerator

        generator = QSvgGenerator()
        generator.setFileName(path)
        generator.setSize(widget.size())
        generator.setViewBox(QRectF(0, 0, widget.width(), widget.height()))
        generator.setTitle(window.project_name())
        painter = QPainter(generator)
        widget.render(painter, QPoint(0, 0))
        painter.end()
        return
    if not view_image(window, scale).save(path, "PNG"):
        raise OSError(f"the image could not be written to {path!r}")


def copy_view(window) -> QImage:
    """RF-22: the view in front, as it is on the screen, to the clipboard."""

    image = view_image(window, 1.0)
    QGuiApplication.clipboard().setImage(image)
    return image


class ExportDialog(QDialog):
    """RF-22: the scale (and the size it gives) and the format; accepted, the window asks where."""

    def __init__(self, parent, size: QSize, svg: bool) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Export Image"))
        self._size = size
        self.scale = QSpinBox()
        self.scale.setRange(SCALES[0], SCALES[-1])
        self.scale.setSuffix(" ×")
        self.scale.setValue(2)
        self.pixels = QLabel()
        self.format = QComboBox()
        self.format.addItem("PNG", "png")
        if svg:
            self.format.addItem("SVG", "svg")
        else:
            self.format.setToolTip(tr("The 3D views are saved as PNG"))
        form = QFormLayout()
        form.addRow(tr("Format"), self.format)
        form.addRow(tr("Scale of the view"), self.scale)
        form.addRow(tr("Size"), self.pixels)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.scale.valueChanged.connect(self._show_size)
        self.format.currentIndexChanged.connect(self._show_size)
        self._show_size()

    def _show_size(self, *_args) -> None:
        vector = self.format.currentData() == "svg"
        self.scale.setEnabled(not vector)
        self.scale.setToolTip(tr("An SVG drawing has no pixels: it has every scale") if vector else "")
        k = self.scale.value()
        self.pixels.setText(tr("Vector") if vector else
                            tr("{width} × {height} px").format(width=self._size.width() * k,
                                                               height=self._size.height() * k))

    def values(self) -> dict:
        return {"format": self.format.currentData(), "scale": self.scale.value()}
