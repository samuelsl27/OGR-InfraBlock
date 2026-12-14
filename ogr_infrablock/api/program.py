# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""OGR InfraBlock as OGR-CoreBlock's automation sees it (spec 015, change of 2026-12-14; decision 46).

The automation shared by the programs of Block (OGR-CoreBlock C-017) takes a program as data: its name, its table of
operations, its messages, its catalogue, the exception of a cancelled calculation, the argument through which its
operations take a translator and its error of the API. The call by name, the jobs, the channel with the window, the
MCP server and its side in the window are the core's; this is what they are given. No Qt, no ``mcp``, no ``i18n``.
"""

from __future__ import annotations

from ogr_coreblock.automation.program import Program

from ogr_infrablock import __version__
from ogr_infrablock.api.catalog import CATALOG
from ogr_infrablock.api.ops import OPERATIONS
from ogr_infrablock.api.workspace import ApiError
from ogr_infrablock.core.messages import CATALOGUE
from ogr_infrablock.core.project.compute import CalculationCancelled

PROGRAM = Program(name="ogr-infrablock", title="OGR InfraBlock", version=__version__, operations=OPERATIONS,
                  messages=CATALOGUE, catalog=CATALOG, cancelled=(CalculationCancelled,), translator_argument="tr",
                  error=ApiError)
