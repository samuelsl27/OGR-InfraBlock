# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, RF-9 (decision 39): the report on paper, for the PDF and the printer.

Qt prints a ``QTextDocument`` without pages of its own with 2 cm of margin a side on top of the margins of the page:
the text was 14 cm wide on an A4, the views (680 px, the 18 cm of the page) were cut on the right and the tables broke
their words. Here the document is laid out in the pages of the device itself (its paint rectangle, at 96 px per
inch, the unit of the window), a document wider than that is drawn smaller rather than cut, the title of a view goes
to the next page with its view when they would part, and so does the line over a table when the table starts on the next
page (the header row of a table is never parted: ``to_html`` writes it as the head of the table, which Qt repeats on
every page the table takes), the title of a section goes to the next page with what it heads, and every page has its
number under the text."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QRectF, QSizeF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QTextCursor, QTextDocument, QTextFormat

#: the margins of the page of the PDF and of the printer, mm
PDF_MARGIN_MM = 15.0
#: the line of the number of the page under the text, px at 96 per inch
FOOTER = 28.0
#: the unit the document is laid out in: the pixels of the window
SCREEN_DPI = 96.0
#: an image alone in its paragraph (the views of the report, ``figure_html``)
OBJECT = "￼"


@dataclass
class Pages:
    """The report laid out in pages: ``full``, the paint rectangle of the device and ``page``, the text of a page
    (``full`` less the footer), both px at 96 per inch; ``shrink`` (≤ 1) draws a document wider than the page whole."""

    document: QTextDocument
    source: QTextDocument
    page: QSizeF
    full: QSizeF
    shrink: float
    count: int


def _page_of(document: QTextDocument, block, height: float, last: bool = False) -> int:
    # where the first (or ``last``) line of the block is in the document (a block in a cell of a table is placed in
    # its cell)
    top = document.documentLayout().blockBoundingRect(block).top()
    layout = block.layout()
    if layout.lineCount():
        top += layout.lineAt(layout.lineCount() - 1 if last else 0).y()
    return int((top + 0.5) // height)  # Qt places lines in 1/64 px: the top of a page can come a hair short


def _starts(block) -> bool:
    """A view alone in its paragraph or the first cell of a table: what its title has to go with."""

    if block.text().strip() == OBJECT:
        return True
    table = QTextCursor(block).currentTable()
    return table is not None and table.cellAt(0, 0).firstCursorPosition().block() == block


def _always_before(block) -> bool:
    return bool(block.blockFormat().pageBreakPolicy() & QTextFormat.PageBreakFlag.PageBreak_AlwaysBefore)


def _set_break(block, before: bool) -> None:
    form = block.blockFormat()
    form.setPageBreakPolicy(QTextFormat.PageBreakFlag.PageBreak_AlwaysBefore if before
                            else QTextFormat.PageBreakFlag.PageBreak_Auto)
    QTextCursor(block).setBlockFormat(form)


def _keep_titles(document: QTextDocument) -> None:
    """The title of a view, or the line over a table, starts the next page when the view or the table went there
    without it; so does the title of a section (a heading) when what it heads went to the next page."""

    height = document.pageSize().height()
    for _ in range(256):
        document.pageCount()  # the layout is lazy: finished here, after the page break set the turn before
        block, previous, moved = document.begin(), None, False
        while block.isValid():
            if (previous is not None and previous.text().strip() and QTextCursor(previous).currentTable() is None
                    and not _always_before(previous)
                    and (_starts(block) or previous.blockFormat().headingLevel() > 0)
                    and _page_of(document, previous, height, last=True) != _page_of(document, block, height)):
                _set_break(previous, True)
                # what came after it now follows it on the new page: a break of its own would leave the title alone
                if _always_before(block):
                    _set_break(block, False)
                moved = True
                break
            previous, block = block, block.next()
        if not moved:
            return


def paged(document: QTextDocument, device) -> Pages:
    """A copy of ``document`` laid out in the pages of ``device`` (a ``QPdfWriter`` or a ``QPrinter``)."""

    full = QSizeF(device.width() * SCREEN_DPI / device.logicalDpiX(),
                  device.height() * SCREEN_DPI / device.logicalDpiY())
    page = QSizeF(full.width(), full.height() - FOOTER)
    # the copy belongs to the document (a copy of its own is deleted by Qt under Python's feet)
    out = document.clone(document)
    out.setDocumentMargin(0.0)  # the margins are those of the page
    out.setPageSize(page)
    shrink = 1.0
    width = out.documentLayout().documentSize().width()
    if width > page.width() + 0.5:
        shrink = page.width() / width
        out.setPageSize(QSizeF(page.width() / shrink, page.height() / shrink))
    _keep_titles(out)
    return Pages(out, document, page, full, shrink, max(1, out.pageCount()))


def _draw(painter: QPainter, pages: Pages, index: int, scale_x: float, scale_y: float) -> None:
    document = pages.document
    size = document.pageSize()
    painter.save()
    painter.scale(scale_x * pages.shrink, scale_y * pages.shrink)
    painter.translate(0.0, -index * size.height())
    document.drawContents(painter, QRectF(0.0, index * size.height(), size.width(), size.height()))
    painter.restore()
    painter.save()
    painter.scale(scale_x, scale_y)
    font = QFont(document.defaultFont())
    font.setPixelSize(12)
    painter.setFont(font)
    painter.setPen(QColor("#303030"))
    painter.drawText(QRectF(0.0, pages.page.height(), pages.full.width(), FOOTER),
                     int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter), f"{index + 1} / {pages.count}")
    painter.restore()


def print_pages(document: QTextDocument, device) -> int:
    """``document`` on the pages of ``device``; how many."""

    pages = paged(document, device)
    painter = QPainter(device)
    scale_x, scale_y = device.logicalDpiX() / SCREEN_DPI, device.logicalDpiY() / SCREEN_DPI
    for index in range(pages.count):
        if index:
            device.newPage()
        _draw(painter, pages, index, scale_x, scale_y)
    painter.end()
    return pages.count


def page_image(pages: Pages, index: int) -> QImage:
    """The page ``index`` drawn at 96 px per inch, on white (what the paper shows; the tests look at it)."""

    image = QImage(round(pages.full.width()), round(pages.full.height()), QImage.Format.Format_RGB32)
    image.fill(QColor(255, 255, 255))
    painter = QPainter(image)
    _draw(painter, pages, index, 1.0, 1.0)
    painter.end()
    return image
