# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data tips of the views (spec 011, RF-18; decision 25).

How much a tip says is a preference of the user, «View → Data Tips»: «Max», «Min» or «None» (``DataTipMode`` of
OGR-GUI). «Min»: a wedge by its name, number and factor of safety, a bolt by its property, a vertex by its coordinates,
an annotation by its kind; «Max»: besides, the fields of «Filter Wedge Info», the length and the mode of failure of a
bolt, the length of a polyline. Every number with its unit (B12).
"""

from __future__ import annotations

from ogr_ui.data_tip_mode import DataTipMode
from ogr_ui.i18n import tr

from ogr_infrablock.gui.wedge_fields import fs_text, value_text, wedge_title


def mode_of(host) -> DataTipMode:
    return host.app.data_tip_mode()


def wedge_tip(host, wedge: dict) -> str:
    """The tip of a wedge (a datum of the result «wedges»)."""

    mode = mode_of(host)
    if mode is DataTipMode.NONE:
        return ""
    lines = [f"{wedge_title(wedge)}  ·  {tr('FS')} {fs_text(wedge['fs'])}"]
    if mode is DataTipMode.MAXIMUM:
        units = host.document.project.units
        for item in host.wedge_fields():
            if item.per_joint or item.key == "fs":
                continue
            lines.append(f"{tr(item.text)}: {value_text(wedge, item, units)}")
    return "\n".join(lines)


def _length(host, value: float) -> str:
    from ogr_coreblock.units import Quantity
    from ogr_ui.numbers import format_number

    units = host.units()
    return f"{format_number(units.shown(value, Quantity.LENGTH), 3)} {units.symbol(Quantity.LENGTH)}"


def vertex_tip(host, index: int, point) -> str:
    """A vertex of the section: «Vertex 3: X …, Y … m»."""

    from ogr_coreblock.units import Quantity
    from ogr_ui.numbers import format_number

    units = host.units()
    x, y = (format_number(units.shown(v, Quantity.LENGTH), 3, signed=True) for v in point)
    return tr("Vertex {number}: X {x}, Y {y} {unit}").format(number=index + 1, x=x, y=y,
                                                              unit=units.symbol(Quantity.LENGTH))


#: the kind of item of the support (spec 009) of each source of a bolt of the result «bolts»
BOLT_KINDS = {"pattern": "patterns", "spot": "spot_bolts", "end_pattern": "end_patterns",
              "end_spot": "end_spot_bolts"}


def _bolt_lines(host, kind: str, item, mode: DataTipMode) -> list[str]:
    """A bolt of ``item`` by its property and, on «Max», its length and the spacing of its pattern."""

    support = host.document.project.section("support")
    prop = next((p for p in support.bolt_properties if p.key == item.property), None)
    lines = [tr("Bolt: {name}").format(name=prop.name if prop else item.property)]
    if mode is DataTipMode.MAXIMUM:
        lines.append(tr("Length: {length}").format(length=_length(host, item.length)))
        if kind == "patterns":
            lines.append(tr("Spacing: {in_plane} × {out_of_plane}").format(
                in_plane=_length(host, item.in_plane_spacing), out_of_plane=_length(host, item.out_of_plane_spacing)))
    return lines


def bolt_tip(host, bolt) -> str:
    """A bolt drawn in 3D (a ``BoltSegment`` of the scene; change of 2026-12-11, decision 45): as in the designers,
    and on «Max» the wedge it acts on and its mode of failure."""

    mode = mode_of(host)
    if mode is DataTipMode.NONE:
        return ""
    kind = BOLT_KINDS.get(bolt.key[0])
    items = host.document.project.section("support").items(kind) if kind else ()
    if not 0 <= bolt.key[1] < len(items):
        return ""
    lines = _bolt_lines(host, kind, items[bolt.key[1]], mode)
    if mode is DataTipMode.MAXIMUM and bolt.wedge is not None:
        from ogr_infrablock.gui.bolt_info import FAILURE_TEXTS

        failure = tr(FAILURE_TEXTS.get(bolt.failure or "none", "None"))
        wedge = host.scene().wedge(bolt.wedge)
        name = wedge_title(wedge.data) if wedge is not None else str(bolt.wedge)
        lines.append(tr("Acting on {wedge} · failure: {mode}").format(wedge=name, mode=failure))
        # spec 011, decision 62 (R01-08, RF-6; the help of the reference program: «Wedge Length, Anchorage Length,
        # Bolt Failure Mode, Support Force, and Bolt Efficiency»)
        if bolt.inside is not None:
            lines.append(tr("Wedge length {inside} · anchorage {anchored}").format(
                inside=_length(host, bolt.inside), anchored=_length(host, bolt.anchored or 0.0)))
            lines.append(tr("Force {force} · efficiency {efficiency}").format(
                force=_force(host, bolt.force or 0.0), efficiency=_efficiency(bolt.efficiency)))
    return "\n".join(lines)


def _force(host, value: float) -> str:
    from ogr_infrablock.api import units as unit_systems

    return unit_systems.write(value, "force", host.document.project.units)


def _efficiency(value) -> str:
    return "—" if value is None else f"{value:.4f}"


#: decision 39 of spec 009 (R01-08, RF-6): the wedges a bolt of a designer acts on that its tip lists
TIP_WEDGES = 4


def support_tip(host, kind: str, index: int, position: int | None = None) -> str:
    """An item of the support in a designer (spec 009): a bolt by its property (and its length, spacing and, on
    «Max», for the bolt at ``position`` of its pattern, a line for each wedge it acts on with its length in the wedge,
    its anchorage, its force, its efficiency and its mode: decision 39, R01-08, RF-6), a layer by its shotcrete, a
    pressure by its value."""

    from ogr_infrablock.api import units as unit_systems

    mode = mode_of(host)
    if mode is DataTipMode.NONE:
        return ""
    support = host.document.project.section("support")
    item = support.items(kind)[index]
    if kind in BOLT_KINDS.values():
        lines = _bolt_lines(host, kind, item, mode)
        if mode is DataTipMode.MAXIMUM:
            sources = {v: k for k, v in BOLT_KINDS.items()}
            data, _ = host.wedges_result()
            acting = [b for b in (data or {}).get("bolts", []) if b["source"] == sources[kind] and b["item"] == index
                      and (position is None or b["position"] == position)]
            if acting:
                from ogr_infrablock.gui.bolt_info import FAILURE_TEXTS

                names = {w["number"]: wedge_title(w) for w in (data or {}).get("wedges", [])}
                for bolt in acting[:TIP_WEDGES]:
                    lines.append(tr("{wedge}: wedge length {inside}, anchorage {anchored}, {force}, efficiency "
                                    "{efficiency}, {mode}").format(
                        wedge=names.get(bolt["wedge"], f"[{bolt['wedge']}]"), inside=_length(host, bolt["inside"]),
                        anchored=_length(host, bolt["anchored"]), force=_force(host, bolt["force"]),
                        efficiency=_efficiency(bolt["efficiency"]), mode=tr(FAILURE_TEXTS[bolt["failure"]])))
                if len(acting) > TIP_WEDGES:
                    lines.append(tr("… and {count} more").format(count=len(acting) - TIP_WEDGES))
            else:
                lines.append(tr("It acts on no wedge"))
        return "\n".join(lines)
    if kind == "shotcrete_layers":
        prop = next((p for p in support.shotcrete_properties if p.key == item.property), None)
        return tr("Shotcrete: {name}").format(name=prop.name if prop else item.property)
    value = unit_systems.write(item.magnitude, "stress", host.document.project.units)
    return tr("Pressure: {value}").format(value=value + " " + (tr("active") if item.active else tr("passive")))


def section_tip(host, x: float, y: float) -> str:
    """RF-18: the tip of what is under (x, y) in the view of the section or a designer: an annotation, a vertex, an
    item of the support, a wedge."""

    if mode_of(host) is DataTipMode.NONE:
        return ""
    view = host.view
    tolerance = view.pick_tolerance()
    annotation = getattr(host, "annotation_tip", None)
    if annotation is not None:
        text = annotation(x, y)
        if text:
            return text
    if view.mode == "section":
        for index, point in enumerate(view.section):
            if abs(point[0] - x) <= tolerance and abs(point[1] - y) <= tolerance:
                return vertex_tip(host, index, point)
        return ""
    from ogr_infrablock.gui.support_drawing import hit_bolt, wedge_at

    found = hit_bolt(view.scene, x, y, tolerance)
    if found is not None:
        return support_tip(host, *found)
    number = wedge_at(view.scene, x, y)
    if number is not None:
        data, _ = host.wedges_result()
        wedge = next((w for w in (data or {}).get("wedges", []) if w["number"] == number), None)
        if wedge is not None:
            return wedge_tip(host, wedge)
    return ""
