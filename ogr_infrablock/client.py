# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""OGR InfraBlock from Python, without a window (spec 015, H3, RF-1, RF-7; decision 9).

A front, as the window and the MCP server: it calls the operations of the API (``api.ops``) on a workspace of its
own and gives their results and their errors in the language chosen (English or Spanish)::

    from ogr_infrablock.client import Api

    api = Api(language="es")
    p = api.project_open("tunnel.ogrib")["project_id"]
    api.excavation_set(p, trend=30.0)          # degrees; every value in internal units (kN, kPa, m, kN/m³)
    roof = api.wedge_get(p, number=8)["wedge"]
    api.project_save(p)

Each method is an operation of the API with the same name and arguments; the first argument, when given without its
name, is the project (``project_id``). ``help(name)`` gives what an operation does and an example. An error is raised
as :class:`ClientError` with its message in the language chosen and ``info`` (field, value and reason, RF-3).

The translation of a result and the error as field, value and reason are those of OGR-CoreBlock's automation (C-017),
with this program's catalogue (spec 015, decision 49).
"""

from __future__ import annotations

import inspect
from typing import Any

from ogr_coreblock.automation.calls import error_info, translate

from ogr_infrablock.api.catalog import CATALOG, KINDS
from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import CATALOGUE, ProjectError, say
from ogr_infrablock.i18n import words


class ClientError(ApiError):
    """An error of an operation, said in the language of the client; ``info``: code, message, field, value and
    reason (RF-3)."""

    def __init__(self, error: ProjectError, translate_text) -> None:
        super().__init__(error.said)
        self.info = error_info(error, translate_text)
        self.args = (self.info["message"],)

    def __str__(self) -> str:
        return self.info["message"]


class Api:
    """The operations of the API on a workspace of its own (``workspace``), in ``language`` («en» or «es»).
    ``auto_compute``: compute what is out of date after every change (as the window's «Autocompute»)."""

    def __init__(self, language: str = "en", auto_compute: bool = True) -> None:
        self._words = words(language)
        self.language = language
        self.workspace = Workspace(auto_compute=auto_compute)

    def call(self, name: str, *args: Any, **arguments: Any) -> dict:
        """The operation ``name``; a first argument without its name is the project."""

        if args:
            if len(args) > 1 or "project_id" in arguments or name not in OPERATIONS \
                    or "project_id" not in inspect.signature(OPERATIONS[name]).parameters:
                raise TypeError(f"{name} takes its arguments by name (only the project may go first)")
            arguments["project_id"] = args[0]
        try:
            return translate(call(self.workspace, name, **arguments), CATALOGUE, self._words)
        except ProjectError as error:
            raise ClientError(error, self._words) from None

    def operations(self) -> list[str]:
        return list(OPERATIONS)

    def help(self, name: str) -> str:
        """What operation ``name`` does, its arguments, its kind and an example."""

        if name not in OPERATIONS:
            raise ClientError(ApiError(say("api.unknown_operation", name=name)), self._words)
        operation = OPERATIONS[name]
        signature = str(inspect.signature(operation)).replace("(workspace: 'Workspace', ", "(").replace(
            "(workspace: 'Workspace')", "()")
        example = CATALOG.first_example(name)
        return (f"{name}{signature}\n\n{inspect.cleandoc(operation.__doc__ or '')}\n\nKind: {KINDS.get(name, '?')}"
                + (f"\nExample: {name}({', '.join(f'{k}={v!r}' for k, v in example.items())})" if example else ""))

    def __getattr__(self, name: str):
        if name.startswith("_") or name not in OPERATIONS:
            raise AttributeError(name)

        def operation(*args: Any, **arguments: Any) -> dict:
            return self.call(name, *args, **arguments)

        operation.__name__ = name
        operation.__doc__ = OPERATIONS[name].__doc__
        return operation

    def __dir__(self):
        return sorted(set(super().__dir__()) | set(OPERATIONS))

