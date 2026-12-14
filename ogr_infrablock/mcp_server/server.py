# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The MCP tools: one per operation of the API, made from the operation (spec 015, RF-6 to RF-12, RF-24, RF-25;
decisions 13, 47).

The server is OGR-CoreBlock's (C-017, ``ogr_coreblock.automation.mcp``), given this program
(``api.program.PROGRAM``) and what it says of itself (``mcp_server.guide.DESCRIPTION``): each tool takes the signature
of its operation, its description, its example and its hints from the catalogue; the calls go to the window of the
program when it is open, else to the server's own projects; the long ones are jobs; the paths are taken from the
working folder, and files are written only inside it (RF-24). Here are the program's own: the language of the
messages (RF-7) and the picture of a view (RF-12). This module imports the SDK; the package does not.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any, Literal, Optional

from mcp.server.mcpserver import Image, MCPServer
from ogr_coreblock.automation.bridge import Router
from ogr_coreblock.automation.mcp.server import build_server as build_core_server
from pydantic import Field

from ogr_infrablock.api import catalog
from ogr_infrablock.api.program import PROGRAM
from ogr_infrablock.api.workspace import ApiError
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.report.model import IMAGE_VIEWS
from ogr_infrablock.i18n import LANGUAGES, words
from ogr_infrablock.mcp_server.guide import DESCRIPTION, UNITS_LINE

__all__ = ["UNITS_LINE", "VIEWS", "build_server"]

#: decision 17: the views of spec 011 a picture can be made of
VIEWS = IMAGE_VIEWS


def _words(language: str):
    """The translator of the server in ``language``; none in English (RF-7)."""

    return None if language == "en" else words(language)


def build_server(router: Router | None = None, workdir: str | Path | None = None, language: str = "en",
                 window: bool = True) -> MCPServer:
    """An ``MCPServer`` with a tool per operation of the API and those of the server, over ``router`` (by default:
    the window when it is open and ``window`` is true, else a workspace of its own that computes after each
    change)."""

    if language not in LANGUAGES:
        raise ValueError(f"no language «{language}»")
    chosen = {"language": language}
    server = build_core_server(PROGRAM, DESCRIPTION, router=router, workdir=workdir, window=window,
                               words=_words(language), info=lambda: {"language": chosen["language"]})
    state = server.state

    @state.own("language_set", read_only=False)
    def language_set(language: Annotated[Literal["en", "es"], Field(description="«en» English, «es» Spanish.")]
                     ) -> Any:
        """RF-7: the language of the messages from now on, and of the files batch_run, automation_run and the exports
        write; the keys and the values do not change."""

        chosen["language"] = language
        state.words = _words(language)
        return {"language": language}

    @state.own("view_image")
    def view_image(view: Annotated[Literal[VIEWS], Field(description="The view (spec 011).")] = "wedges3d",
                   project_id: Annotated[Optional[str], Field(description=catalog.PARAMETERS["project_id"])] = None):
        """RF-12: a picture (PNG) of a view of a project as the window draws it: the section, the stereonet, the 3D
        wedges, the multi-perspective, the ends, front and perspective, the perimeter support, the end support, the
        tunnel axis plot or the probability view. Needs the window of the program open (the API does not draw)."""

        target = state.router.target()
        if target is None:
            raise state.error(ApiError(say("bridge.no_window")))
        try:
            arguments = {"view": view}
            if project_id is not None:
                arguments["project_id"] = project_id
            picture = target.call("view_image", **arguments)
        except Exception as error:  # noqa: BLE001
            raise state.error(error) from None
        return [Image(data=picture["png"], format="png"),
                json.dumps({"view": view, "project_id": picture.get("project_id"), "width": picture.get("width"),
                            "height": picture.get("height")})]

    return server
