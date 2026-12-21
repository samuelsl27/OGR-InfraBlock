# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: what the report says of a project (RF-2 to RF-6, RF-8; decisions 1 to 11, 25 to 27), without a window.

The headings are built by the API from its ``*_get`` operations and the result «wedges», with a translator that is
given (English by default, a test translator here to see every word go through it)."""

from __future__ import annotations

from _wedge_projects import quick_start

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.report import fields as written
from ogr_infrablock.core.project.compute import compute
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS, FIELDS, field


def _wedges(project):
    return compute(project)["wedges"].data["wedges"]


# ------------------------------------------------------------ T1: how a value is written


def test_a_number_without_its_unit_is_what_the_value_writes_less_the_unit():
    # decision 3: the CSV writes the number of the list, its unit goes to the header
    for units in unit_systems.UNIT_KEYS:
        for quantity in ("force", "stress", "length", "area", "volume", "angle"):
            text = unit_systems.write(1234.5678, quantity, units)
            number = unit_systems.number(1234.5678, quantity, units)
            symbol = unit_systems.symbol(quantity, units)
            assert text.replace(symbol, "").strip() == number, (units, quantity, text, number)
    assert unit_systems.number(float("nan"), "force", "metric_kpa") == "—"


def test_rf10_each_field_written_without_unit_and_its_header_with_it():
    wedges = {w["number"]: w for w in _wedges(quick_start()) if w["valid"]}
    roof = wedges[8]
    weight = field("weight")
    # spec 001, decision 54: five decimals in MN (the 1.0569913 MN of the reference)
    assert written.value_text(roof, weight, "metric_mpa") == "1.05699 MN"
    assert written.number_text(roof, weight, "metric_mpa") == "1.05699"
    assert written.header_text(weight, "metric_mpa") == "Wedge Weight (MN)"
    assert written.header_text(field("area"), "metric_kpa", 2) == "Joint Area — J2 (m²)"
    assert written.header_text(field("fs"), "metric_kpa") == "Factor of Safety"
    assert written.number_text(wedges[1], field("fs"), "metric_kpa") == "Stable"
    # words go through the translator given
    assert written.number_text(wedges[1], field("fs"), "metric_kpa", tr=lambda t: "<" + t + ">") == "<Stable>"
    assert set(DEFAULT_FIELDS) <= {f.key for f in FIELDS}


# ------------------------------------------------------------ helpers

from dataclasses import replace  # noqa: E402

from _reference import QUICK_START_SECTION, QUICK_START_WEDGES  # noqa: E402
from _wedge_projects import (  # noqa: E402
    ground_tutorial,
    probabilistic_tutorial,
    scaling_tutorial,
    stress_tutorial,
    with_boundaries,
)

from ogr_infrablock.api.ops import call  # noqa: E402
from ogr_infrablock.api.report.content import build_report  # noqa: E402
from ogr_infrablock.api.report.document import Grid, Note, Pairs, Text  # noqa: E402
from ogr_infrablock.api.workspace import Workspace  # noqa: E402
from ogr_infrablock.core.project.document import Document  # noqa: E402
from ogr_infrablock.core.report.model import HEADINGS, Summary  # noqa: E402


def _open(project):
    workspace = Workspace()
    return workspace, workspace.add(Document(project))


def _report(project, **options):
    workspace, pid = _open(project)
    return build_report(workspace, pid, **options)


def _pairs(heading) -> dict[str, str]:
    out = {}
    for block in heading.blocks:
        if isinstance(block, Pairs):
            out.update(dict(block.rows))
    return out


def _texts(heading) -> list[str]:
    return [b.text for b in heading.blocks if isinstance(b, (Text, Note))]


def _supported():
    """The quick-start tutorial with a pattern of bolts on the right wall, a layer of shotcrete, a pressure and the
    pressure of the ends (spec 009), through the API."""

    workspace, pid = _open(quick_start())
    call(workspace, "support_add", project_id=pid, kind="patterns",
         item={"length": 5.0, "start": [277.5, 306.0], "end": [277.5, 317.0]})
    call(workspace, "support_add", project_id=pid, kind="shotcrete_layers",
         item={"start": [264.5, 317.0], "end": [277.5, 317.0]})
    call(workspace, "support_add", project_id=pid, kind="pressures", item={"whole": True, "magnitude": 5.0})
    call(workspace, "end_support_set", project_id=pid, pressure={"applied": True, "magnitude": 20.0})
    return workspace, pid


# ------------------------------------------------------------ T5: summary, general data, seismic, section


def test_rf2_rf15_the_summary_says_who_what_and_with_what():
    project = quick_start().with_section("summary", Summary("Cavern 3", "S. S.", "UPCT", "2026-12-11", "Line one"))
    report = _report(project)
    assert report.title == "Analysis Information"
    summary = report.headings[0]
    assert summary.key == "summary" and summary.title == "Project Summary"
    rows = _pairs(summary)
    assert [rows[k] for k in ("Project Title", "Author", "Company", "Date", "Comments")] == [
        "Cavern 3", "S. S.", "UPCT", "2026-12-11", "Line one"]
    import ogr_coreblock

    import ogr_infrablock

    assert rows["Program"] == f"OGR InfraBlock {ogr_infrablock.__version__}"
    assert rows["OGR-CoreBlock"] == ogr_coreblock.__version__ and rows["File Name"] == "Not saved"
    assert rows["Units"] == "Metric, stress as kPa" and rows["Analysis Type"] == "Deterministic"
    assert rows["Analysis Mode"] == "Tunnel" and rows["Wedges Computed"] == "Perimeter and end wedges"
    assert rows["Joint Combination"] == "J1, J2, J3"
    # RF-3: what is not used is named; B5: the least FS and the largest pressure stand out with their wedge
    assert rows["Not used"] == ("seismic force, water, field stress, scaling and filters, bolts, shotcrete, support, "
                                "probabilistic analysis")
    strong = [b.text for b in summary.blocks if isinstance(b, Text) and b.strong]
    assert strong == ["Minimum factor of safety: 0.000 — Roof [8]",
                      "Maximum required support pressure: 31.82 kPa — Roof [8]"]
    # an empty summary takes the name «Untitled» and leaves out what is empty
    rows = _pairs(_report(quick_start()).headings[0])
    assert rows["Project Title"] == "Untitled" and "Author" not in rows


def test_rf2_rf8_the_general_data_and_the_seismic_force_in_the_units_of_the_project():
    project = quick_start().with_units("metric_mpa")
    report = _report(project)
    general = _pairs(report.heading("general"))
    assert general["Tunnel Axis Trend"] == "45.00°" and general["Tunnel Axis Plunge"] == "0.00°"
    assert general["Design Factor of Safety"] == "1.000" and general["Design Standard"] == "No standard"
    assert general["Unit Weight of Rock"] == "0.02700 MN/m³" and general["Tunnel Length"] == "Not limited"
    assert general["Minimum Wedge Size"] == "Not used"
    assert report.heading("seismic") is None and "seismic" in report.unused
    workspace, pid = _open(quick_start())
    call(workspace, "excavation_set", project_id=pid, seismic={"on": True, "coefficient": 0.1})
    call(workspace, "settings_set", project_id=pid, design_standard="eurocode_7_da1_c1")
    report = build_report(workspace, pid)
    assert _pairs(report.heading("seismic")) == {"Seismic Coefficient": "0.100", "Direction": "Sliding direction"}
    assert "seismic" not in report.unused
    general = report.heading("general")
    assert _pairs(general)["Design Standard"] == "Eurocode 7, Design Approach 1, Combination 1"
    factors = next(b for b in general.blocks if isinstance(b, Grid))
    assert len(factors.rows) == 15 and factors.rows[0] == ("Permanent actions", "Unfavourable", "γG", "1.350")
    assert "With a design standard the design factor of safety is an over-design factor" in _texts(general)


def test_rf2_the_section_with_every_vertex_and_the_surfaces_and_planes():
    report = _report(quick_start())
    grid = next(b for b in report.heading("section").blocks if isinstance(b, Grid))
    assert grid.title == "Opening Section (17 vertices)" and len(grid.rows) == len(QUICK_START_SECTION)
    assert grid.rows[0] == ("1", "264.50 m", "303.00 m")
    from ogr_infrablock.core.section.boundaries import EndPlane

    project = with_boundaries(ground_tutorial(((25.0, 65.0), (70.0, 65.0))), near_end=EndPlane(True, 2.0))
    heading = _report(project).heading("section")
    titles = [b.title for b in heading.blocks if isinstance(b, (Grid, Pairs))]
    assert "Ground Surface" in titles and "Truncation Surface" not in titles
    assert _pairs(heading) == {"Near End Truncation Plane": "2.00 m"}


# ------------------------------------------------------------ T6: joints, properties, water, stress, scaling


def test_rf2_the_joints_the_combination_and_the_properties_they_use():
    report = _report(quick_start())
    joints = report.heading("joints")
    grid = next(b for b in joints.blocks if isinstance(b, Grid))
    assert grid.rows == (("J1", "60.00°", "30.00°", "60/030", "rough"), ("J2", "60.00°", "150.00°", "60/150", "smooth"),
                         ("J3", "60.00°", "270.00°", "60/270", "smooth"))
    assert "Joint combination: Joint 1: J1, Joint 2: J2, Joint 3: J3" in _texts(joints)
    blocks = report.heading("properties").blocks
    assert [b.title for b in blocks] == ["rough", "smooth"]
    assert dict(blocks[0].rows) == {"Shear Strength Model": "Mohr-Coulomb", "Cohesion": "10.00 kPa",
                                    "Friction Angle": "35.00°", "Tensile Strength": "0.00 kPa",
                                    "Waviness Angle": "0.00°", "Continuity": "Infinite", "Water Pressure": "No Water"}


def test_rf2_rf3_the_water_only_when_it_acts():
    workspace, pid = _open(quick_start())
    assert build_report(workspace, pid).heading("water") is None
    joints = call(workspace, "joints_get", project_id=pid)["joints"]
    properties = [dict(p) for p in joints["properties"]]
    properties[1]["water"] = {**properties[1]["water"], "type": "constant", "pressure": 15.0}
    call(workspace, "joints_set", project_id=pid, properties=properties)
    call(workspace, "water_grid_set", project_id=pid, points=[[270.0, 330.0, 25.0], [272.0, 331.0, 30.0]])
    report = build_report(workspace, pid)
    blocks = report.heading("water").blocks
    assert blocks[0].title == "smooth" and dict(blocks[0].rows) == {"Type": "Constant", "Pressure": "15.00 kPa"}
    assert blocks[1].title == "Water Pressure Grid (2 points)" and blocks[1].rows[1] == ("2", "272.00 m", "331.00 m",
                                                                                         "30.00 kPa")
    assert "water" not in report.unused


def test_rf2_the_field_stress_of_its_tutorial():
    report = _report(stress_tutorial())
    rows = _pairs(report.heading("stress"))
    assert rows["Type"] == "Constant" and rows["Sigma 1"] == "1000.00 kPa, 0.00°/90.00°"
    assert rows["Sigma 2"] == "850.00 kPa" and rows["Boundary Elements"] == "100"
    assert rows["Sample Points per Joint Face"] == "100" and rows["Poisson's Ratio"] == "0.250"


def test_rf2_rf3_the_limits_of_the_scaling_the_continuity_and_the_filters():
    assert _report(scaling_tutorial(0)).heading("scaling") is None
    heading = _report(scaling_tutorial(4)).heading("scaling")
    limits = next(b for b in heading.blocks if isinstance(b, Pairs) and b.title == "Limits for all wedges")
    assert dict(limits.rows) == {"Trace Length J1": "4.00 m", "Trace Length J2": "2.80 m", "Tunnel Length": "10.00 m"}
    continuity = next(b for b in heading.blocks if isinstance(b, Pairs) and b.title == "Joint continuity")
    assert dict(continuity.rows) == {"j1": "Persistence 5.00 m", "j3": "Trace Length 3.00 m"}
    assert "Some wedges have limits of their own: see «Scale Wedges...»" in _texts(heading)
    workspace, pid = _open(quick_start())
    call(workspace, "filter_set", project_id=pid, modes_on=True, modes={"falling": False}, codes_on=True,
         codes=[True, True, True, True, True, True, True, False])
    heading = build_report(workspace, pid).heading("scaling")
    assert "Failure modes left out: Falling" in _texts(heading) and "Joint codes left out: 111" in _texts(heading)


# ------------------------------------------------------------ T7: support


def test_rf2_rf3_the_properties_used_and_the_summary_of_the_support():
    report = _report(quick_start())
    assert {"bolts", "shotcrete", "support"} <= set(report.unused) and report.heading("support") is None
    workspace, pid = _supported()
    report = build_report(workspace, pid)
    bolts = report.heading("bolts").blocks
    assert [b.title for b in bolts] == ["Bolt Property 1"]
    assert dict(bolts[0].rows) == {"Bolt Type": "Mechanically Anchored", "Tensile Capacity": "100.00 kN",
                                   "Plate Capacity": "100.00 kN", "Anchor Capacity": "100.00 kN",
                                   "Bolt Orientation Efficiency": "Cosine Tension/Shear", "Shear Strength": "Not used"}
    shotcrete = report.heading("shotcrete").blocks
    assert dict(shotcrete[0].rows) == {"Thickness": "0.10 m", "Shear Strength": "1000.00 kPa",
                                       "Unit Weight": "26.00 kN/m³"}
    support = report.heading("support").blocks
    patterns = next(b for b in support if isinstance(b, Grid) and b.title == "Perimeter Bolt Patterns")
    assert patterns.rows[0][:5] == ("1", "Bolt Property 1", "5.00 m", "1.50 m", "2.50 m")
    assert patterns.rows[0][6:] == ("277.50 m, 306.00 m", "277.50 m, 317.00 m")
    pressure = next(b for b in support if isinstance(b, Grid) and b.title == "Perimeter Support Pressure")
    assert pressure.rows == (("1", "5.00 kPa", "Passive", "All the perimeter"),)
    pairs = _pairs(report.heading("support"))
    # as the reference program, a part with nothing says so
    assert pairs["Perimeter Spot Bolts"] == "No spot bolts on the perimeter"
    assert pairs["End Bolt Patterns"] == "No bolt patterns on the ends"
    assert pairs["End Support Pressure"] == "20.00 kPa, Passive"
    assert not {"bolts", "shotcrete", "support"} & set(report.unused)


# ------------------------------------------------------------ T8: the information of the wedges


def _table(report) -> Grid:
    return next(b for b in report.heading("wedges").blocks if isinstance(b, Grid))


def test_rf4_rnf_every_cell_of_the_table_is_the_text_the_list_of_wedges_gives():
    # decision 32: the Tutorial 01, every field, the same text as «Wedge Information» (spec 005) without its unit
    project = quick_start()
    wedges = [w for w in _wedges(project) if w["valid"]]
    report = _report(project, fields=[f.key for f in FIELDS])
    table = _table(report)
    assert table.header == ("", "Floor [1]", "Lower Right [3]", "Lower Left [6]", "Roof [8]", "Near End [9]",
                            "Far End [10]")
    assert [w["number"] for w in wedges] == sorted(QUICK_START_WEDGES)
    rows = {row[0]: row[1:] for row in table.rows}
    for label, item, joint in written.rows_of(FIELDS, (1, 2, 3)):
        key = f"{label} ({unit_systems.symbol(item.quantity, 'metric_kpa')})" if item.quantity else label
        symbol = unit_systems.symbol(item.quantity, "metric_kpa") if item.quantity else ""
        texts = [written.value_text(w, item, "metric_kpa", joint) for w in wedges]
        expected = tuple(t[: -len(symbol)].rstrip() if symbol and t.endswith(symbol) else t for t in texts)
        got = tuple(cell.replace(" †", "") for cell in rows[key])
        assert got == expected, (key, got, expected)
    # the factor of safety of the reference (capture 075), three decimals
    assert rows["Factor of Safety"] == ("Stable", "1.059 †", "0.210", "0.000", "0.752 †", "0.635")
    # B5: the critical wedge (the roof, least FS and largest pressure) in bold
    assert table.strong == frozenset({4})


def test_rf4_the_default_fields_and_an_empty_choice_say_so():
    table = _table(_report(quick_start()))
    # and «Position» (decision 41, R01-06): the end wedges of the tutorial slide between its walls
    assert [row[0] for row in table.rows] == ["Factor of Safety", "FS without cohesion", "Wedge Weight (kN)",
                                              "Required Support Pressure (kPa)", "Failure Mode", "Position"]
    report = _report(quick_start(), fields=[])
    assert "No wedge datum is chosen for the report: the default ones are shown" in _texts(report.heading("wedges"))
    assert [row[0] for row in _table(report).rows][0] == "Factor of Safety"


def test_the_codes_that_form_no_wedge_and_a_project_with_no_wedge_or_no_section():
    report = _report(quick_start())
    codes = next(b for b in report.heading("wedges").blocks if isinstance(b, Grid) and b.title)
    assert [row[0] for row in codes.rows] == ["001", "011", "100", "110"]
    assert codes.rows[1][1].startswith("The pyramid of its joints holds the direction of the axis")
    # no section: the data and why there are no results
    project = quick_start().with_section("section", None)
    report = _report(project)
    from ogr_infrablock.core.messages import say

    assert report.heading("wedges").blocks[0].text == say("section.none").english
    assert report.heading("joints") is not None


# ------------------------------------------------------------ T9: what can only raise the factor of safety


def test_rf5_without_cohesion_is_a_calculation_with_no_cohesion():
    from ogr_infrablock.api.report.favourable import without_cohesion

    project = quick_start()
    table = {row[0]: row[1:] for row in _table(_report(project)).rows}
    alternative = {w["number"]: w for w in _wedges(without_cohesion(project)) if w["valid"]}
    assert table["FS without cohesion"] == tuple(written.fs_text(alternative[n]["fs"]) for n in (1, 3, 6, 8, 9, 10))
    # the rough joint J1 holds the lower right wedge [3] and the near end one [9]: their FS is marked
    assert table["Factor of Safety"][1].endswith("†") and table["Factor of Safety"][4].endswith("†")
    assert not table["Factor of Safety"][2].endswith("†")
    notes = _texts(_report(project).heading("wedges"))
    assert any(n.startswith("† The factor of safety includes forces that can only raise it") for n in notes)
    # no cohesion: no row
    smooth = quick_start()
    joints = smooth.section("joints")
    smooth = smooth.with_section("joints", replace(joints, properties=tuple(
        replace(p, parameters={**p.parameters, "mohr_coulomb": (0.0, 35.0, 0.0)}) for p in joints.properties)))
    assert "FS without cohesion" not in {row[0] for row in _table(_report(smooth)).rows}


def test_rf5_without_field_stress_without_support_and_without_scaling():
    report = _report(stress_tutorial())
    rows = {row[0]: row[1:] for row in _table(report).rows}
    wedges = [w for w in _wedges(stress_tutorial()) if w["valid"]]
    assert "FS without field stress" in rows
    expected = tuple(written.fs_text(w["fs_without_stress"]) if w.get("stress_governs") and
                     w["fs_without_stress"] is not None else "—" for w in wedges)
    assert rows["FS without field stress"] == expected
    workspace, pid = _supported()
    rows = {row[0]: row[1:] for row in _table(build_report(workspace, pid)).rows}
    data = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    expected = tuple(written.fs_text(w["fs_unsupported"]) if w["supported"] else "—" for w in data if w["valid"])
    assert rows["FS without support"] == expected
    # the scaled wedges of the tutorial of the scaling, and the wedge without scaling: the largest one
    from ogr_infrablock.api.report.favourable import without_scaling

    project = scaling_tutorial(2)
    rows = {row[0]: row[1:] for row in _table(_report(project)).rows}
    scaled = [w for w in _wedges(project) if w["valid"]]
    largest = {w["number"]: w for w in _wedges(without_scaling(project)) if w["valid"]}
    assert rows["FS without scaling"] == tuple(written.fs_text(largest[w["number"]]["fs"]) if written.is_scaled(w)
                                               else "—" for w in scaled)


# ------------------------------------------------------------ T10: the probabilistic analysis


def test_rf6_the_sampling_the_seed_used_the_variables_and_the_probability_of_failure():
    workspace, pid = _open(probabilistic_tutorial(samples=40))
    report = build_report(workspace, pid)
    heading = report.heading("probabilistic")
    assert heading is not None and "The probabilistic analysis has not been computed: compute it (F9)" in _texts(heading)
    call(workspace, "compute", project_id=pid)
    report = build_report(workspace, pid)
    heading = report.heading("probabilistic")
    rows = _pairs(heading)
    assert rows == {"Sampling Method": "Latin Hypercube", "Number of Samples": "40", "Seed Used": "10116",
                    "Location Dependent Scaling": "Yes", "Compute All Joint Combinations": "No"}
    variables = next(b for b in heading.blocks if isinstance(b, Grid) and b.title == "Random Variables")
    assert variables.rows[0][:2] == ("Friction angle (p1)", "Normal") and variables.rows[0][2:4] == ("35.000", "5.000")
    assert [r[0] for r in variables.rows[1:]] == ["J1", "J2", "J3"] and variables.rows[1][1] == "Fisher"
    failure = next(b for b in heading.blocks if isinstance(b, Grid) and b.title == "Probability of failure")
    view = call(workspace, "probability_view", project_id=pid)
    assert [r[0] for r in failure.rows][:len(view["segments"])] == [str(s["segment"]) for s in view["segments"]]
    assert failure.rows[6][4] == f"{view['segments'][6]['probability_of_failure']:.3f}"
    assert "The wedges of the mean values of the probabilistic analysis" in _texts(report.heading("wedges"))
    assert "probabilistic" not in report.unused


# ------------------------------------------------------------ the headings shown, and the translator


def test_rf4_rf8_the_headings_chosen_in_their_order_and_every_word_through_the_translator():
    report = _report(quick_start(), headings=["wedges", "summary", "joints"])
    assert [h.key for h in report.headings] == ["summary", "joints", "wedges"]
    assert [h.key for h in _report(quick_start()).headings] == [k for k in HEADINGS if k not in (
        "seismic", "water", "stress", "scaling", "bolts", "shotcrete", "support", "probabilistic", "images")]
    marked = _report(quick_start(), tr=lambda text: "«" + text + "»")
    assert marked.title == "«Analysis Information»"
    assert all(h.title.startswith("«") for h in marked.headings)
    rows = _pairs(marked.headings[0])
    assert "«Project Title»" in rows and rows["«Analysis Type»"] == "«Deterministic»"
    table = _table(marked)
    assert table.header[1] == "«Floor» [1]" and table.rows[0][0] == "«Factor of Safety»"


def test_rf8_every_word_of_the_report_has_its_spanish():
    """RF-8, rule 2: the report of projects that use every heading, each word through a translator that records those
    without Spanish (the words of the report are handed to it through variables too: the census cannot see them all)."""

    from ogr_ui.i18n import package_translations

    from ogr_infrablock.i18n import spanish

    table = {**package_translations("es"), **spanish()}
    missing = set()

    def tr(text):
        if text not in table:
            missing.add(text)
        return table.get(text, text)

    workspace, pid = _supported()
    call(workspace, "excavation_set", project_id=pid, seismic={"on": True, "coefficient": 0.1},
         minimum_size={"on": True}, length_on=True)
    call(workspace, "settings_set", project_id=pid, design_standard="eurocode_7_da1_c1",
         summary={"author": "S. S.", "company": "UPCT", "date": "2026-12-11", "comments": "x"})
    call(workspace, "filter_set", project_id=pid, modes_on=True, modes={"falling": False}, codes_on=True)
    build_report(workspace, pid, tr=tr)
    for project in (stress_tutorial(), scaling_tutorial(4), ground_tutorial(((25.0, 58.2), (70.0, 58.2)))):
        _report(project, tr=tr)
    workspace, pid = _open(probabilistic_tutorial(samples=20))
    call(workspace, "compute", project_id=pid)
    build_report(workspace, pid, tr=tr)
    assert sorted(missing) == [], sorted(missing)


def test_decision39_the_methods_of_efficiency_are_named_as_the_bolt_editor_of_ogr_coreblock_names_them():
    from ogr_coreblock.support import EfficiencyMethod
    from ogr_coreblock.ui.editors.bolts import efficiency_name

    from ogr_infrablock.api.report.content import EFFICIENCY_TEXTS

    keys = ("cosine", "linear", "binary")
    assert {key: EFFICIENCY_TEXTS[key] for key in keys} == {
        key: efficiency_name(EfficiencyMethod[key.upper()]) for key in keys}


# ------------------------------------------------------------ decision 40 (R01-17): the limit of Barton-Bandis


def _rough_quick_start():
    """The quick-start tutorial with every joint property of Barton-Bandis with the rough joints of the variant of
    decision 12 of spec 005 (JRC 16, JCS 150 MPa, φr 32°): the limit of 70° acts on wedges [3], [6], [9] and [10]."""

    project = quick_start()
    joints = project.section("joints")
    rough = tuple(replace(p, model="barton_bandis", parameters={**dict(p.parameters),
                                                                   "barton_bandis": (16.0, 150000.0, 32.0)})
                  for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=rough))


def test_decision40_the_table_of_the_wedges_says_on_which_joints_the_angle_of_barton_bandis_was_limited():
    from ogr_ui.i18n import package_translations

    from ogr_infrablock.i18n import spanish

    project = _rough_quick_start()
    limited = {w["number"]: w["angle_limited"] for w in _wedges(project) if w["valid"]}
    assert limited[3] == [1, 3] and limited[10] == [2, 3] and not limited[1], limited
    table = _table(_report(project))
    rows = {row[0]: row[1:] for row in table.rows}
    labels = [row[0] for row in table.rows]
    # a row of its own after the fields (and after «Truncated by», when there is one), like «Wedge Information»; the
    # end wedges of this tutorial slide between its walls, so «Position» (decision 41, R01-06) comes after it
    assert labels[-2:] == ["Barton-Bandis Angle", "Position"], labels
    cells = dict(zip(table.header[1:], rows["Barton-Bandis Angle"]))
    assert cells["Lower Right [3]"] == "Limited to 70° on J1, J3"
    assert cells["Far End [10]"] == "Limited to 70° on J2, J3"
    assert cells["Floor [1]"] == "—"
    # in Spanish
    words = {**package_translations("es"), **spanish()}
    workspace, pid = _open(project)
    table = next(b for b in build_report(workspace, pid, tr=lambda t: words.get(t, t)).heading("wedges").blocks
                 if isinstance(b, Grid))
    rows = {row[0]: row[1:] for row in table.rows}
    assert "Limitado a 70° en J1, J3" in rows["Ángulo de Barton-Bandis"]
    # without the limit acting (the quick-start tutorial, Mohr-Coulomb), no such row
    assert "Barton-Bandis Angle" not in [row[0] for row in _table(_report(quick_start())).rows]
