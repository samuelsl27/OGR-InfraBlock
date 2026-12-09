# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialog «Failure Mode Filter» (spec 010, RF-12, RF-13; plan, «Diálogo "Failure Mode Filter"»).

Two groups, each with its box «Apply»: the failure modes (sliding on two joints and on one, with the orientation of
the joints of the combination by their role; infinitely stable; falling; lifting) and the joint codes 000 to 111 with
the perimeter wedge each forms. A group not applied is grey (its boxes keep what they say). Modal (``open()``);
``values()`` gives what ``filter_set`` takes once accepted.
"""

from __future__ import annotations

from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
)

from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr

from ogr_infrablock.core.wedges.filters import MODE_TEXTS
from ogr_infrablock.core.wedges.options import MODES
from ogr_infrablock.gui.joint_values import orientation_text


class FailureModeFilterDialog(QDialog):
    """``data`` is what ``filter_get`` gives under «filter»; ``joints`` the numbers, dips and dip directions of the
    three joints of the combination."""

    def __init__(self, parent, data: dict, joints) -> None:
        super().__init__(parent)
        self.setObjectName("failure_mode_filter_dialog")
        self.setWindowTitle(tr("Failure Mode Filter"))
        layout = QVBoxLayout(self)
        names = ", ".join(tr("joint {role} is J{number} {orientation}").format(
            role=k + 1, number=number, orientation=orientation_text(dip, direction))
            for k, (number, dip, direction) in enumerate(joints))
        note = QLabel(tr("Joints of the combination: {names}").format(names=names))
        note.setWordWrap(True)
        layout.addWidget(note)
        self.modes_group = QGroupBox(tr("Apply Failure Mode Filter"))
        self.modes_group.setObjectName("filter_modes")
        self.modes_group.setCheckable(True)
        self.modes_group.setChecked(bool(data["modes"]["apply"]))
        grid = QGridLayout(self.modes_group)
        self.modes: dict[str, QCheckBox] = {}
        for index, mode in enumerate(MODES):
            box = QCheckBox(tr("Allow: {mode}").format(mode=tr(MODE_TEXTS[mode])))
            box.setObjectName(f"filter_{mode}")
            box.setChecked(bool(data["modes"][mode]))
            self.modes[mode] = box
            grid.addWidget(box, index, 0)
        layout.addWidget(self.modes_group)
        self.codes_group = QGroupBox(tr("Apply Joint Code Filter"))
        self.codes_group.setObjectName("filter_codes")
        self.codes_group.setCheckable(True)
        self.codes_group.setChecked(bool(data["codes"]["apply"]))
        grid = QGridLayout(self.codes_group)
        self.codes: list[QCheckBox] = []
        for code in range(8):
            box = QCheckBox(tr("Allow joint code {code} (wedge {number})").format(code=format(code, "03b"),
                                                                                  number=code + 1))
            box.setObjectName(f"filter_code_{code}")
            box.setChecked(bool(data["codes"]["allow"][code]))
            self.codes.append(box)
            grid.addWidget(box, code % 4, code // 4)
        layout.addWidget(self.codes_group)
        explain = QLabel(tr("A wedge the filters exclude is not valid: it is grey, with the reason, and is left out "
                            "of the critical wedges"))
        explain.setWordWrap(True)
        layout.addWidget(explain)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        open_at_content_size(self, QSize(460, 520))

    def values(self) -> dict:
        """What ``filter_set`` takes."""

        return {"modes_on": self.modes_group.isChecked(),
                "modes": {mode: box.isChecked() for mode, box in self.modes.items()},
                "codes_on": self.codes_group.isChecked(), "codes": [box.isChecked() for box in self.codes]}
