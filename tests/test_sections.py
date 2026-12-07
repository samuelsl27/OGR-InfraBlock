# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-6, RF-9, RF-23, RF-24: the ``settings`` section and the catalogue of messages."""

from __future__ import annotations

from _fakes import END, PERIMETER, analyses

from ogr_infrablock.core.messages import MESSAGES, FieldError, Said, Term, say
from ogr_infrablock.core.project.model import default_project, user_defaults_of
from ogr_infrablock.core.project.sections import SECTIONS, SETTINGS, Settings, check_settings


def _error(fn, *args) -> FieldError:
    try:
        fn(*args)
    except FieldError as error:
        return error
    raise AssertionError("no error")


def test_settings_is_the_first_section_and_defaults_to_every_analysis_active():
    assert list(SECTIONS)[0] == "settings"
    with analyses(PERIMETER, END):
        assert dict(SETTINGS.default().analyses) == {"perimeter": True, "end": True}
    with analyses():
        assert dict(SETTINGS.default().analyses) == {}


def test_settings_read_back_what_they_write():
    with analyses(PERIMETER, END):
        value = Settings({"perimeter": False, "end": True})
        assert SETTINGS.read(SETTINGS.write(value), "model.settings") == value


def test_an_unknown_missing_or_wrong_field_is_named_by_its_path():
    with analyses(PERIMETER, END):
        unknown = _error(SETTINGS.read, {"analyses": {"perimeter": True, "end": True, "field_stress": True}}, "model.settings")
        assert unknown.path == "model.settings.analyses.field_stress" and unknown.said.code == "field.unknown"
        missing = _error(SETTINGS.read, {"analyses": {"perimeter": True}}, "model.settings")
        assert missing.path == "model.settings.analyses.end" and missing.said.code == "field.missing"
        wrong = _error(SETTINGS.read, {"analyses": {"perimeter": "yes", "end": True}}, "model.settings")
        assert wrong.path == "model.settings.analyses.perimeter" and wrong.said.code == "field.type"
        assert "expected true or false, found a text" in wrong.said.english


def test_all_analyses_unticked_is_refused():
    with analyses(PERIMETER, END):
        error = _error(SETTINGS.read, {"analyses": {"perimeter": False, "end": False}}, "model.settings")
        assert error.said.code == "settings.no_analysis" and error.path == "model.settings.analyses"
    with analyses():
        check_settings(Settings({}))  # with no analysis registered there is nothing to tick


def test_the_default_project_takes_the_users_settings_and_ignores_invalid_ones():
    with analyses(PERIMETER, END):
        project = default_project("metric_kpa")
        assert project.units == "metric_kpa" and list(project.sections) == list(SECTIONS)
        mine = user_defaults_of(project.with_units("imperial_psf").with_section(
            "settings", Settings({"perimeter": True, "end": False})))
        again = default_project("metric_kpa", mine)
        assert again.units == "imperial_psf" and dict(again.section("settings").analyses) == {"perimeter": True,
                                                                                            "end": False}
        broken = default_project("metric_kpa", {"settings": {"analyses": {"perimeter": False, "end": False}}})
        assert dict(broken.section("settings").analyses) == {"perimeter": True, "end": True}


def test_messages_are_english_templates_and_terms_are_translated():
    said = say("compute.failed", analysis=Term("Perimeter"), reason="empty")
    assert said.english == "Perimeter: the calculation failed: empty"
    spanish = {MESSAGES["compute.failed"]: "{analysis}: el cálculo ha fallado: {reason}", "Perimeter": "Perímetro"}
    assert said.render(lambda text: spanish.get(text, text)) == "Perímetro: el cálculo ha fallado: empty"
    assert isinstance(said, Said)
    try:
        say("no.such.code")
    except KeyError:
        pass
    else:
        raise AssertionError("an unknown code must fail")
