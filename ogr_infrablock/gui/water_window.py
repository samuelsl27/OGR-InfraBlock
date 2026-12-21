# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the water (spec 007): «Analysis → Water Pressure Grid...», the points of the grid
in the view with their values when «View → Water Grid Values» is ticked, the pressure the grid gives in colour when
«View → Water Grid Pressure» is (RF-27; both preferences of the user), and why the actions of the grid are grey (B6).

The pressure is that of ``water_at`` (as a perimeter wedge takes it) at the centres of a raster of
:data:`RASTER` cells along the longer side of the rectangle of the points of the grid and the section, computed again
only when the grid, the section, the units or the language change; the colours in eight bands over its whole range,
in the unit of the project, with the legend of OGR-GUI.

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``boundaries_window``; it edits the project only
through the API. The type of water of each joint property is edited in «Input Data» (``gui.water_page``).
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.water import describe
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.water_grid_dialog import KIND_QUANTITY, WaterGridDialog

#: RF-27: the cells of the raster of the pressure along the longer side of its rectangle
RASTER = 160


class WaterWindow:
    """The water's part of the main window."""

    def _show_water(self) -> None:
        """RF-15: the points of the grid in the view, with their values written in the unit of their kind when the
        user wants them; the action of the grid grey with its reason in a shaft (B6)."""

        project = self.document.project
        grid = project.section("water").grid
        values = self.app.water_grid_values()
        labels = ()
        if values:
            quantity = KIND_QUANTITY[grid.kind]
            labels = tuple(unit_systems.write(v, quantity, project.units) for _, _, v in grid.points)
        self.view.set_water_grid(tuple((x, y) for x, y, _ in grid.points), labels)
        actions = self.actions_by_key
        if "water_grid" not in actions:
            return
        actions["water_grid_values"].setChecked(values)
        shaft = project.section("analysis").shaft
        gate(actions["water_grid"], not shaft,
             tr("In a vertical shaft the section is horizontal: the water is given by depth (Joint Properties)"))
        # RF-27: the pressure in colour, with a grid with points, in a tunnel
        pressure = self.app.water_grid_pressure()
        actions["water_grid_pressure"].setChecked(pressure)
        usable = not shaft and bool(grid.points)
        gate(actions["water_grid_pressure"], usable,
             tr("In a vertical shaft the water pressure grid is not used: the water is given by depth") if shaft else
             tr("The water pressure grid has no points: give them in Analysis → Water Pressure Grid..."))
        self.view.set_water_pressure(self._water_pressure_field() if pressure and usable else None)

    def _water_pressure_field(self) -> dict | None:
        """RF-27: what the view colours (``SectionView.set_water_pressure``), from ``water_at``; computed again only when
        what it depends on changes."""

        from ogr_ui.i18n import current_language

        project = self.document.project
        grid, section = project.section("water").grid, project.section("section").vertices
        key = (grid, tuple(map(tuple, section)), project.units, current_language())
        cached = getattr(self, "_water_pressure_cache", None)
        if cached is not None and cached[0] == key:
            return cached[1]
        every = np.array([(x, y) for x, y, _ in grid.points] + [tuple(v) for v in section], dtype=float)
        low, high = every.min(axis=0), every.max(axis=0)
        span = np.maximum(high - low, 1e-6)
        step = float(span.max()) / RASTER
        columns, rows = (max(2, int(np.ceil(v / step))) for v in span)
        xs = low[0] + (np.arange(columns) + 0.5) * span[0] / columns
        ys = high[1] - (np.arange(rows) + 0.5) * span[1] / rows  # the top row first
        X, Y = np.meshgrid(xs, ys)
        got = self.run("water_at", points=np.column_stack([X.ravel(), Y.ravel()]).tolist())
        if got is None:
            return None
        field = _coloured(np.array([np.nan if v is None else v for v in got["pressures"]], dtype=float), rows, columns,
                          (float(low[0]), float(low[1]), float(high[0]), float(high[1])), project.units)
        self._water_pressure_cache = (key, field)
        return field

    def do_water_grid(self) -> None:
        """RF-10: the dialog of the grid; accepted, its points, kind and method in one step."""

        grid = describe(self.document.project)["grid"]
        dialog = WaterGridDialog(self, grid, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_grid(dialog.values()))
        self.grid_dialog_water = dialog
        dialog.open()

    def _put_grid(self, values: dict) -> None:
        if self.run("water_grid_set", compute=False, **values) is not None:
            self.changed()

    def do_water_grid_values(self, on: bool) -> None:
        """RF-15: show or hide the values of the points of the grid in the view (a preference of the user)."""

        self.app.set_water_grid_values(bool(on))

    def do_water_grid_pressure(self, on: bool) -> None:
        """RF-27: colour the pressure of the grid in the view, or not (a preference of the user)."""

        self.app.set_water_grid_pressure(bool(on))


def _coloured(values: np.ndarray, rows: int, columns: int, box: tuple, units: str) -> dict:
    """RF-27: the pressures (kPa, NaN where nothing) of a raster as the view takes them: one colour per cell from eight
    bands over their whole range in the unit of the project, and the legend."""

    from ogr_coreblock.units import from_internal
    from ogr_ui.contours import ContourSettings

    system = unit_systems.system(units)
    quantity = unit_systems.quantity("stress")
    shown = np.asarray(from_internal(values, quantity, system), dtype=float)
    settings = ContourSettings.automatic("water")
    finite = shown[np.isfinite(shown)]
    settings.fit_to(finite.tolist() or [0.0], percentile=1.0)
    bands = settings.band_colours()
    n = len(bands)
    index = np.clip(((shown - settings.vmin) / settings.span * n).astype(float), 0, n - 1)
    colours = [["" if not np.isfinite(v) else bands[int(i)] for v, i in zip(row_values, row_index)]
               for row_values, row_index in zip(shown.reshape(rows, columns),
                                                np.nan_to_num(index).reshape(rows, columns))]
    title = f"{tr('Water pressure')} ({system.symbol(quantity)})"
    return {"box": box, "colours": colours, "vmin": settings.vmin, "vmax": settings.vmax,
            "colour": settings.colour_for, "bands": bands,
            "labels": [settings.band_label(i) for i in range(n + 1)], "title": title}
