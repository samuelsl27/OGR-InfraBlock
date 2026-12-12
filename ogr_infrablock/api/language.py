# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The messages of the API in the language asked, and its errors as field, value and reason (spec 015, RF-3, RF-7;
decisions 7 and 8).

The operations speak English: a message is its code, its English and its fields (``Said.as_dict``). Here a result
or an error is written again with a translator that is given (``words``: English text → text in the language), as
the exports of spec 014 take ``tr``; this layer does not import the dictionaries (spec 001, RF-4: ``i18n.words``
gives the translator to the fronts: the Python client and the MCP server).
"""

from __future__ import annotations

from typing import Any, Callable

from ogr_infrablock.core.messages import MESSAGES, ProjectError, said_of

Words = Callable[[str], str]


def same(text: str) -> str:
    return text


def is_message(value: Any) -> bool:
    """Whether ``value`` is a message as the API gives it (``Said.as_dict``)."""

    return (isinstance(value, dict) and isinstance(value.get("code"), str) and value["code"] in MESSAGES
            and isinstance(value.get("message"), str) and isinstance(value.get("fields"), dict))


def translate(value: Any, words: Words = same) -> Any:
    """``value`` (a result of an operation) with every message in it written with ``words``; the rest as it is."""

    if words is same:
        return value
    if is_message(value):
        written = dict(value)
        written["message"] = said_of(value).render(words)
        if "said" in value:
            written["said"] = {k: translate(v, words) for k, v in value["said"].items()}
        return written
    if isinstance(value, dict):
        return {k: translate(v, words) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [translate(v, words) for v in value]
    return value


def error_info(error: ProjectError, words: Words = same) -> dict:
    """RF-3: an error as ``{code, message, field, value, reason}``: ``field``, the path of the datum refused
    (``excavation.trend``) or the argument; ``value``, what was refused when the message names it; ``reason``, why,
    without the field in front; ``said``, the message as the API gives it."""

    said = error.said
    fields = said.fields
    field = getattr(error, "path", None) or fields.get("path") or fields.get("argument")
    value = fields.get("found")
    message = said.render(words)
    reason = message
    if field and reason.startswith(f"{field}: "):
        reason = reason[len(field) + 2:]
    return {"code": said.code, "message": message, "field": None if field is None else str(field),
            "value": None if value is None else str(value), "reason": reason, "said": said.as_dict()}
