# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The MCP tools: one per operation of the API, made from the operation (spec 015, RF-6, RF-8 to RF-12; decision 13).

Each tool takes the signature of its operation — without the workspace and without what a call from outside cannot
give (``api.catalog.HIDDEN``: functions of the window) —, ``project_id`` optional while one project is open, the
types of its parameters (the SDK writes the schema from them) and a description: the docstring of the operation, a
line of units (RF-6) and its first example of the catalogue. A parameter has the description of the catalogue's
common ones or is named in the docstring (a test checks it). Written from the operations, the tools cannot drift from
the API, as hand-written ones can.

The calls go through ``api.bridge.Router``: to the window of the program when it is open, else to the server's own
projects (RF-9, RF-10). The long ones are jobs (RF-11). The messages are said in the language of the server (RF-7).
This module imports the SDK; the package does not.
"""

from __future__ import annotations

import inspect
import json
import logging
import math
import typing
from pathlib import Path
from typing import Annotated, Any, Literal, Optional

from mcp.server.mcpserver import Image, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from ogr_infrablock import __version__
from ogr_infrablock.api import catalog
from ogr_infrablock.api.bridge import Router
from ogr_infrablock.api.jobs import CANCELLED, DONE, Jobs
from ogr_infrablock.api.language import error_info, translate
from ogr_infrablock.api.ops import OPERATIONS
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.project.compute import CalculationCancelled
from ogr_infrablock.core.report.model import IMAGE_VIEWS
from ogr_infrablock.i18n import LANGUAGES, words
from ogr_infrablock.mcp_server.guide import GUIDE, INSTRUCTIONS, SOURCE_URL

log = logging.getLogger("ogr_infrablock.mcp")

#: RF-6: the line every description ends with
UNITS_LINE = "Values in internal units: kN, kPa, m, kN/m3, degrees."
#: decision 17: the views of spec 011 a picture can be made of
VIEWS = IMAGE_VIEWS
#: the open-ended operations (``**options``) and the name of their one parameter; report_generate's are the window's
OPEN_ENDED = {"display_set": "options", "probability_display_set": "options", "annotation_add": "fields",
              "annotation_edit": "fields"}
#: descriptions of the parameter of an open-ended operation
OPEN_ENDED_TEXTS = {"options": "The options named and their values, as views_get writes them.",
                    "fields": "The fields of the annotation (view, text, style, decimals, image, hidden), as views_get "
                              "writes them."}


def _json_safe(value: Any) -> Any:
    """Infinity as «inf» (an infinitely stable wedge), NaN as null: JSON has neither."""

    if isinstance(value, float):
        if math.isnan(value):
            return None
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        return value
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, bytes):
        return f"<{len(value)} bytes>"
    return value


def _clean(annotation: Any) -> Any:
    """A type a client can send: a path as a text."""

    if annotation is Path:
        return str
    origin = typing.get_origin(annotation)
    if origin in (typing.Union, getattr(__import__("types"), "UnionType", None)):
        args = tuple(dict.fromkeys(_clean(a) for a in typing.get_args(annotation)))
        if len(args) == 1:
            return args[0]
        result = args[0]
        for arg in args[1:]:
            result = result | arg
        return result
    return annotation


def _documented(name: str, parameter: str) -> str | None:
    """The description of a parameter: the catalogue's, or a pointer to the docstring that names it."""

    if parameter in catalog.PARAMETERS:
        return catalog.PARAMETERS[parameter]
    if f"``{parameter}``" in (OPERATIONS[name].__doc__ or ""):
        return f"«{parameter}»: see the description of the tool."
    return None


def tool_parameters(name: str) -> list[inspect.Parameter]:
    """The parameters of the tool of operation ``name``, with their types and descriptions (decision 13)."""

    operation = OPERATIONS[name]
    hints = typing.get_type_hints(operation)
    out = []
    for parameter in list(inspect.signature(operation).parameters.values())[1:]:
        if parameter.name in catalog.HIDDEN:
            continue
        if parameter.kind is inspect.Parameter.VAR_KEYWORD:
            key = OPEN_ENDED.get(name)
            if key is not None:
                annotation = Annotated[Optional[dict[str, Any]], Field(description=OPEN_ENDED_TEXTS[key])]
                out.append(inspect.Parameter(key, inspect.Parameter.KEYWORD_ONLY, default=None, annotation=annotation))
            continue
        hint = _clean(hints.get(parameter.name, Any))
        default = parameter.default
        if parameter.name == "project_id":
            hint, default = Optional[str], None
        description = _documented(name, parameter.name) or f"«{parameter.name}»."
        if default is inspect.Parameter.empty:
            annotation = Annotated[hint, Field(description=description)]
            out.append(inspect.Parameter(parameter.name, inspect.Parameter.KEYWORD_ONLY, annotation=annotation))
        else:
            if default is None:
                hint = Optional[hint]
            annotation = Annotated[hint, Field(description=description)]
            out.append(inspect.Parameter(parameter.name, inspect.Parameter.KEYWORD_ONLY,
                                         default=default if not isinstance(default, tuple) else list(default),
                                         annotation=annotation))
    return out


def tool_description(name: str) -> str:
    """RF-6, decision 13: the docstring of the operation, the line of units and its example."""

    text = inspect.cleandoc(OPERATIONS[name].__doc__ or name)
    example = catalog.first_example(name)
    parts = [text, UNITS_LINE]
    if example is not None:
        parts.append("Example: " + json.dumps(example, ensure_ascii=False))
    return "\n\n".join(parts)


class Server:
    """What the tools share: where the calls go, the jobs, the working folder and the language."""

    def __init__(self, router: Router, workdir: str | Path | None, language: str) -> None:
        self.router = router
        self.workdir = Path(workdir) if workdir else Path.cwd()
        self.language = language
        self.jobs = Jobs()

    @property
    def words(self):
        return words(self.language)

    def error(self, error: BaseException) -> ToolError:
        if isinstance(error, ProjectError):
            info = error_info(error, self.words)
            extra = "".join(f"; {k}: {info[k]}" for k in ("field", "value") if info[k] is not None)
            return ToolError(f"[{info['code']}] {info['message']}{extra}")
        log.exception("tool failed")
        said = say("api.internal", operation="tool", kind=type(error).__name__, detail=str(error))
        return ToolError(f"[api.internal] {said.render(self.words)}")

    def answer(self, result: Any) -> Any:
        return _json_safe(translate(result, self.words))

    def _path(self, value: Any) -> Any:
        if isinstance(value, str) and value and not Path(value).is_absolute():
            return str(self.workdir / value)
        if isinstance(value, list):
            return [self._path(v) for v in value]
        return value

    def arguments(self, name: str, given: dict) -> dict:
        arguments = {k: v for k, v in given.items() if v is not None}
        key = OPEN_ENDED.get(name)
        if key is not None:
            arguments.update(arguments.pop(key, None) or {})
        for parameter in catalog.PATHS:
            if parameter in arguments:
                arguments[parameter] = self._path(arguments[parameter])
        parameters = inspect.signature(OPERATIONS[name]).parameters
        if "project_id" in parameters and "project_id" not in arguments:
            projects = self.router.call("project_list")["projects"]
            if len(projects) != 1:
                raise ApiError(say("api.project_needed", count=len(projects)))
            arguments["project_id"] = projects[0]["project_id"]
        if "tr" in parameters and self.language != "en":
            arguments["tr"] = self.words
        return arguments

    def run(self, name: str, given: dict) -> Any:
        try:
            arguments = self.arguments(name, given)
            if name in catalog.LONG:
                return self.job(name, arguments)
            return self.answer(self.router.call(name, **arguments))
        except ToolError:
            raise
        except Exception as error:  # noqa: BLE001  (RF-3: every failure said)
            raise self.error(error) from None

    def job(self, name: str, arguments: dict) -> Any:
        """RF-11 (decision 16): a long operation in a job; its result when it ends within the wait."""

        window = self.router.target()
        parameters = inspect.signature(OPERATIONS[name]).parameters
        if window is not None:
            arguments = {k: v for k, v in arguments.items() if k != "tr"}  # the window writes in its own language

            def function(cancelled, progress):
                try:
                    return window.call(name, **arguments)
                except ProjectError as error:
                    if error.said.code == "compute.cancelled":  # the window's Cancel, or job_cancel
                        raise CalculationCancelled() from None
                    raise

            on_cancel = lambda: window.cancel(arguments.get("project_id"))  # noqa: E731
        else:
            def function(cancelled, progress):
                extra = {}
                if "cancelled" in parameters:
                    extra["cancelled"] = cancelled
                if "progress" in parameters:
                    extra["progress"] = progress
                return self.router.call(name, **arguments, **extra)

            on_cancel = None
        job = self.jobs.start(name, function, on_cancel)
        if self.jobs.wait(job):
            return self.job_answer(job)
        return self.answer(job.as_dict(self.words))

    def job_answer(self, job) -> Any:
        if job.state == DONE:
            return self.answer(job.result)
        if job.state == CANCELLED:
            return self.answer(job.as_dict(self.words))
        raise self.error(job.error)


def build_server(router: Router | None = None, workdir: str | Path | None = None, language: str = "en",
                 window: bool = True) -> MCPServer:
    """An ``MCPServer`` with a tool per operation of the API and those of the server, over ``router`` (by default:
    the window when it is open, else a workspace of its own that computes after each change)."""

    if language not in LANGUAGES:
        raise ValueError(f"no language «{language}»")
    router = router or Router(Workspace(auto_compute=True), window=window)
    state = Server(router, workdir, language)
    server = MCPServer("ogr-infrablock", title="OGR InfraBlock",
                       description="Stability of the wedges around underground excavations: perimeter and end wedges, "
                                   "support, water, seismic force, field stress, probabilistic analysis, tunnel "
                                   "orientation, report, batch calculation and automation.",
                       instructions=INSTRUCTIONS, version=__version__, website_url=SOURCE_URL)
    registered: list[str] = []

    def hints(name: str) -> ToolAnnotations:
        kind = catalog.KINDS.get(name, "edit")
        if kind == "read":
            return ToolAnnotations(readOnlyHint=True, idempotentHint=True)
        return ToolAnnotations(readOnlyHint=False, destructiveHint=name in catalog.DESTRUCTIVE)

    for name in OPERATIONS:
        parameters = tool_parameters(name)

        def make(_name=name):
            def function(**given):
                return state.run(_name, given)

            function.__name__ = _name
            function.__signature__ = inspect.Signature(parameters, return_annotation=Any)
            function.__annotations__ = {p.name: p.annotation for p in parameters} | {"return": Any}
            return function

        server.add_tool(make(), name=name, description=tool_description(name), annotations=hints(name),
                        structured_output=False)
        registered.append(name)

    def own(name: str, read_only: bool = True):
        def decorate(function):
            server.add_tool(function, name=name, description=inspect.cleandoc(function.__doc__ or name),
                            annotations=ToolAnnotations(readOnlyHint=read_only, idempotentHint=read_only),
                            structured_output=False)
            registered.append(name)
            return function

        return decorate

    @own("server_info")
    def server_info() -> Any:
        """RF-10: what this server is, where the calls go (the window of the program, with its process and version,
        or the server's own projects), its working folder and language, the units and the open projects. Call it
        first."""

        try:
            status = state.router.status()
            projects = state.router.call("project_list")["projects"]
        except Exception as error:  # noqa: BLE001
            raise state.error(error) from None
        return _json_safe({"server": "ogr-infrablock", "version": __version__, "calls_go_to": status["target"],
                           "window": status["window"], "workdir": str(state.workdir), "language": state.language,
                           "units": "kN, kPa, m, kN/m3, degrees", "open_projects": projects,
                           "tools": len(registered), "guide": "resource ogr-infrablock://guide",
                           "source_code": SOURCE_URL, "licence": "AGPL-3.0-or-later"})

    @own("language_set", read_only=False)
    def language_set(language: Annotated[Literal["en", "es"], Field(description="«en» English, «es» Spanish.")]
                     ) -> Any:
        """RF-7: the language of the messages from now on, and of the files batch_run, automation_run and the exports
        write; the keys and the values do not change."""

        state.language = language
        return {"language": language}

    @own("job_get")
    def job_get(job_id: Annotated[str, Field(description="The job, as a long call gave it («j1»).")]) -> Any:
        """RF-11: the state of a job (running, done, failed, cancelled), its progress (done of total; null when the
        window computes it) and, when it ended, its result or its error."""

        try:
            job = state.jobs.get(job_id)
        except ProjectError as error:
            raise state.error(error) from None
        if job.state == "failed":
            raise state.error(job.error)
        return state.answer(job.as_dict(state.words))

    @own("job_cancel", read_only=False)
    def job_cancel(job_id: Annotated[str, Field(description="The job to stop («j1»).")]) -> Any:
        """RF-11: stop a job (its calculation stops; the results it had stay as they were). A job that ended stays as
        it ended."""

        try:
            job = state.jobs.cancel(job_id)
        except ProjectError as error:
            raise state.error(error) from None
        state.jobs.wait(job, 10.0)
        return state.answer({k: v for k, v in job.as_dict(state.words).items() if k != "result"})

    @own("job_list")
    def job_list() -> Any:
        """RF-11: every job of this server with its state and progress."""

        return state.answer({"jobs": [{k: v for k, v in j.as_dict(state.words).items() if k not in ("result", "error")}
                                      for j in state.jobs.listing()]})

    @own("view_image")
    def view_image(view: Annotated[Literal[VIEWS], Field(description="The view (spec 011).")] = "wedges3d",
                   project_id: Annotated[Optional[str], Field(description=catalog.PARAMETERS["project_id"])] = None):
        """RF-12: a picture (PNG) of a view of a project as the window draws it: the section, the stereonet, the 3D
        wedges, the multi-perspective, the ends, front and perspective, the perimeter support, the end support, the
        tunnel axis plot or the probability view. Needs the window of the program open (the API does not draw)."""

        window = state.router.target()
        if window is None:
            raise state.error(ApiError(say("bridge.no_window")))
        try:
            arguments = {"view": view}
            if project_id is not None:
                arguments["project_id"] = project_id
            picture = window.call("view_image", **arguments)
        except Exception as error:  # noqa: BLE001
            raise state.error(error) from None
        return [Image(data=picture["png"], format="png"),
                json.dumps({"view": view, "project_id": picture.get("project_id"), "width": picture.get("width"),
                            "height": picture.get("height")})]

    @server.resource("ogr-infrablock://guide", name="guide", mime_type="text/markdown",
                     description="How to use OGR InfraBlock from an agent.")
    def guide() -> str:
        return GUIDE

    server.registered_tools = registered  # for server_info and the tests
    server.state = state
    return server
