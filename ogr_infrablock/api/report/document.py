# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The report as a document of headings and blocks, written in HTML or in text (spec 014, RF-1, RF-2, RF-9;
decisions 2, 4, 13, 14; plan, «El documento del informe»).

The words of a block are already in the language of the report (the builder translates them); here they are only
laid out. The HTML is self-contained (styles in the elements, images as ``data:`` addresses unless the window names
them) and uses what the rich text of Qt and the browsers read alike: tables with ``border`` and ``cellpadding``,
colours in line (plan, «Riesgos»). Light by default, as the saved and printed report always is (decision 13); dark for
the view on a dark theme. The text lays every table out in columns of spaces, for a plain text file (decision 14).
"""

from __future__ import annotations

import base64
import html
from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True)
class Pairs:
    """A table of a label and its value per row, with an optional ``title`` above it."""

    rows: tuple[tuple[str, str], ...]
    title: str = ""


@dataclass(frozen=True)
class Grid:
    """A table with a header: ``rows`` of cells, the first a label of the row (decision 2: a datum per row and a wedge
    per column). ``colours``: per column of the header, the colour of a square drawn before its text (a wedge's), or
    ""; ``strong``: the columns written in bold (the critical wedges, B5)."""

    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    title: str = ""
    colours: tuple[str, ...] = ()
    strong: frozenset = frozenset()


@dataclass(frozen=True)
class Text:
    """A paragraph; ``strong``: in bold (what B5 asks to stand out)."""

    text: str
    strong: bool = False


@dataclass(frozen=True)
class Note:
    """A note under a table: what a mark means, why something is missing."""

    text: str


@dataclass(frozen=True)
class Image:
    """A picture of a view (RF-7): its ``title``, the bytes of a PNG and its size in pixels."""

    title: str
    png: bytes
    width: int
    height: int


@dataclass(frozen=True)
class Heading:
    """A heading of the report: its ``key`` (:data:`~ogr_infrablock.core.report.model.HEADINGS`), its title and its
    blocks."""

    key: str
    title: str
    blocks: tuple = ()


@dataclass(frozen=True)
class Report:
    """The report: its title, the headings shown, the headings not used (RF-3: named in the summary) and the notes of
    the builder."""

    title: str
    headings: tuple[Heading, ...]
    unused: tuple[str, ...] = ()
    notes: tuple[str, ...] = field(default_factory=tuple)

    def heading(self, key: str) -> Heading | None:
        return next((h for h in self.headings if h.key == key), None)


# ------------------------------------------------------------ HTML

#: the colours of the report: light (saved, printed: decision 13) and dark (the view on a dark theme)
LIGHT = {"text": "#1a1a1a", "background": "#ffffff", "title": "#16367a", "rule": "#9aa5b1", "head": "#e8edf5",
         "note": "#555555", "border": "#9aa5b1"}
DARK = {"text": "#e6e6e6", "background": "#1e1f22", "title": "#9ec1ff", "rule": "#55606b", "head": "#2b3340",
        "note": "#b0b0b0", "border": "#55606b"}
FONT = "Segoe UI, Helvetica, Arial, sans-serif"


def _e(text: str) -> str:
    return html.escape(str(text), quote=True).replace("\n", "<br>")


def _data_url(index: int, image: Image) -> str:
    return "data:image/png;base64," + base64.b64encode(image.png).decode("ascii")


def _table_open(c: dict) -> str:
    return (f'<table border="1" cellspacing="0" cellpadding="4" '
            f'style="border-collapse: collapse; border: 1px solid {c["border"]}; margin: 4px 0 10px 0;">')


def _pairs_html(block: Pairs, c: dict) -> str:
    out = []
    if block.title:
        out.append(f'<p style="margin: 8px 0 2px 0; font-weight: bold;">{_e(block.title)}</p>')
    out.append(_table_open(c))
    for label, value in block.rows:
        out.append(f'<tr><td style="background-color: {c["head"]};">{_e(label)}</td><td>{_e(value)}</td></tr>')
    out.append("</table>")
    return "".join(out)


def _numeric(cell: str) -> bool:
    """A cell that holds a number (or «—», «∞»): laid out to the right."""

    return cell[:1] in "0123456789-−—∞."


def _grid_html(block: Grid, c: dict) -> str:
    out = []
    if block.title:
        out.append(f'<p style="margin: 8px 0 2px 0; font-weight: bold;">{_e(block.title)}</p>')
    out.append(_table_open(c))
    cells = []
    for index, text in enumerate(block.header):
        colour = block.colours[index] if index < len(block.colours) else ""
        square = f'<span style="color: {colour};">&#9632;</span> ' if colour else ""
        cells.append(f'<th style="background-color: {c["head"]};">{square}{_e(text)}</th>')
    # the head of the table: never parted across pages, and repeated on every page the table takes (decision 39)
    out.append("<thead><tr>" + "".join(cells) + "</tr></thead>")
    for row in block.rows:
        cells = []
        for index, text in enumerate(row):
            if index == 0:
                cells.append(f'<td style="background-color: {c["head"]};">{_e(text)}</td>')
            else:
                # numbers to the right, words to the left (as the text does)
                align = "right" if _numeric(text) else "left"
                inner = f"<b>{_e(text)}</b>" if index in block.strong else _e(text)
                cells.append(f'<td align="{align}">{inner}</td>')
        out.append("<tr>" + "".join(cells) + "</tr>")
    out.append("</table>")
    return "".join(out)


def figure_html(image: Image, source: str) -> str:
    """A view with its title over it, the image alone in its paragraph: a browser does not part them across pages
    (``page-break-inside``) and the pages of the window keep them together too (``gui/report_print.py``, decision
    39)."""

    return (f'<div style="page-break-inside: avoid;">'
            f'<p style="margin: 8px 0 2px 0; font-weight: bold;">{_e(image.title)}</p>'
            f'<p><img src="{source}" width="{image.width}" height="{image.height}" alt="{_e(image.title)}"></p>'
            f'</div>')


def to_html(report: Report, dark: bool = False,
            image_source: Callable[[int, Image], str] = _data_url) -> str:
    """The report as one HTML document, light unless ``dark``; ``image_source(i, image)`` gives the address of each
    image (a ``data:`` address by default: a file that holds its pictures; the window names them for Qt)."""

    c = DARK if dark else LIGHT
    out = ['<!DOCTYPE html>\n<html><head><meta charset="utf-8">', f"<title>{_e(report.title)}</title></head>",
           f'<body style="font-family: {FONT}; font-size: 10pt; color: {c["text"]}; '
           f'background-color: {c["background"]};">',
           f'<h1 style="color: {c["title"]}; text-align: center; font-size: 18pt;">{_e(report.title)}</h1>']
    images = 0
    for heading in report.headings:
        # never alone at the foot of a page: the browser keeps it with what follows (decision 39), as do the pages of
        # the window (gui/report_print.py)
        out.append(f'<h2 style="color: {c["title"]}; font-size: 14pt; margin-top: 16px; '
                   f'border-bottom: 1px solid {c["rule"]}; page-break-after: avoid;">{_e(heading.title)}</h2>')
        for block in heading.blocks:
            if isinstance(block, Pairs):
                out.append(_pairs_html(block, c))
            elif isinstance(block, Grid):
                out.append(_grid_html(block, c))
            elif isinstance(block, Text):
                text = f"<b>{_e(block.text)}</b>" if block.strong else _e(block.text)
                out.append(f'<p style="margin: 4px 0;">{text}</p>')
            elif isinstance(block, Note):
                out.append(f'<p style="margin: 2px 0 8px 0; color: {c["note"]};"><i>{_e(block.text)}</i></p>')
            elif isinstance(block, Image):
                images += 1
                out.append(figure_html(block, image_source(images, block)))
    out.append("</body></html>\n")
    return "".join(out)


# ------------------------------------------------------------ text


def _columns(rows: list[list[str]]) -> list[str]:
    widths = [max(len(r[i]) if i < len(r) else 0 for r in rows) for i in range(max(len(r) for r in rows))]
    lines = []
    for row in rows:
        cells = []
        for i in range(len(widths)):
            cell = row[i] if i < len(row) else ""
            # numbers to the right, words to the left
            number = i > 0 and _numeric(cell)
            cells.append(cell.rjust(widths[i]) if number else cell.ljust(widths[i]))
        lines.append("  ".join(cells).rstrip())
    return lines


def to_text(report: Report) -> str:
    """The report as plain text: the titles underlined, each table in columns of spaces (decision 14)."""

    out = [report.title, "=" * len(report.title), ""]
    for heading in report.headings:
        out += [heading.title, "-" * len(heading.title)]
        for block in heading.blocks:
            if isinstance(block, Pairs):
                if block.title:
                    out.append(block.title)
                width = max((len(label) for label, _ in block.rows), default=0)
                out += [f"  {label + ':':<{width + 1}} {value}".rstrip() for label, value in block.rows]
            elif isinstance(block, Grid):
                if block.title:
                    out.append(block.title)
                out += ["  " + line for line in _columns([list(block.header)] + [list(r) for r in block.rows])]
            elif isinstance(block, Text):
                out.append(block.text)
            elif isinstance(block, Note):
                out.append("  " + block.text)
            elif isinstance(block, Image):
                out.append(f"[{block.title}]")
            out.append("")
        out.append("")
    return "\n".join(out).rstrip() + "\n"
