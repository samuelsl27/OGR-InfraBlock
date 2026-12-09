# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The filters of failure modes and of joint codes (spec 010, RF-12 to RF-15; plan, «Filtros»).

After the equilibrium, a wedge whose mode the failure mode filter excludes, or a perimeter wedge whose code the
joint code filter excludes (decision 17: it names the wedges 1 to 8), is marked not valid with the reason, keeping
its data (decision 19: «flagged as invalid»). The modes are those of the dialog of the reference program: sliding
on two joints and on one, by their role in the combination (joint 1 is the first of the combination), infinitely
stable, falling and lifting.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Sequence

from ogr_coreblock.mechanics import FailureMode

from ogr_infrablock.core.messages import say
from ogr_infrablock.core.wedges.options import WedgeFilter

#: what each mode is called, as the dialog and the reason write it (English texts of ``tr()``)
MODE_TEXTS = {"sliding_12": "Sliding on joints 1 and 2", "sliding_13": "Sliding on joints 1 and 3",
              "sliding_23": "Sliding on joints 2 and 3", "sliding_1": "Sliding on joint 1 only",
              "sliding_2": "Sliding on joint 2 only", "sliding_3": "Sliding on joint 3 only",
              "stable": "Infinitely stable", "falling": "Falling", "lifting": "Lifting"}


def mode_of(wedge, combination: Sequence[int]) -> str | None:
    """RF-12: the mode of ``wedge`` (a ``compute.Wedge``) as the filter names it, the joints it slides on by their
    role in ``combination`` (the numbers of its three joints in order); None when it has none (not valid)."""

    mode = FailureMode(int(wedge.mode))
    if mode == FailureMode.STABLE:
        return "stable"
    if mode == FailureMode.FALLS:
        return "falling"
    if mode == FailureMode.LIFTS:
        return "lifting"
    if mode in (FailureMode.SLIDING_ONE, FailureMode.SLIDING_TWO):
        roles = sorted(list(combination).index(number) + 1 for number in wedge.sliding_joints)
        return "sliding_" + "".join(str(role) for role in roles)
    return None


def apply_filters(wedges: list, value: WedgeFilter, combination: Sequence[int]) -> list:
    """RF-14: the wedges with those the filters exclude marked not valid with their reason and data."""

    if not value.excludes_any():
        return list(wedges)
    out = []
    for wedge in wedges:
        if wedge.valid:
            mode = mode_of(wedge, combination)
            if mode is not None and not value.allows_mode(mode):
                # one message per mode: a field that is a term does not cross the API as one (``Said.as_dict``)
                wedge = replace(wedge, valid=False, reason=say("wedge.filtered_mode_" + mode, mode=mode))
            elif wedge.kind == "perimeter" and not value.allows_code(wedge.code):
                wedge = replace(wedge, valid=False, reason=say("wedge.filtered_code", joint_code=wedge.code_text))
        out.append(wedge)
    return out
