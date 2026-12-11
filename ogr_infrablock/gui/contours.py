# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The contours on the joint faces of the wedges in 3D (spec 011, RF-17; decision 24; from spec 007, RF-15, and spec
008, RF-19, RF-20).

The values are those of the API: the stresses of spec 008 on the triangles of each joint face of a perimeter wedge
(``wedge_stress_get``: the field stress must be used) and the water pressure of spec 007 on the same triangles of any
wedge (``wedge_water_get``). The joint faces of each wedge with contours are a block of the 3D view of their own, with
no name, the direction of their wedge (they move with it) and one value per triangle; the wedge is drawn then without
its joint faces. One range for every wedge (the legend of OGR-CoreBlock shows the first): automatic over all the values
(the whole range: the extreme is what matters, as the stress at a wall) or the one fixed in «Contour Options...» of
OGR-GUI. The triangles are seen with the edges of the view («Show triangles»).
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


def settings_of(host, values):
    """The contour settings of what is drawn: those of «Contour Options...», or automatic over every value."""

    from ogr_ui.contours import ContourSettings

    key = host.view_state.contour
    settings = host.view_state.settings.get(key)
    if settings is None:
        settings = ContourSettings.automatic(key)
    else:
        settings = ContourSettings.from_dict(settings.to_dict())
    if settings.auto_range:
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
    every = np.concatenate([values for _triangles, values in faces.values()])
    settings = settings_of(host, every)
    units = host.document.project.units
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
        block = Block3D(f"c{number}", "", vertices, polygons, None, None, wedge.direction, tip)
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
    values = [float(v) for _t, vs in data["faces"].values() for v in vs]
    settings = settings_of(host, values)
    dialog = ContourOptionsDialog(settings, (ContourField(key, _label(key), fit_percentile=1.0),), values, (), host)
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    dialog.accepted.connect(lambda: _take(host, key, dialog.settings))
    host.contour_dialog = dialog
    dialog.open()


def _take(host, key: str, settings) -> None:
    host.view_state.settings[key] = settings
    host.refresh()
