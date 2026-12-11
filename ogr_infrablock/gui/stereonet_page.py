# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The view «Stereonet» (spec 011, RF-4, RF-5; decision 8).

The stereonet of OGR-CoreBlock 014 with the joints of the project as great circles with their number and orientation
(«J1 60/030»), those of the combination in their colour and editable, the others light grey and dashed (hidden when the
display option says so), and the axis of the tunnel as a trace to its trend with a cross at its plunge; equal angle or
equal area as the display options say (RF-19). The fields of the joints of the combination are beside the net, with
arrows of 1°; a drag or a field changes the joint in one step «Joint orientation» (``joint_orientation_set``), which
recomputes at once (B2, B3).
"""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtWidgets import QVBoxLayout, QWidget

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.gui.joint_values import joint_colour


class StereonetPage(QWidget):
    """``refresh()`` draws the joints and the axis of the project of ``host``."""

    key = "stereonet"

    def __init__(self, host, controls: bool = False) -> None:
        from ogr_coreblock.ui.stereonet import StereonetWidget

        super().__init__()
        self.host = host
        self.views: list = []
        self.stereonet = StereonetWidget()
        self.stereonet.setObjectName("stereonet_view")
        self.stereonet.set_fields_visible(True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stereonet)
        self.stereonet.plane_edited.connect(self._edited)
        self.stereonet.status_text.connect(lambda text: host.statusBar().showMessage(text, 3000) if text else None)
        self._key = None

    def data(self):
        """RF-4: the joints and the axis as the stereonet draws them."""

        from ogr_coreblock.ui.stereonet import StereoLine, StereonetData, StereoPlane

        from ogr_infrablock.core.excavation.model import axis_of
        from ogr_infrablock.gui.view3d_pages import grey

        project = self.host.document.project
        display = self.host.display()
        paint = grey if display.grayscale else (lambda c: c)
        joints = project.section("joints")
        light = theme_color("separator")
        planes = []
        for number, joint in enumerate(joints.joints, start=1):
            used = number in joints.combination
            if not used and not display.unused_joints:
                continue
            planes.append(StereoPlane(f"j{number}", f"J{number}", joint.dip, joint.dip_direction % 360.0,
                                      paint(joint_colour(number)) if used else light, style="solid" if used else "dash",
                                      editable=used))
        trend, plunge = axis_of(project)
        axis = StereoLine("axis", tr("Tunnel axis"), trend, plunge, theme_color("ink"), symbol="cross", trace="radius")
        return StereonetData(planes=tuple(planes), lines=(axis,))

    def refresh(self, force: bool = False) -> None:
        project = self.host.document.project
        key = (project.section("joints"), project.section("excavation"), project.section("analysis"),
               self.host.display())
        if force or key != self._key:
            self.stereonet.set_data(self.data())
            self._key = key
        options = self.stereonet.options()
        method = self.host.display().projection
        if options.method != method:
            self.stereonet.set_options(replace(options, method=method))

    def _edited(self, key: str, dip: float, dip_direction: float) -> None:
        """RF-5: a joint dragged or typed: one step «Joint orientation» that recomputes."""

        number = int(key[1:])
        if self.host.run("joint_orientation_set", number=number, dip=float(dip), dip_direction=float(dip_direction),
                         compute=False) is not None:
            self.host.changed()

    def active_view(self):
        return None
