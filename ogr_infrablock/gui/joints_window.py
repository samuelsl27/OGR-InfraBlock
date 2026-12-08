# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the joints (spec 004, RF-6, RF-13, RF-27, RF-33, RF-34): the menu
«Joints», the three joints of the combination in the status bar, and the import of joints.

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``excavation_window``: it edits the
project only through the API (``run``) and then calls ``changed`` (recompute and redraw).
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.core.joints.combinations import count
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.joint_values import joint_colour, orientation_text


def status_text(joints) -> str:
    """RF-34: the three joints of the combination, each with a square of its colour, its number and its
    orientation («J1: 45/180»), as rich text for the status bar."""

    parts = []
    for number in joints.combination:
        joint = joints.joint(number)
        parts.append(f'<span style="color:{joint_colour(number)}">&#9632;</span> '
                     f"J{number}: {orientation_text(joint.dip, joint.dip_direction)}")
    return "&nbsp;&nbsp;".join(parts)


class JointsWindow:
    """The joints' part of the main window."""

    def _show_joints(self) -> None:
        joints = self.document.project.section("joints")
        label = self.status_slot("joints")
        label.setTextFormat(Qt.TextFormat.RichText)
        label.setText(status_text(joints))
        label.setToolTip(tr("The three joints that form the wedges"))
        why = tr("There are only three joints: there is no other combination")
        for key in ("previous_combination", "next_combination"):
            gate(self.actions_by_key[key], count(joints.count) > 1, why)

    def do_joint_orientations(self) -> None:
        """RF-33: «Input Data» on the tab of the joints."""

        self.do_input_data("joints")

    def do_joint_properties(self) -> None:
        """RF-33: «Input Data» on the tab of the joint properties."""

        self.do_input_data("properties")

    def _combination(self, step: int) -> None:
        if self.run("joints_combination", step=step, compute=False) is not None:
            self.changed()

    def do_previous_combination(self) -> None:
        """RF-13: the previous combination of three joints, one step «Joint combination»."""

        self._combination(-1)

    def do_next_combination(self) -> None:
        """RF-13: the next combination of three joints, one step «Joint combination»."""

        self._combination(1)

    def do_import_joints(self) -> None:
        """RF-27: «Import Joints...», a dialog that is not modal."""

        from ogr_infrablock.gui.import_joints import ImportJointsDialog

        dialog = ImportJointsDialog(self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.import_dialog = dialog
        dialog.show()
        dialog.browse()

    def apply_import(self, values: dict) -> dict | None:
        """RF-27: import as the dialog says, in one step «Import joints»; what the API answered, or None
        when it refused (said on the status bar)."""

        done = self.run("joints_import", compute=False, **values)
        if done is not None:
            self.changed()
            self.statusBar().showMessage(tr("{added} joints imported; {left} left out as repeated").format(
                added=done["added"], left=done["left_out"]), 10000)
        return done
