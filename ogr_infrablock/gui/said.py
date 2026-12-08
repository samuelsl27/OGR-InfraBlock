# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A message of the core in the language of the interface (spec 001, plan «El núcleo no escribe
textos»): the window translates the template with ``tr()``, and its fields that are terms."""

from __future__ import annotations

from ogr_ui.i18n import tr

from ogr_infrablock.core.messages import Said


def text_of(said: Said) -> str:
    """A message of the core in the language of the interface."""

    return said.render(tr)


def said_of(message: dict) -> Said:
    """A message the API gave as a dict (``Said.as_dict``) as a message again, to translate it, with the
    fields that are messages themselves (``said``) as messages too."""

    fields = dict(message.get("fields", {}))
    fields.update({key: said_of(value) for key, value in message.get("said", {}).items()})
    return Said(message["code"], fields)
