# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, H3, RF-3, RF-7 (decisions 8, 9): OGR InfraBlock from Python, in English or in Spanish."""

from __future__ import annotations

from _reference import QUICK_START_SECTION
from ogr_coreblock.automation.calls import is_message, translate

from ogr_infrablock.client import Api, ClientError
from ogr_infrablock.core.messages import CATALOGUE
from ogr_infrablock.i18n import spanish, words


def _messages(value) -> list[dict]:
    if is_message(value, CATALOGUE):
        return [value]
    if isinstance(value, dict):
        return [m for v in value.values() for m in _messages(v)]
    if isinstance(value, list):
        return [m for v in value for m in _messages(v)]
    return []


def _quick_start(api: Api) -> str:
    p = api.project_new()["project_id"]
    api.section_set(p, vertices=[list(v) for v in QUICK_START_SECTION])
    api.input_data_set(p, excavation={"trend": 45.0},
                       joints={"joints": [{"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30, 150, 270)]})
    return p


def test_h3_a_project_is_opened_changed_computed_and_read_from_python():
    api = Api()
    p = _quick_start(api)
    assert api.excavation_get(p)["axis"] == {"trend": 45.0, "plunge": 0.0}
    roof = api.wedge_get(p, number=8)["wedge"]
    assert roof["name"] == "Roof" and roof["mode"] == "falling"
    assert api.call("history", p)["steps"] == ["Add section", "Input data"]
    assert "wedge_get" in dir(api) and "wedge_get" in api.operations()
    text = api.help("excavation_set")
    assert "trend" in text and "Kind: edit" in text and "Example: excavation_set(" in text
    try:
        api.excavation_set(p, 30.0)
    except TypeError:
        pass
    else:
        raise AssertionError("only the project may go without its name")
    try:
        api.no_such_operation
    except AttributeError:
        pass
    else:
        raise AssertionError("an operation that does not exist")


def test_rf7_rf3_the_errors_and_the_messages_in_spanish():
    english, castellano = Api(), Api(language="es")
    for api in (english, castellano):
        p = api.project_new()["project_id"]
        try:
            api.excavation_set(p, trend="north")
        except ClientError as error:
            info, said = error.info, str(error)
        else:
            raise AssertionError("no error")
        assert info["field"] == "excavation.trend" and info["code"] == "field.type"
        if api is english:
            assert said == "excavation.trend: expected a number, found a text"
        else:
            assert said == "excavation.trend: se esperaba un número y hay un texto", said
    # the messages inside a result: every one in Spanish, with its code and its fields as they were
    p = _quick_start(castellano)
    found = _messages(castellano.wedges_get(p))
    assert found, "the quick start leaves codes that form no wedge, with their reasons"
    table = spanish()
    for message in found:
        assert message["message"] != "" and message["code"]
    reasons = [w["reason"] for w in castellano.wedges_get(p)["wedges"]["not_formed"]]
    assert all(r["message"] == table[_template(r["code"])].format(**r["fields"]) for r in reasons), reasons
    # English is the API's own: nothing changes
    english_result = Api().call("project_new")
    assert translate(english_result, CATALOGUE, words("en")) == english_result


def _template(code: str) -> str:
    from ogr_infrablock.core.messages import MESSAGES

    return MESSAGES[code]
