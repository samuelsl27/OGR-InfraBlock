# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, RF-22 (decision 23; the messages of spec 001): a message that carries words of the interface (terms)
keeps them as terms on its way through the API (``Said.as_dict``) and back (``gui.said.said_of``), so the window
translates them."""

from __future__ import annotations

from ogr_infrablock.core.messages import Term, say
from ogr_infrablock.gui.said import said_of

SPANISH = {"The water pressure «{type}» of the joint property «{name}» is for {mode}: its joints have no water":
           "La presión de agua «{type}» de la propiedad de junta «{name}» es para {mode}: sus juntas no llevan agua",
           "Distance Above Roof End": "Distancia sobre el frente de techo", "a vertical shaft": "un pozo vertical",
           "{analysis}: the calculation failed: {reason}": "{analysis}: el cálculo falló: {reason}", "Wedges": "Cuñas"}


def _spanish(text: str) -> str:
    return SPANISH.get(text, text)


def test_rf22_the_terms_of_a_message_go_through_the_api_and_back_as_terms():
    said = say("water.mode", type=Term("Distance Above Roof End"), name="Joint Property 1", mode=Term("a vertical shaft"))
    written = said.as_dict()
    assert written["terms"] == ["type", "mode"]
    assert written["message"] == said.english  # the English of the API does not change
    again = said_of(written)
    assert again == said and all(isinstance(again.fields[k], Term) for k in ("type", "mode"))
    assert not isinstance(again.fields["name"], Term)  # what the user wrote is never translated
    assert again.render(_spanish) == ("La presión de agua «Distancia sobre el frente de techo» de la propiedad de "
                                      "junta «Joint Property 1» es para un pozo vertical: sus juntas no llevan agua")


def test_rf22_a_message_without_terms_has_no_key_and_a_nested_one_keeps_its_terms():
    plain = say("section.too_few", count=2).as_dict()
    assert "terms" not in plain and said_of(plain).english == say("section.too_few", count=2).english
    inner = say("compute.failed", analysis=Term("Wedges"), reason="boom")
    outer = say("import.row", line=3, reason=inner).as_dict()
    again = said_of(outer)
    assert isinstance(again.fields["reason"].fields["analysis"], Term)
    assert again.render(_spanish) == "Line 3: Cuñas: el cálculo falló: boom"


def test_rf22_a_message_written_before_the_change_still_reads_untranslated():
    old = {"code": "water.mode", "message": "…", "fields": {"type": "Distance Above Roof End", "name": "P",
                                                            "mode": "a vertical shaft"}}
    assert said_of(old).render(_spanish).endswith("es para a vertical shaft: sus juntas no llevan agua")
