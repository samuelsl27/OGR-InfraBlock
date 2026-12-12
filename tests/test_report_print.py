# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, T25 (decision 39): the report on paper — the PDF and the printer. Its pages take the width of the text of
the page (Qt's own printing added 2 cm a side and cut the images), a view never parts from its title and every page
has its number. Checked on the pixels of the pages drawn."""

from __future__ import annotations

from _gui import qapp


def _writer():
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter

    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    writer = QPdfWriter(buffer)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageMargins(QMarginsF(15.0, 15.0, 15.0, 15.0), QPageLayout.Unit.Millimeter)
    return writer, buffer, data


def _picture(width: int, height: int) -> str:
    """A red picture as a data address, as the report writes its views."""

    import base64

    from PySide6.QtCore import QBuffer, QByteArray, QIODevice
    from PySide6.QtGui import QColor, QImage

    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor(255, 0, 0))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return "data:image/png;base64," + base64.b64encode(bytes(data)).decode("ascii")


def _document(lines: int, width: int = 680, height: int = 500):
    """``lines`` green lines and a view with its title in black, as ``to_html`` writes them."""

    from PySide6.QtGui import QTextDocument

    from ogr_infrablock.api.report.document import Image, figure_html

    filler = "".join(f'<p style="color: #00ff00;">line {i}</p>' for i in range(lines))
    figure = figure_html(Image("TITLE", b"", width, height), _picture(width, height))
    document = QTextDocument()
    document.setHtml(f'<html><body style="color: #000000;">{filler}{figure}</body></html>')
    return document


def _colours(image, top: int, bottom: int, whole: bool = False):
    """Whether the band of rows has red (the view) and black (its title) pixels: in the left third (where the title
    and the view start) or in the ``whole`` width."""

    red = black = False
    for y in range(top, bottom, 1 if whole else 2):
        for x in range(0, image.width() if whole else image.width() // 3):
            c = image.pixelColor(x, y)
            red = red or (c.red() > 200 and c.green() < 60 and c.blue() < 60)
            black = black or (c.red() < 70 and c.green() < 70 and c.blue() < 70)
    return red, black


def test_decision39_the_pages_take_the_width_of_the_text_of_the_page():
    qapp()
    from ogr_infrablock.gui.report_print import paged

    writer, buffer, _data = _writer()
    pages = paged(_document(3), writer)
    # A4 less 15 mm a side: 180 mm at 96 px per inch, the width the window draws its views at (680 px)
    assert abs(pages.page.width() - 180.0 / 25.4 * 96.0) < 1.0, pages.page
    assert pages.shrink == 1.0
    assert pages.document.documentLayout().documentSize().width() <= pages.page.width() + 0.5
    # a view wider than the page is not cut: the page is drawn smaller, all of it on the paper
    pages = paged(_document(3, width=900), writer)
    assert pages.shrink < 1.0
    assert pages.document.documentLayout().documentSize().width() <= pages.page.width() / pages.shrink + 0.5
    del writer
    buffer.close()


def test_decision39_a_view_never_parts_from_its_title_and_every_page_has_its_number():
    qapp()
    from ogr_infrablock.gui.report_print import page_image, paged

    writer, buffer, _data = _writer()
    parted_before = 0
    for lines in range(0, 46, 3):
        pages = paged(_document(lines), writer)
        assert pages.count >= 1
        seen = []
        for index in range(pages.count):
            image = page_image(pages, index)
            body = round(pages.page.height() * image.height() / pages.full.height())
            seen.append(_colours(image, 0, body))
            # the number of the page under the text, in black
            assert _colours(image, body, image.height(), whole=True)[1], (lines, index)
        title = [i for i, (_red, black) in enumerate(seen) if black]
        view = [i for i, (red, _black) in enumerate(seen) if red]
        assert title and view and title[0] == view[0], (lines, seen)
        # Qt alone leaves the title at the foot of a page and the view on the next one with these lines
        from PySide6.QtCore import QSizeF

        alone = _document(lines)
        alone.setDocumentMargin(0)
        alone.setPageSize(QSizeF(pages.page))
        parted_before += alone.pageCount() > 1 and lines > 20
    assert parted_before > 0
    del writer
    buffer.close()


def test_decision39_the_pdf_of_the_window_has_every_page():
    qapp()
    from PySide6.QtCore import QByteArray

    from ogr_infrablock.gui.report_print import paged, print_pages

    writer, buffer, data = _writer()
    count = paged(_document(60), writer).count
    print_pages(_document(60), writer)
    del writer
    buffer.close()
    pdf = bytes(QByteArray(data))
    # the pages tree of the PDF counts them
    assert count >= 2 and pdf.startswith(b"%PDF") and f"/Count {count}".encode() in pdf


def _table_document(lines: int, head: bool = True):
    """``lines`` lines and a table of wedges with a title and a header row of two lines and more."""

    from PySide6.QtGui import QTextDocument

    from ogr_infrablock.api.report.document import LIGHT, Grid, _grid_html

    header = ("", "Right lower sidewall [3]", "Left upper sidewall [2]", "Roof wedge [1]", "Floor [4]",
              "Wedge Weight (kN)", "Factor of Safety", "Apex Height (m)")
    rows = tuple(tuple([f"row {i}"] + [f"1.{j}" for j in range(7)]) for i in range(12))
    table = _grid_html(Grid(header, rows, title="TABLE TITLE"), LIGHT)
    if not head:  # the table as it was written before decision 39
        table = table.replace("<thead>", "").replace("</thead>", "")
    filler = "".join(f"<p>line {i}</p>" for i in range(lines))
    document = QTextDocument()
    document.setHtml(f"<html><body>{filler}{table}</body></html>")
    return document


def _header_and_title(document, height: float):
    """The pages the lines of the header row take and the page of the title over the table."""

    from PySide6.QtGui import QTextCursor

    document.pageCount()
    block = document.begin()
    while QTextCursor(block).currentTable() is None:
        block = block.next()
    table = QTextCursor(block).currentTable()
    layout = document.documentLayout()

    def page(y: float) -> int:
        return int((y + 0.5) // height)

    pages = set()
    for column in range(table.columns()):
        cell = table.cellAt(0, column).firstCursorPosition().block()
        top = layout.blockBoundingRect(cell).top()
        for index in range(cell.layout().lineCount()):
            line = cell.layout().lineAt(index)
            pages |= {page(top + line.y()), page(top + line.y() + line.height() - 1.0)}
    title = block.previous()
    assert title.text() == "TABLE TITLE", title.text()
    # where its line is: Qt moves the line of a block to the next page and leaves the top of the block on the page
    title_line = layout.blockBoundingRect(title).top() + title.layout().lineAt(0).y()
    return pages, page(title_line), table.format().headerRowCount()


def test_decision39_the_header_row_of_a_table_is_never_parted_and_its_title_goes_with_it():
    qapp()
    from ogr_infrablock.gui.report_print import paged

    writer, buffer, _data = _writer()
    parted_before = alone_before = 0
    for lines in range(40, 112):
        pages = paged(_table_document(lines), writer)
        header, title, rows = _header_and_title(pages.document, pages.document.pageSize().height())
        assert rows == 1 and len(header) == 1 and title in header, (lines, header, title)
        # Qt alone, with the header row as an ordinary row, parts it, or leaves the title at the foot of a page
        alone = _table_document(lines, head=False)
        alone.setDocumentMargin(0)
        alone.setPageSize(pages.document.pageSize())
        header, title, _rows = _header_and_title(alone, alone.pageSize().height())
        parted_before += len(header) > 1
        alone_before += title not in header
    assert parted_before > 0 and alone_before > 0
    del writer
    buffer.close()


def _heading_document(lines: int, table: bool):
    """``lines`` lines and a section, as ``to_html`` writes it, that starts with a view or with a table."""

    from PySide6.QtGui import QTextDocument

    from ogr_infrablock.api.report.document import Grid, Heading, Image, Report, to_html

    first = Grid(("", "Roof [1]"), (("Factor of Safety", "1.000"),), title="TABLE TITLE") if table \
        else Image("VIEW TITLE", b"", 680, 500)
    text = to_html(Report("REPORT", (Heading("views", "SECTION", (first,)),)),
                   image_source=lambda _i, image: _picture(image.width, image.height))
    filler = "".join(f"<p>line {i}</p>" for i in range(lines))
    document = QTextDocument()
    document.setHtml(text.replace("</h1>", "</h1>" + filler, 1))
    return document


def _heading_and_next(document, height: float):
    """The page of the line of the heading of the section and that of the first line under the title under it."""

    document.pageCount()
    layout = document.documentLayout()
    block = document.begin()
    while not (block.blockFormat().headingLevel() == 2 and block.text() == "SECTION"):
        block = block.next()
    after = block.next().next()  # the title of the view or of the table, then what it is the title of

    def page(b) -> int:
        return int((layout.blockBoundingRect(b).top() + b.layout().lineAt(0).y() + 0.5) // height)

    return page(block), page(after)


def test_decision39_the_title_of_a_section_goes_to_the_next_page_with_what_it_heads():
    qapp()
    from ogr_infrablock.gui.report_print import paged

    writer, buffer, _data = _writer()
    for table in (False, True):
        alone_before = 0
        for lines in range(20, 70):
            pages = paged(_heading_document(lines, table), writer)
            heading, after = _heading_and_next(pages.document, pages.document.pageSize().height())
            assert heading == after, (table, lines, heading, after)
            # Qt alone leaves the heading at the foot of a page with some of these lengths
            alone = _heading_document(lines, table)
            alone.setDocumentMargin(0)
            alone.setPageSize(pages.document.pageSize())
            heading, after = _heading_and_next(alone, alone.pageSize().height())
            alone_before += heading != after
        assert alone_before > 0, table
    del writer
    buffer.close()
