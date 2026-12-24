# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The contours on the joint faces of the wedges in 3D (spec 011, RF-17; decision 24; from spec 007, RF-15, and spec
008, RF-19, RF-20).

The values are those of the API: the stresses of spec 008 on the triangles of each joint face of a perimeter wedge
(``wedge_stress_get``: the field stress must be used) and the water pressure of spec 007 on the same triangles of any
wedge (``wedge_water_get``). The joint faces of each wedge with contours are a block of the 3D view of their own, with
no name, the direction of their wedge (they move with it) and one value per triangle; the wedge is drawn then without
its joint faces. One range for every wedge (the legend of OGR-CoreBlock shows the first): automatic over all the values
(the whole range: the extreme is what matters, as the stress at a wall), automatic over the central range of the data
when the user asks (decision 67, R01-10) or the one fixed in «Contour Options...» of OGR-GUI. The triangles are seen
with the edges of the view («Show triangles»).
"""

from __future__ import annotations

import numpy as np

from ogr_ui.i18n import tr

from ogr_infrablock.core.messages import ProjectError

#: the unit of each contour
QUANTITY = "stress"


def _label(key: str) -> str:
    from ogr_infrablock.gui.view_panel import CONTOUR_TEXTS

    return CONTOUR_TEXTS[key]


def _faces(host, wedge, key: str):
    """(triangles (T, 3, 3) where the wedge is drawn, values (T,)) of the joint faces of ``wedge``, or a reason."""

    from ogr_infrablock.api.ops import call
    from ogr_infrablock.core.messages import say
    from ogr_infrablock.gui.said import text_of

    if key == "water":
        got = call(host.app.workspace, "wedge_water_get", project_id=host.project_id, number=wedge.number)["joints"]
        if not any(face["wet"] for face in got):
            return text_of(say("contour.no_water", number=wedge.number))
        field = "pressure"
    else:
        if wedge.kind == "end":
            return text_of(say("contour.not_perimeter", number=wedge.number))
        if not host.document.project.section("stress").use:
            return text_of(say("contour.no_stress"))
        got = call(host.app.workspace, "wedge_stress_get", project_id=host.project_id, number=wedge.number)["joints"]
        field = key
    triangles = [np.asarray(face["vertices"], dtype=float).reshape(-1, 3, 3) for face in got]
    values = [np.asarray(face[field], dtype=float) for face in got]
    triangles = np.vstack(triangles) + wedge.shift if triangles else np.zeros((0, 3, 3))
    values = np.concatenate(values) if values else np.zeros(0)
    keep = np.isfinite(values)
    return triangles[keep], values[keep]


def contour_data(host, scene) -> dict:
    """``{number: (triangles, values)}`` of the wedges drawn, and the reasons of those that have none; cached by the
    scene and what is drawn (the stresses take a while)."""

    key = host.view_state.contour
    cache = getattr(host, "_contour_cache", None)
    if cache is not None and cache[0] is scene and cache[1] == key:
        return cache[2]
    found, reasons = {}, []
    for wedge in scene.wedges:
        if not wedge.drawable or not wedge.valid:
            continue
        try:
            got = _faces(host, wedge, key)
        except ProjectError:
            continue
        if isinstance(got, str):
            reasons.append(got)
        elif len(got[1]):
            found[wedge.number] = got
    result = {"faces": found, "reasons": reasons}
    host._contour_cache = (scene, key, result)
    return result


#: decision 67 (R01-10, RF-4): the central range leaves out this share of the area of the faces at each end: the 98 %
#: OGR-GUI gives an automatic maximum by default (``ContourField.fit_percentile``), at both ends
CENTRAL_TAIL = 0.02


def every_value(faces: dict) -> tuple[np.ndarray, np.ndarray]:
    """The values of every triangle of ``faces`` ({number: (triangles, values)}) and the areas of the triangles."""

    if not faces:
        return np.zeros(0), np.zeros(0)
    triangles = np.concatenate([t for t, _values in faces.values()])
    cross = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    return np.concatenate([v for _t, v in faces.values()]), 0.5 * np.linalg.norm(cross, axis=1)


def central_range(values, areas, tail: float = CENTRAL_TAIL) -> tuple[float, float]:
    """Decision 67 (R01-10, RF-4): the least and the greatest value once the ``tail`` of the area with the least values
    and that with the greatest are left out. By area and not by triangles: how finely a corner is divided does not move
    the legend. When what is left has one value only, the whole range."""

    values, areas = np.asarray(values, dtype=float), np.asarray(areas, dtype=float)
    order = np.argsort(values, kind="stable")
    values, up_to = values[order], np.cumsum(areas[order])
    total, slack = up_to[-1], 1e-9  # a limit that falls between two faces does not depend on the rounding of the sum
    low = values[min(int(np.searchsorted(up_to, (tail + slack) * total, side="right")), len(values) - 1)]
    high = values[min(int(np.searchsorted(up_to, (1.0 - tail - slack) * total, side="left")), len(values) - 1)]
    return (float(low), float(high)) if high > low else (float(values[0]), float(values[-1]))


def fixed_range(host) -> bool:
    """Whether the range of what is drawn is the one the user fixed in «Contour Options...»."""

    settings = host.view_state.settings.get(host.view_state.contour)
    return settings is not None and not settings.auto_range


def settings_of(host, values, areas):
    """The contour settings of what is drawn: those of «Contour Options...», or automatic over every value (or over
    their central range, decision 67)."""

    from ogr_ui.contours import ContourSettings

    key = host.view_state.contour
    settings = host.view_state.settings.get(key)
    if settings is None:
        settings = ContourSettings.automatic(key)
    else:
        settings = ContourSettings.from_dict(settings.to_dict())
    if settings.auto_range:
        if host.view_state.central and len(values):
            values = np.clip(values, *central_range(values, areas))
        settings.fit_to(list(values), percentile=1.0)  # the whole range (OGR-GUI: «the extreme is the point»)
    return settings


def contour_layers(host, scene) -> list:
    """RF-17: ``[{"number", "block", "field"}]`` of the wedges of ``scene`` with contours (none by default)."""

    from ogr_coreblock.ui.view3d import Block3D, ScalarField3D

    from ogr_infrablock.api import units as unit_systems

    host.contour_note = ""
    key = host.view_state.contour
    if key == "none" or not scene.computed:
        return []
    data = contour_data(host, scene)
    faces = data["faces"]
    if data["reasons"]:
        host.contour_note = data["reasons"][0]
    if not faces:
        return []
    every, areas = every_value(faces)
    settings = settings_of(host, every, areas)
    units = host.document.project.units
    if host.view_state.central and settings.auto_range \
            and (settings.vmin > every.min() or settings.vmax < every.max()):
        # what the legend leaves out is said: those faces have the colour of its ends
        note = tr("The legend leaves out the ends of the data, which go from {low} to {high}").format(
            low=unit_systems.write(float(every.min()), QUANTITY, units),
            high=unit_systems.write(float(every.max()), QUANTITY, units))
        host.contour_note = "\n".join(part for part in (note, host.contour_note) if part)
    system = unit_systems.system(units)
    title = f"{tr(_label(key))} ({system.symbol(unit_systems.quantity(QUANTITY))})"
    layers = []
    for number, (triangles, values) in faces.items():
        wedge = scene.wedge(number)
        vertices = triangles.reshape(-1, 3)
        polygons = tuple((3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(triangles)))
        shown = _shown(values, units)
        tip = tr("{what} on the joints of wedge [{number}]: {low} to {high}").format(
            what=tr(_label(key)), number=number, low=unit_systems.write(float(values.min()), QUANTITY, units),
            high=unit_systems.write(float(values.max()), QUANTITY, units))
        # the point of its wedge (decision 75): the two are pieces of one, and neither hides the apex of the other
        block = Block3D(f"c{number}", "", vertices, polygons, None, None, wedge.direction, tip,
                        label_point=wedge.apex)
        field = ScalarField3D(f"f{number}", title, f"c{number}", shown, "face",
                              _shown_settings(settings, units), title)
        layers.append({"number": number, "block": block, "field": field})
    return layers


def _shown_settings(settings, units):
    """The settings in the unit of the project (the values drawn are)."""

    from ogr_ui.contours import ContourSettings

    shown = ContourSettings.from_dict(settings.to_dict())
    shown.vmin, shown.vmax = (float(v) for v in _shown(np.array([settings.vmin, settings.vmax]), units))
    return shown


def _shown(values, units) -> np.ndarray:
    """Stresses in kPa in the unit of the project (OGR-CoreBlock 012)."""

    from ogr_coreblock.units import from_internal

    from ogr_infrablock.api import units as unit_systems

    return np.asarray(from_internal(np.asarray(values, dtype=float), unit_systems.quantity(QUANTITY),
                                    unit_systems.system(units)), dtype=float)


def open_contour_options(host) -> None:
    """RF-17: «Contour Options...» of OGR-GUI for what is drawn; accepted, its settings for every wedge."""

    from PySide6.QtCore import Qt

    from ogr_ui.contours import ContourField
    from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog

    key = host.view_state.contour
    if key == "none":
        return
    data = contour_data(host, host.scene())
    values, areas = every_value(data["faces"])
    settings = settings_of(host, values, areas)
    if host.view_state.central and len(values):
        # the dialog fits its automatic range to the values it is given: those of the legend drawn (decision 67)
        values = np.clip(values, *central_range(values, areas))
    values = [float(v) for v in values]
    dialog = ContourOptionsDialog(settings, (ContourField(key, _label(key), fit_percentile=1.0),), values, (), host)
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    dialog.accepted.connect(lambda: _take(host, key, dialog.settings))
    host.contour_dialog = dialog
    dialog.open()


def _take(host, key: str, settings) -> None:
    host.view_state.settings[key] = settings
    host.refresh()
