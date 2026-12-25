# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-3 (rule 2) and RF-33: every visible text through ``tr()`` with its Spanish, no key
left over, and the language and the theme changed without restarting.

The census of texts outside ``tr()`` and the keys handed to it are OGR-GUI's (``ogr_ui.testing.
texts``), the same rules in every program of the suite. The keys that do not appear as a literal
in a ``tr()`` call are read from where they are declared: the catalogue of the core, the table of
actions and menus, the unit systems of OGR-CoreBlock 012 and the names of the steps."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtWidgets import QApplication

from ogr_ui import themes
from ogr_ui.i18n import current_language, package_translations
from ogr_ui.testing import texts

import ogr_infrablock
from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.boundaries import STEPS as BOUNDARY_STEPS
from ogr_infrablock.api.ops.boundaries import SURFACE_NAMES
from ogr_infrablock.api.ops.excavation import STEPS as EXCAVATION_STEPS
from ogr_infrablock.api.ops.joints import STEPS as JOINT_STEPS
from ogr_infrablock.api.ops.section import STEPS as SECTION_STEPS
from ogr_infrablock.api.ops.scaling import STEPS as SCALING_STEPS
from ogr_infrablock.api.ops.settings import STEP
from ogr_infrablock.api.ops.stress import STEP as STRESS_STEP
from ogr_infrablock.api.ops.support import ITEM_NAMES as SUPPORT_ITEMS
from ogr_infrablock.api.ops.support import STEPS as SUPPORT_STEPS
from ogr_infrablock.api.ops.water import STEP as WATER_STEP
from ogr_infrablock.api.ops.wedges import COLUMNS, FAILURE_MODES, WORDS
from ogr_infrablock.core.excavation.naming import NAMES as WEDGE_NAMES
from ogr_infrablock.core.messages import MESSAGES, TYPE_NAMES
from ogr_infrablock.core.project.compute import ANALYSES
from ogr_infrablock.core.joints.model import CONTINUITY_TEXTS
from ogr_infrablock.core.wedges.filters import MODE_TEXTS as FILTER_MODES
from ogr_infrablock.core.views.model import KIND_NAMES
from ogr_infrablock.api.ops.views import STEPS as VIEWS_STEPS
from ogr_infrablock.gui.view3d_pages import WEDGE_VISIBILITY_TEXTS
from ogr_infrablock.gui.view_panel import CONTOUR_TEXTS
from ogr_infrablock.gui.views_window import SUBMENU_TITLES
from ogr_infrablock.gui.annotations import PROMPTS as ANNOTATION_PROMPTS
from ogr_infrablock.gui.annotation_dialogs import LINE_TEXTS
from ogr_infrablock.gui.view_panel import FAILURE_TEXTS as PANEL_FAILURES
from ogr_infrablock.gui.continuity_page import NOTES as CONTINUITY_NOTES
from ogr_infrablock.gui.scale_dialog import BLOCK_ROWS, GROUP_TITLES
from ogr_infrablock.gui.wedge_fields import SCALED_BY_TEXTS
from ogr_infrablock.gui.wedges_panel import SHORT_TEXTS as PANEL_HEADERS
from ogr_infrablock.core.stress.model import TYPE_TEXTS as STRESS_TYPES
from ogr_infrablock.core.water.model import TYPE_TEXTS as WATER_TYPES
from ogr_infrablock.core.water.pressure import MODE_TERMS, SURFACE_TERMS
from ogr_infrablock.gui.actions import ACTIONS, MENUS
from ogr_infrablock.gui.combination_analyzer import FILTER_TEXTS, SORT_TEXTS, WORST_TEXTS
from ogr_infrablock.gui.dxf_dialog import TARGET_TEXTS
from ogr_infrablock.gui.water_grid_dialog import KIND_TEXTS as GRID_KINDS
from ogr_infrablock.gui.water_grid_dialog import METHOD_TEXTS
from ogr_infrablock.gui.bolt_info import COLUMNS as BOLT_COLUMNS
from ogr_infrablock.gui.bolt_info import FAILURE_TEXTS, SOURCE_TEXTS
from ogr_infrablock.gui.support_window import ITEM_TEXTS
from ogr_infrablock.gui.support_dialogs import END_ORIENTATION_TEXTS, END_TEXTS, ORIENTATION_TEXTS, SHAFT_END_TEXTS
from ogr_infrablock.gui.wedge_fields import (CUT_TEXTS, DESIGN_TEXTS, FIELDS, LIMITED_TEXTS, OPEN_TEXTS, POSITION_TEXTS,
                                             STRESS_TEXTS, SUPPORT_TEXTS)
from ogr_infrablock.gui.import_joints import KIND_TEXTS
from ogr_infrablock.gui.input_data import DIRECTION_TEXTS
from ogr_infrablock.gui.section_commands import LETTER_WORDS
from ogr_infrablock.gui.app import apply_saved_look, preferences
from ogr_infrablock.gui.project_settings import MODE_TEXTS, PAGES
from ogr_infrablock.i18n import install, spanish

from pathlib import Path

PACKAGE = Path(ogr_infrablock.__file__).resolve().parent

#: texts outside ``tr()`` that are not words of the interface, with the reason
_PATH = "the path of a field in the file: its keys are the file's, the same in every language"
_SELF_TEST = "the report of the self-test (spec 016, RF-15): a JSON file for whoever builds a version, not the window"
EXCEPTIONS: dict[tuple[str, str], str] = {
    ("gui/selftest.py", "V = {} m³, falling; FS = {}, sliding on one joint"): _SELF_TEST,
    ("gui/selftest.py", "{} samples in {} processes, the same as in one"): _SELF_TEST,
    ("gui/selftest.py", "{}, {} bytes"): _SELF_TEST,
    ("gui/selftest.py", "{} files"): _SELF_TEST,
    ("gui/selftest.py", "{}, 3D view loaded, not drawn: no OpenGL 3.2 here ({})"): _SELF_TEST,
    ("gui/selftest.py", "{}, 3D view {}x{}"): _SELF_TEST,
    ("gui/selftest.py", "PDF, {} bytes"): _SELF_TEST,
    ("api/workspace.py", "p{}"): "the id of an open project in the API («p1»), not shown as a word",
    ("core/project/fileformat.py", "written_by.{}"): _PATH,
    ("core/project/fileformat.py", "model.{}"): _PATH,
    ("core/project/fileformat.py", "results.{}"): _PATH,
    ("core/project/fileformat.py", "{}.data"): _PATH,
    ("core/project/model.py", "defaults.{}"): _PATH,
    ("gui/support_dialogs.py", "shotcrete{}"): "the key of a new shotcrete property, never shown",
    ("api/report/fields.py", "{}s"): "the number of a scaled wedge with its «s» (spec 010, RF-8: «8s»), a mark, "
                                    "not a word",
    ("api/ops/support.py", "bolt_properties[{}]"): _PATH,
    ("api/ops/support.py", "shotcrete_properties[{}]"): _PATH,
    ("api/ops/support.py", "items[{}][0]"): _PATH,
    ("api/ops/support.py", "items[{}][1]"): _PATH,
    ("core/project/sections.py", "{}.analyses"): _PATH,
    ("core/project/sections.py", "{}.analyses.{}"): _PATH,
    ("core/section/model.py", "{}.vertices"): _PATH,
    ("core/section/coordinates.py", "X ({}),Y ({})"): "the header of a text file of coordinates: a file format, "
                                                       "the same in every language",
    ("gui/app_icon.py", "ogr-infrablock-{}.png"): "the name of a file of the icon (spec 001, decision 73)",
    ("gui/main_window.py", "do_{}"): "the name of the method an action calls",
    ("gui/coordinate_table.py", "X ({})"): "the letter of an axis and the symbol of its unit, the same in every language",
    ("gui/coordinate_table.py", "Y ({})"): "the letter of an axis and the symbol of its unit, the same in every language",
    ("gui/joints_tab.py", "J{}"): "the name of a joint by its number (J1), the same in every language (spec 004, RF-5)",
    ("core/project/properties.py", "J{}"): "the name of a joint by its number (J1), the same in every language (spec "
                                           "004, RF-5)",
    ("api/ops/wedges.py", "J{}"): "the name of a joint by its number (J1), the same in every language (spec 004, RF-5)",
    ("gui/combination_analyzer.py", "J{}"): "the name of a joint by its number (J1), the same in every language "
                                            "(spec 004, RF-5)",
    ("gui/combination_analyzer.py", "j{}"): "the key of a joint in the stereonet, never shown",
    ("api/report/fields.py", "J{} {}"): "a joint by its number and its orientation (J1 45/180), the same in every "
                                       "language (spec 004, RF-5)",
    ("api/report/fields.py", "{} — J{}"): "a datum already translated and the number of a joint (spec 004, RF-5)",
    ("api/report/fields.py", "J{}"): "the name of a joint by its number (J1) in the joints where the angle of "
                                     "Barton-Bandis was limited, the same in every language (spec 005, decision 12)",
    ("gui/joints_tab.py", "j{}"): "the key of a joint in the stereonet, never shown",
    ("gui/joints_window.py", '<span style="color:{}">&#9632;</span> J{}: {}'):
        "a square of the colour of a joint, its name by its number (J1) and its orientation: the same in every "
        "language (spec 004, RF-34)",
    ("gui/view3d_pages.py", "w{}"): "the key of a wedge in the 3D view, never shown",
    ("gui/view3d_pages.py", "spothead{}"): "the key of the handle of the head of a spot bolt in the 3D view, never shown",
    ("gui/view3d_pages.py", "spotend{}"): "the key of the handle of the end of a spot bolt in the 3D view, never shown",
    ("gui/view3d_pages.py", "shotcrete{}"): "the key of a surface of shotcrete in the 3D view, never shown (R01-08)",
    ("gui/view3d_pages.py", "diagram{}"): "the key of a layer of force diagrams in the 3D view, never shown (R01-08)",
    ("gui/view3d_pages.py", "cross{}"): "the key of a layer of intersections in the 3D view, never shown (R01-08)",
    ("gui/view_panel.py", '<span style="color:{}">&#9632;</span>&nbsp;{}'):
        "a square of the colour of a mode of failure and its name already translated (spec 011, decision 60)",
    ("gui/export.py", "PNG"): "the name of a format of image, the same in every language",
    ("gui/export.py", "SVG"): "the name of a format of drawing, the same in every language",
    ("gui/stereonet_page.py", "j{}"): "the key of a joint in the stereonet, never shown",
    ("gui/stereonet_page.py", "J{}"): "the name of a joint by its number (J1), the same in every language (spec 004, RF-5)",
    ("gui/view3d_pages.py", "bolts{}"): "the key of the bolts of a wedge in the 3D view, never shown",
    ("gui/view3d_pages.py", "c{}"): "the key of the contours of a wedge in the 3D view, never shown",
    ("gui/view3d_pages.py", "edges{}"): "the key of the edges of a wedge with contours in the 3D view, never shown "
                                         "(R01-28)",
    ("gui/contours.py", "c{}"): "the key of the contours of a wedge in the 3D view, never shown",
    ("gui/contours.py", "f{}"): "the key of the field of the contours of a wedge in the 3D view, never shown",
    # spec 014
    # spec 015: the paths of the data a spreadsheet varies, the parts of a spreadsheet read and the names of the files
    # a run writes (English, as the reference program's «Results.xlsx»: a script finds them by name)
    **{("core/automation/variables.py", text): _PATH for text in (
        "excavation.seismic.{}", "excavation.seismic.{}[{}]", "joints.joints[{}].{}",
        "joints.properties[{}].parameters.{}[{}]", "joints.properties[{}].waviness", "joints.properties[{}].water.{}",
        "joints.properties[{}].continuity.value", "stress.{}.{}", "scaling.all.{}.value", "scaling.all.{}[{}].value",
        "support.bolt_properties[{}].parameters.{}[{}]", "support.shotcrete_properties[{}].{}",
        "support.patterns[{}].{}", "support.end_patterns[{}].{}", "support.pressures[{}].magnitude")},
    **{("core/report/xlsx_read.py", text): "a name of the XML of a spreadsheet, a file format" for text in (
        "{}t", "{}row", "{}c", "{}v", "{}is", "{}si", "{}Relationship", "{}sheet", "xl/worksheets/sheet{}.xml",
        "{}id", "Sheet{}")},
    **{("api/ops/automation.py", text): "the name of a file a run writes, the same in every language" for text in (
        "{}{} [{}].ogrib",)},
    ("api/ops/batch.py", "{}.xlsx"): "the name of the workbook of a project, its own name",
    ("client.py", "{}{}\n\n{}\n\nKind: {}"): "the help of the Python client: in English, as the docstrings of the API",
    ("client.py", "\nExample: {}({})"): "the help of the Python client: in English, as the docstrings of the API",
    ("api/ops/exports.py", "OGR InfraBlock {}"): "the name of the program and its version, a proper name",
    ("api/report/content.py", "OGR InfraBlock {}"): "the name of the program and its version, a proper name",
    ("api/report/content.py", "J{}"): "the name of a joint by its number (J1), the same in every language (spec 004, "
                                      "RF-5)",
    ("api/report/content.py", " J{}"): "the name of a joint by its number (J1) after a datum already translated",
    ("core/report/model.py", "{}.headings"): _PATH,
    ("core/report/model.py", "{}.fields"): _PATH,
    ("core/report/model.py", "{}.images"): _PATH,
    ("core/report/xlsx.py", ' s="{}"'): "an attribute of the XML of a spreadsheet, a file format",
    ("core/report/xlsx.py", "xl/worksheets/sheet{}.xml"): "the name of a part of a spreadsheet, a file format",
    ("core/views/dxf3d.py", "WEDGE_{}_{}"): "the name of a layer of a DXF, fixed ASCII (spec 014, decision 21)",
    ("core/views/dxf3d.py", "BOLTS_{}"): "the name of a layer of a DXF, fixed ASCII (spec 014, decision 21)",
    ("gui/report_window.py", "ogr-infrablock-report-{}-{}.html"): "the name of a temporary file, never shown",
}
#: Spanish entries equal to their English key, with the reason
IDENTICAL = {
    "{quantity}: {unit}": "only fields and a colon",
    "{name} ({shortcut})": "only fields and brackets (spec 001, decision 65: the tip of a button of the bar)",
    "Circular": "the same word in Spanish (a template of section, spec 002)",
    "X: {x}   Y: {y} {unit}": "the coordinates of the cursor: letters of the axes and fields",
    "{path}: {reason}": "only fields and a colon (spec 002: a section in a file refused by its path)",
    "{name}[*] — OGR InfraBlock": "the name of the program is a proper name",
    "General": "the same word in Spanish (the first tab of «Input Data», spec 003)",
    "Chugh": "a proper name: the method of interpolation of Chugh (1981) (spec 007)",
    "FS": "the factor of safety, written FS in Spanish too (spec 011)",
    "{width} × {height} px": "the size of an image: fields and the symbol of the pixel (spec 011)",
    "{project} — {view}": "the title of a window of views: only fields (spec 011)",
    "Sigma 1": "the name of a stress, the same in Spanish (spec 011)",
    "Sigma 3": "the name of a stress, the same in Spanish (spec 011)",
    "Sigma 2": "the name of a stress, the same in Spanish (spec 012)",
    "JRC": "the joint roughness coefficient, JRC in Spanish too (spec 012)",
    "{datum} ({property})": "a datum and the name of its property: only fields (spec 012)",
    "{kind}: {datum} — {place}": "the title of a chart: only fields (spec 012)",
    "JCS": "the joint compressive strength, JCS in Spanish too (spec 012)",
    "Sigma X": "the name of a stress, the same in Spanish (spec 011)",
    "Sigma Y": "the name of a stress, the same in Spanish (spec 011)",
    "Tau XY": "the name of a stress, the same in Spanish (spec 011)",
    "Variables": "the same word in Spanish (a tab of the data of the user, spec 013)",
    # spec 014: proper names and words that are the same, as OGR-CoreBlock's editors write them
    "Variable": "the same word in Spanish (a column of the random variables, spec 014)",
    "No": "the same word in Spanish (spec 014)",
    "{view} — {reason}": "only fields (spec 014)",
    "Mohr-Coulomb": "a proper name: the criterion of Mohr and Coulomb (spec 014, as OGR-CoreBlock)",
    "Barton-Bandis": "a proper name: the criterion of Barton and Bandis (spec 014, as OGR-CoreBlock)",
    "Fisher": "a proper name: the distribution of Fisher (spec 014, as OGR-CoreBlock)",
    "Normal": "the same word in Spanish (a distribution, spec 014)",
    "Triangular": "the same word in Spanish (a distribution, spec 014)",
    "Beta": "the same word in Spanish (a distribution, spec 014)",
    "Lognormal": "the same word in Spanish (a distribution, spec 014)",
    "Gamma": "the same word in Spanish (a distribution, spec 014)",
    "Swellex": "a proper name: a type of bolt (spec 014, as OGR-CoreBlock)",
    "Split Set": "a proper name: a type of bolt (spec 014)",
}


def declared_keys(messages=MESSAGES) -> set[str]:
    """Every key the program hands to ``tr()``: the literals of its calls and what it declares in
    tables (the catalogue, the actions, the menus, the unit systems, the steps, the pages)."""

    keys = set(texts.wrapped_keys(PACKAGE))
    keys |= set(messages.values()) | set(TYPE_NAMES.values())
    keys |= {spec.text for spec in ACTIONS} | {spec.tip for spec in ACTIONS if spec.tip}
    keys |= {title for _, title in MENUS}
    keys |= {unit_systems.label(key) for key in unit_systems.UNIT_KEYS} | set(unit_systems.LISTED.values())
    keys |= {STEP} | {page.title for page in PAGES}
    keys |= set(SECTION_STEPS.values()) | set(LETTER_WORDS.values())
    keys |= set(WEDGE_NAMES) | set(EXCAVATION_STEPS.values()) | set(DIRECTION_TEXTS.values())
    keys |= set(MODE_TEXTS.values()) | set(JOINT_STEPS.values()) | set(KIND_TEXTS.values())
    keys |= {analysis.name for analysis in ANALYSES.values()}
    keys |= {header for _, header, _ in COLUMNS} | set(FAILURE_MODES.values()) | set(WORDS)
    keys |= {item.text for item in FIELDS} | {item.tip for item in FIELDS if item.tip}
    keys |= set(SORT_TEXTS.values()) | set(FILTER_TEXTS.values())
    keys |= set(WORST_TEXTS.values())
    keys |= set(BOUNDARY_STEPS.values()) | set(SURFACE_NAMES.values()) | set(TARGET_TEXTS.values())
    keys |= set(CUT_TEXTS.values())
    # spec 007: the types of water pressure and the words of its messages
    keys |= set(WATER_TYPES.values()) | set(MODE_TERMS.values()) | set(SURFACE_TERMS.values()) | {WATER_STEP}
    keys |= set(GRID_KINDS.values()) | set(METHOD_TEXTS.values())
    # spec 008: the types of field stress
    keys |= set(STRESS_TYPES.values()) | {STRESS_STEP} | set(STRESS_TEXTS.values())
    keys |= set(OPEN_TEXTS.values())  # decision 31 (R01-38)
    keys |= set(DESIGN_TEXTS.values())  # spec 005, decision 27 (R01-24)
    # spec 009: the steps of the support and the names of its items
    keys |= set(SUPPORT_STEPS.values()) | set(SUPPORT_ITEMS.values())
    keys |= set(ORIENTATION_TEXTS.values()) | set(END_ORIENTATION_TEXTS.values()) | set(END_TEXTS.values())
    keys |= set(SHAFT_END_TEXTS.values()) | {text for _, text, _ in BOLT_COLUMNS} | set(FAILURE_TEXTS.values())
    keys |= set(SOURCE_TEXTS.values()) | set(SUPPORT_TEXTS.values()) | set(LIMITED_TEXTS.values())
    keys |= set(POSITION_TEXTS.values())  # R01-06 (spec 005, decision 20)
    keys |= {text for pair in ITEM_TEXTS.values() for text in pair}  # spec 009, decision 34 (R01-08)
    # spec 010: the continuities of a joint and the modes of the filter
    # spec 001, RF-38 (R01-34): the properties of another project
    from ogr_infrablock.api.ops.properties import STEP as PROPERTIES_STEP
    from ogr_infrablock.gui.import_properties import KIND_TEXTS as PROPERTY_KINDS

    keys |= {PROPERTIES_STEP} | set(PROPERTY_KINDS.values())
    keys |= set(CONTINUITY_TEXTS.values()) | set(FILTER_MODES.values()) | set(SCALING_STEPS.values())
    keys |= set(CONTINUITY_NOTES.values()) | {text for _, text, _ in BLOCK_ROWS} | set(GROUP_TITLES.values())
    keys |= set(SCALED_BY_TEXTS.values())
    keys |= set(PANEL_HEADERS.values())  # spec 005, decision 18
    # spec 011: the kinds of annotation
    keys |= set(KIND_NAMES.values()) | set(VIEWS_STEPS.values()) | set(WEDGE_VISIBILITY_TEXTS.values())
    keys |= set(PANEL_FAILURES.values()) | set(CONTOUR_TEXTS.values()) | set(SUBMENU_TITLES.values())
    from ogr_infrablock.gui.actions import VIEW_SUBMENUS

    keys |= set(VIEW_SUBMENUS.values())  # spec 001, decision 64 (R01-11): the submenus of «View»
    from ogr_infrablock.gui.support_window import DESIGNER_TOOLBAR_TITLES

    keys |= set(DESIGNER_TOOLBAR_TITLES.values())  # spec 009, decision 44 (R01-11): the bars of the designers
    keys |= set(ANNOTATION_PROMPTS.values()) | set(LINE_TEXTS.values())
    # spec 012: the probabilistic analysis
    from ogr_infrablock.api.ops.probabilistic import STEP as PROBABILISTIC_STEP
    from ogr_infrablock.core.probabilistic import variables as random
    from ogr_infrablock.gui import charts, probability_view, project_settings, statistics_dialog

    keys |= {PROBABILISTIC_STEP} | set(random.WHY_NOT) | set(random.COLUMN_TEMPLATES)
    keys |= set(random.PROPERTY_NAMES.values()) | set(random.BOLT_NAMES.values())
    keys |= set(random.SHOTCRETE_NAMES.values()) | set(random.STRESS_NAMES.values())
    keys |= set(random.CONTINUITY_NAMES.values())
    keys -= {"a", "b", "d", "{datum}"}  # symbols of the power curve, and only a field: the same in every language
    keys |= set(probability_view.DATUM_TEXTS.values()) | set(charts.RESULT_TEXTS.values())
    keys |= set(charts.KIND_TEXTS.values()) | set(charts.PLACE_TEXTS.values()) | set(charts.END_TEXTS.values())
    keys |= set(charts.VALUES_TEXTS.values()) | set(charts.OPTION_TEXTS.values())  # correction of 2026-12-12 (T28)
    keys |= set(project_settings.TYPE_TEXTS.values()) | set(project_settings.METHOD_TEXTS.values())
    keys |= set(statistics_dialog.TITLES.values()) | set(statistics_dialog.COLUMNS)
    # spec 013: the orientation of the tunnel
    from ogr_infrablock.api.ops import orientation as sweep_api
    from ogr_infrablock.core.orientation.data import DATA as SWEEP_DATA

    keys |= set(sweep_api.STEPS.values()) | set(sweep_api.LIST_COLUMNS) | {d.text for d in SWEEP_DATA}
    from ogr_infrablock.gui import orientation_dialogs as sweep_dialogs

    for table in (sweep_dialogs.AXIS_TEXTS, sweep_dialogs.WEDGE_TEXTS, sweep_dialogs.COMBINE_TEXTS,
                  sweep_dialogs.CRITICAL_TEXTS, sweep_dialogs.FUNCTION_TEXTS, sweep_dialogs.OPERATOR_TEXTS):
        keys |= set(table.values())
    # spec 014: the report (its words go through a translator called «tr»: the census reads them; its tables here)
    from ogr_infrablock.api.ops import report as report_api
    from ogr_infrablock.api.report import content

    keys |= {report_api.STEP}
    for table in (content.TITLES, content.UNUSED_TEXTS, content.MODEL_TEXTS, content.BOLT_TYPE_TEXTS,
                  content.EFFICIENCY_TEXTS, content.ORIENTATION_KIND_TEXTS, content.DISTRIBUTION_TEXTS,
                  content.SEISMIC_TEXTS, content.WATER_KIND_TEXTS, content.FAVOURABLE_TEXTS, content.STANDARD_TEXTS,
                  content.GROUP_TEXTS, content.FACTOR_TEXTS):
        keys |= set(table.values())
    keys |= {label for rows in content.PARAMETER_TEXTS.values() for label, _ in rows}
    keys |= {label for label, _ in content.BOLT_PARAMETER_TEXTS}
    # spec 015: the data a spreadsheet varies
    from ogr_infrablock.core.automation import variables as automation

    for table in (automation.PARAMETER_TEXTS, automation.REASONS, automation.GROUPS, automation.TEXTS):
        keys |= set(table.values())
    keys |= set(automation.SEISMIC_TEXTS)
    from ogr_infrablock.api.ops import automation as automation_api
    from ogr_infrablock.api.ops import batch

    keys |= set(automation_api.SHEET_TEXTS.values()) | {"internal units"}
    keys |= set(batch.STATES.values()) | set(batch.COLUMNS) | {"Batch Compute", "Stable"}
    # R01-28 (spec 015, decision 59; spec 001, decision 57): the names of what a run writes and of a new project's
    # properties, through a translator as variables
    from ogr_infrablock.api.ops import project as project_api

    keys |= {batch.SUMMARY_STEM, automation_api.RESULTS_NAME, automation_api.ERRORS_NAME}
    keys |= set(project_api.DEFAULT_NAMES)
    # spec 012, decision 45: why the group of processes lost a process or could not go on
    from ogr_infrablock.core.processes import REASON_TERMS

    keys |= set(REASON_TERMS.values())
    return keys


def _table() -> dict[str, str]:
    return {**package_translations("es"), **spanish()}


def test_no_visible_text_is_left_outside_tr():
    assert texts.counted(PACKAGE, EXCEPTIONS) == []
    assert texts.ghost_exceptions(PACKAGE, EXCEPTIONS) == []
    assert texts.field_census(PACKAGE) == {}


def test_every_key_has_its_spanish_and_none_is_left_over():
    keys = declared_keys()
    assert texts.missing_translations(keys, _table()) == []
    left_over = sorted(set(spanish()) - keys)
    assert left_over == [], left_over
    identical = texts.identical_translations(spanish(), IDENTICAL)
    assert identical == [], identical


def test_no_key_has_two_spanish_texts_in_two_dictionaries():
    # spec 002: «File» of a dialog once hid «File» of the menu bar; spec 014 (decision 37): three keys had two texts
    # and the dictionary read last won without a word, so every dictionary is in the check
    import importlib
    import pkgutil

    import ogr_infrablock.i18n as package

    seen: dict[str, tuple[str, str]] = {}
    clashes = []
    names = sorted(m.name for m in pkgutil.iter_modules(package.__path__) if m.name.startswith("es_"))
    assert len(names) >= 16, names
    for name in names:
        for key, value in importlib.import_module(f"ogr_infrablock.i18n.{name}").ES.items():
            if key in seen and seen[key][1] != value:
                clashes.append((key, seen[key][0], name))
            seen.setdefault(key, (name, value))
    assert clashes == [], clashes


def test_decision37_the_three_keys_say_what_the_owner_chose():
    # spec 014, decision 37 (2026-12-12): «no es ninguno de»; «círculo» in the command of the section and «un círculo»
    # for the annotation, by keys of their own; «Tipo de dato» in the probabilistic chart and the tunnel axis plot
    from ogr_infrablock.core.views.model import KIND_NAMES
    from ogr_infrablock.gui.section_commands import LETTER_WORDS

    es = spanish()
    assert es["{path}: «{found}» is not one of: {allowed}"] == "{path}: «{found}» no es ninguno de: {allowed}"
    assert es[LETTER_WORDS["i"]] == "círculo"
    assert es[KIND_NAMES["circle"]] == "un círculo"
    assert es["Data Type"] == "Tipo de dato"


def test_a_message_of_the_core_without_its_spanish_is_named():
    extra = {**MESSAGES, "test.new": "A message nobody translated: {what}"}
    assert texts.missing_translations(declared_keys(extra), _table()) == ["A message nobody translated: {what}"]


#: R01-28: the keys whose Spanish here is not OGR-CoreBlock's. This catalogue is registered after the core's and wins in
#: this program, also in the pieces of the core (its editors, its 3D view); each one with why
NOT_AS_THE_CORE = {
    # found by this test (R01-28, anomaly for the owner, rule 6): they change the text of a piece of the core here
    "Bottom": "the bottom of a shaft here; the face of the view cube of the core reads «Fondo» too",
    "CSV files (*.csv)": "«Ficheros» here, «Archivos» in the core",
    "Shotcrete properties": "«Propiedades de gunita» here, «… de la gunita» in the core",
    "Side view": "«De lado» here (the side elevation of a bolt), «Vista de perfil» in the core",
    "Stripping": "«Desgarro» here, untranslated in the core",
    "Tensile": "«Tracción» here, «Rotura a tracción» (the failure mode of a bolt) in the core",
}


def test_r01_28_a_key_of_the_core_has_its_spanish_here_or_says_why_not():
    from ogr_coreblock.ui.i18n import ES as CORE

    mine = spanish()
    differ = {k for k in set(mine) & set(CORE) if mine[k] != CORE[k]}
    assert differ == set(NOT_AS_THE_CORE), sorted(differ ^ set(NOT_AS_THE_CORE))
    # and it is what this program shows, in the core's pieces too
    from ogr_ui.i18n import set_language, tr

    install()
    set_language("es")
    try:
        assert tr("Cosine Tension/Shear") == "Coseno (tracción/corte)"
    finally:
        set_language("en")
    # the report of the API has no interface, so no catalogue of the core: these two stay in this one
    from ogr_infrablock.i18n import words

    assert [words("es")(f"{name} Tension/Shear") for name in ("Cosine", "Linear")] == [
        "Coseno (tracción/corte)", "Lineal (tracción/corte)"]


def test_installing_the_spanish_changes_no_key_of_ogr_gui():
    assert install() == []


# ------------------------------------------------------------ T24: language and theme live (RF-33)


def test_spanish_rebuilds_the_window_with_the_same_project_and_history():
    with program() as app:
        window = app.new_project()
        window.apply_settings({"units": "metric_mpa"})
        project_id, document = window.project_id, window.document
        app.change_language("es")
        qapp().processEvents()
        (new,) = app.windows()
        assert new is not window and new.project_id == project_id and new.document is document
        # spec 011 brings «Tools» (the annotations)
        # and spec 012 «Statistics»
        assert [a.text() for a in new.menuBar().actions()] == ["Archivo", "Editar", "Ver", "Análisis", "Geometría",
                                                               "Juntas", "Sostenimiento", "Estadística",
                                                               "Herramientas", "Ventana", "Ayuda"]
        assert new.actions_by_key["undo"].text() == "Deshacer: Ajustes del proyecto"
        assert new.document.history.steps() == ["Project settings"] and new.isWindowModified()
        assert new.calc_label.text() == "Listo"
        assert app.prefs.saved_language() == "es"


def _icon_lightness(action) -> int:
    """The mean lightness (0–255) of the opaque pixels of an action's icon."""

    image = action.icon().pixmap(32, 32).toImage()
    values = [image.pixelColor(x, y) for x in range(image.width()) for y in range(image.height())]
    opaque = [c.lightness() for c in values if c.alpha() > 128]
    assert opaque, "the icon has no opaque pixel"
    return sum(opaque) // len(opaque)


def test_the_icons_follow_a_theme_changed_live():
    # RF-33 and the reading in both themes: an icon made in the light theme is dark; after the dark
    # theme is applied with the window open it must turn light, as one made in the dark theme is.
    # Decision 51: OGR-GUI 0.2.4 remakes the icon of the command search itself, once back in the event loop
    with program() as app:
        window = app.new_project()
        find = window.actions_by_key["find_command"]
        assert _icon_lightness(find) < 128
        app.change_theme("dark")
        qapp().processEvents()
        assert _icon_lightness(find) > 128
        app.change_theme("light")
        qapp().processEvents()
        assert _icon_lightness(find) < 128
        assert not hasattr(window, "follow_theme")


def test_the_dark_theme_is_applied_without_rebuilding_and_both_are_remembered():
    with program() as app:
        window = app.new_project()
        app.change_theme("dark")
        assert app.windows() == [window] and themes.current_theme(qapp()) == "dark"
        app.change_language("es")
        prefs = preferences()
        assert prefs.saved_language() == "es" and prefs.saved_theme() == "dark"
        # the next session starts in Spanish and dark: what __main__ does before the first window
        app.change_language("en")
        themes.apply_theme(qapp(), "light")
        prefs.save_language("es")
        prefs.save_theme("dark")
        apply_saved_look(QApplication.instance(), prefs)
        assert current_language() == "es" and themes.current_theme(qapp()) == "dark"
        assert app.new_project().menuBar().actions()[0].text() == "Archivo"
    assert current_language() == "en" and themes.current_theme(qapp()) == "light"
