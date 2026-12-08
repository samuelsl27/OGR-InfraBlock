# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The analysis «wedges» of the project (spec 005, RF-21; plan, «Un análisis registrado»): the perimeter and
end wedges of the combination, registered in the host of the calculation of spec 001, active by default and
quick (it runs at once after every change). Its result is :meth:`WedgeSet.data`, JSON in internal units,
kept with the project."""

from __future__ import annotations

from ogr_infrablock.core.project.compute import Analysis, register
from ogr_infrablock.core.wedges.compute import compute_wedges

KEY = "wedges"


def _compute(project, cancelled, progress) -> dict:
    return compute_wedges(project).data()


#: «Wedges» is a text of the interface (the window translates it)
WEDGES = Analysis(KEY, "Wedges", _compute)
register(WEDGES)
