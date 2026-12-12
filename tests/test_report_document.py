# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: the report written in HTML and in text (RF-1, RF-9; decisions 2, 13, 14)."""

from __future__ import annotations

import base64

from ogr_infrablock.api.report.document import DARK, LIGHT, Grid, Heading, Image, Note, Pairs, Report, Text, to_html, \
    to_text

#: the smallest PNG there is: one transparent pixel
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")


def _report() -> Report:
    return Report("Analysis Information", (
        Heading("summary", "Project Summary", (Pairs((("Project Title", "Cavern <3> & co"), ("Units", "kPa"))),
                                               Text("Minimum FS: 0.000 (Roof [8])", strong=True))),
        Heading("wedges", "Wedge Information", (
            Grid(("", "Floor [1]", "Roof [8]"), (("Factor of Safety", "Stable", "0.000"),
                                                ("Wedge Weight (kN)", "2403.64", "1056.99")),
                 colours=("", "#e69f00", "#56b4e9"), strong=frozenset({2})),
            Note("† These forces can only raise the factor of safety"),
            Image("3D Wedge View", PIXEL, 1, 1))),
    ), unused=("seismic",))


def test_rf9_the_html_holds_everything_in_itself_and_escapes_the_words():
    text = to_html(_report())
    assert text.startswith("<!DOCTYPE html>") and text.rstrip().endswith("</html>")
    assert '<meta charset="utf-8">' in text and "<title>Analysis Information</title>" in text
    assert "Cavern &lt;3&gt; &amp; co" in text and "<3>" not in text
    # decision 2: a swatch of the colour of each wedge before its name, the critical column in bold (B5)
    assert '<span style="color: #e69f00;">&#9632;</span> Floor [1]' in text
    assert "<td align=\"right\"><b>0.000</b></td>" in text and "<b>Minimum FS: 0.000 (Roof [8])</b>" in text
    # the image inside the file, nothing to fetch (no network: AGENTS.md)
    assert 'src="data:image/png;base64,' in text
    assert "http://" not in text and "https://" not in text


def test_rf9_light_to_save_and_print_dark_only_on_a_dark_screen():
    # decision 13
    light, dark = to_html(_report()), to_html(_report(), dark=True)
    assert f"background-color: {LIGHT['background']}" in light and LIGHT["text"] in light
    assert f"background-color: {DARK['background']}" in dark and DARK["background"] not in light
    # the window names its images for the rich text of Qt
    named = to_html(_report(), image_source=lambda i, image: f"image-{i}.png")
    assert 'src="image-1.png"' in named and "base64" not in named


def test_rf9_the_text_lays_every_table_out_in_columns():
    text = to_text(_report())
    lines = text.splitlines()
    assert lines[:2] == ["Analysis Information", "===================="]
    assert "Project Summary" in lines and "---------------" in lines
    assert "  Project Title: Cavern <3> & co" in lines and "  Units:         kPa" in lines
    header = next(line for line in lines if "Floor [1]" in line)
    weight = next(line for line in lines if "Wedge Weight" in line)
    # the columns end at the same place
    assert len(header) == len(weight) and header.endswith("Roof [8]") and weight.endswith("1056.99")
    assert "  † These forces can only raise the factor of safety" in lines and "[3D Wedge View]" in lines
    assert text.endswith("\n") and not text.endswith("\n\n")


def test_decision39_a_view_and_its_title_go_together_and_the_image_is_alone_in_its_paragraph():
    from ogr_infrablock.api.report.document import figure_html

    text = to_html(_report())
    figure = figure_html(Image("3D Wedge View", PIXEL, 1, 1), "data:image/png;base64,AAAA")
    # a browser does not part them across pages; the pages of the window find the image alone in its paragraph
    assert figure.startswith('<div style="page-break-inside: avoid;">') and figure.endswith("</div>")
    assert '<p><img src="data:image/png;base64,AAAA" width="1" height="1" alt="3D Wedge View"></p>' in figure
    assert '<div style="page-break-inside: avoid;"><p style="margin: 8px 0 2px 0; font-weight: bold;">3D Wedge View' \
        in text


def test_decision39_the_header_row_of_a_table_is_its_head():
    text = to_html(_report())
    # the head of the table: a browser repeats it on each page and Qt keeps it whole and repeats it too
    assert text.count("<thead><tr><th") == 1 and "</th></tr></thead>" in text
    # the pairs have no head
    assert text.count("<thead>") == 1


def test_decision39_the_title_of_a_section_is_not_left_at_the_foot_of_a_page():
    text = to_html(_report())
    assert text.count("page-break-after: avoid;\">") == 2 and "page-break-after: avoid;\">Project Summary</h2>" in text
