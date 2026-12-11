# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the measure of the 3D views says (spec 011, RF-16; decision 23): the length between the first two points with
its trend and plunge, the local coordinates of each point and, with a third, the angle at the second; in the units of
the project (B12)."""

from __future__ import annotations

from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.numbers import format_number

from ogr_infrablock.core.views.scene import measure


def measure_text(host) -> str:
    """The lines the panel of the view and the status bar show of the measure of ``host`` ("" with no measure)."""

    live = getattr(host, "live_measure", None)  # a handle being dragged (decision 44)
    points = live if live is not None else host.view_state.measure
    if not host.measuring():
        return ""
    if not points:
        return tr("Click the first point of the measure (Esc ends)")
    units = host.units()
    length = units.symbol(Quantity.LENGTH)

    def coords(p) -> str:
        return ", ".join(format_number(units.shown(v, Quantity.LENGTH), 3, signed=True) for v in p)

    got = measure(points, host.scene().frame)
    names = ("A", "B", "C")
    lines = [f"{names[k]}: ({coords(p)}) {length}" for k, p in enumerate(got["points"])]
    if "length" in got:
        lines.append(tr("Length: {length} {unit}").format(
            length=format_number(units.shown(got["length"], Quantity.LENGTH), 3), unit=length))
        lines.append(tr("Trend / plunge A→B: {trend}° / {plunge}°").format(
            trend=format_number(got["trend"], 1), plunge=format_number(got["plunge"], 1)))
        dx, dy, dz = (format_number(units.shown(v, Quantity.LENGTH), 3, signed=True) for v in got["components"])
        lines.append(tr("Components A→B: ΔX {dx}, ΔY {dy}, ΔZ {dz} {unit}").format(dx=dx, dy=dy, dz=dz, unit=length))
    if "angle" in got:
        lines.append(tr("Angle ABC: {angle}°").format(angle=format_number(got["angle"], 2)))
    elif len(points) == 1:
        lines.append(tr("Click the second point"))
    elif len(points) == 2:
        lines.append(tr("Click a third point for the angle at B, or start again"))
    return "\n".join(lines)
