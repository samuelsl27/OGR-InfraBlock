# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Which wedges and bolts of the 3D scene are shown (spec 011, RF-12, RF-13, decision 19), in the core so that the 3D
DXF of spec 014 (RF-12, decision 19) exports what the views show, without a window.
"""

from __future__ import annotations

#: spec 011, RF-12: the visibilities of the wedges
WEDGE_VISIBILITY = ("all", "perimeter", "end", "below_design", "chosen", "none")
#: spec 009, RF-27: the visibilities of the bolts
BOLT_VISIBILITY = ("crossing", "all", "none")


def wedge_shown(wedge, mode: str, chosen, design_fs: float) -> bool:
    """RF-12: whether ``wedge`` (a ``WedgeSolid`` of the scene) is shown with the visibility ``mode``; ``chosen``, the
    numbers of the wedges chosen (mode «chosen»)."""

    if mode == "none":
        return False
    if mode == "perimeter":
        return wedge.kind == "perimeter"
    if mode == "end":
        return wedge.kind == "end"
    if mode == "below_design":
        fs = wedge.data.get("fs")
        return wedge.valid and fs is not None and fs == fs and fs < design_fs
    if mode == "chosen":
        return wedge.number in set(chosen or ())
    return True


def bolt_shown(bolt, visibility: str, failure: str | None) -> bool:
    """RF-13, decision 19: a bolt drawn with the visibility of the designers and, when given, the mode of failure."""

    if visibility == "none":
        return False
    if failure is not None:
        return bolt.wedge is not None and bolt.failure == failure
    return visibility == "all" or bolt.wedge is not None
