# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decisions 55 and 56 (Revision 01, R01-28): what the dark and the light theme let be read.

The criterion is outside the code: WCAG 2.1, a contrast of 3:1 for a graphical object of the interface and for what
says a state (1.4.11) and of 4.5:1 for a text (1.4.3), measured on what Qt paints (off screen, at a device pixel ratio
of 1) or on the colours a widget is given. The review measured, in the window on Windows: no arrow in a numeric field
with the style ``windows11`` (0 pixels at 3:1 in its button), a chosen row of a list at 1.03 and 1.09, the active tab
at 1.24 and 1.27, the labels of the status bar that are off at 4.04 and 4.08, and after a change of theme with the
window open the coordinates at 1.27.

Since OGR-GUI 0.2.7 (with OGR-CoreBlock ``v0.1.25``; spec 001, decision 61) the style that draws the arrows and the
chosen row, the mark of the active tab and the labels that are off are OGR-GUI's, which took them from the local copy
of decision 55: these tests measure the same, now on what OGR-GUI gives.
"""

from __future__ import annotations

import os
import re
from contextlib import contextmanager
from pathlib import Path

from _gui import program, qapp
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (QDoubleSpinBox, QListWidget, QStyle, QStyleFactory, QStyleOptionSpinBox, QTabWidget,
                               QVBoxLayout, QWidget, QLabel)
from ogr_ui.testing.columns import interface_fonts

THEMES = ("light", "dark")


def _luminance(colour) -> float:
    def channel(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = colour[:3]
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a, b) -> float:
    la, lb = _luminance(a), _luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _rgb(hexa: str):
    hexa = hexa.lstrip("#")
    return tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4))


def _pixels(image, rect: QRect) -> list:
    k = image.devicePixelRatio()
    return [image.pixelColor(x, y).getRgb()[:3]
            for x in range(int(rect.left() * k), int((rect.right() + 1) * k))
            for y in range(int(rect.top() * k), int((rect.bottom() + 1) * k))
            if 0 <= x < image.width() and 0 <= y < image.height()]


def _median(colours):
    ordered = sorted(colours, key=_luminance)
    return ordered[len(ordered) // 2]


@contextmanager
def _look(theme_name: str, base: str, program_style: bool = True):
    """The application with ``base`` (under the style of the suite or not) and the theme ``theme_name``; all put
    back."""

    from ogr_ui import themes
    from ogr_ui.themes.suite_style import SuiteStyle

    from ogr_infrablock.gui import theme

    app = qapp()
    sheet, palette = app.styleSheet(), app.palette()
    before = app.style().name() or "fusion"
    style = QStyleFactory.create(base)
    app.setStyle(SuiteStyle(style) if program_style else style)
    theme.apply(app, theme_name)
    try:
        yield app
    finally:
        themes.apply_theme(app, "light")
        app.setStyleSheet(sheet)
        app.setPalette(palette)
        app.setStyle(QStyleFactory.create(before))
        theme.forget_scheme(app)


def _shown(widget, size) -> None:
    widget.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    widget.resize(*size)
    widget.show()
    qapp().processEvents()


@contextmanager
def _icon_font_of_windows():
    """The icon font of Windows 11 while a numeric field is measured, as in the real program; taken off after (rule 5).

    «windows11» makes the buttons of the field as wide as a glyph of that font. Off screen Qt has no fonts, and once a
    window has loaded the icon fonts of the program one of them stands in for it, without the glyph: buttons 0 px wide,
    seen only when another test opened a window before in the same process (a serial run).

    Always inside ``interface_fonts``: with this font alone, the text of the field would be measured with it, and Qt
    would keep a font without letters for the tests after."""

    path = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Fonts" / "SegoeIcons.ttf"
    qapp()
    missing = "Segoe Fluent Icons" not in QFontDatabase.families()
    font = QFontDatabase.addApplicationFont(str(path)) if missing and path.is_file() else -1
    try:
        yield
    finally:
        if font != -1:
            QFontDatabase.removeApplicationFont(font)


def _arrow_pixels(base: str, theme_name: str, program_style: bool = True) -> int:
    """The pixels of the button «up» of a numeric field, without its edge, at 3:1 or more from its background."""

    with interface_fonts(), _icon_font_of_windows(), _look(theme_name, base, program_style):
        page = QWidget()
        box = QDoubleSpinBox(page)
        box.setValue(4.5)
        box.setGeometry(10, 10, 160, 28)
        _shown(page, (190, 50))
        image = page.grab().toImage()
        option = QStyleOptionSpinBox()
        box.initStyleOption(option)
        up = box.style().subControlRect(QStyle.ComplexControl.CC_SpinBox, option, QStyle.SubControl.SC_SpinBoxUp, box)
        inner = _pixels(image, up.translated(box.pos()).adjusted(2, 2, -2, -2))
        page.close()
    ground = _median(inner)
    return sum(1 for p in inner if contrast(p, ground) >= 3.0)


def test_decision55_a_numeric_field_has_its_arrows_with_every_style_and_theme():
    # RF-1: the review measured 0 pixels of arrow with «windows11» and 3 (a dot) with «Fusion», in both themes
    for base in ("windows11", "Fusion"):
        for name in THEMES:
            assert _arrow_pixels(base, name) >= 8, (base, name)
    # the measure tells: without the style of the suite, «windows11» draws no arrow under the sheet of the theme
    assert _arrow_pixels("windows11", "dark", program_style=False) == 0


def _chosen_row(base: str, theme_name: str, program_style: bool = True) -> tuple[float, tuple]:
    """The strongest contrast along the middle of the chosen row of a list, against the list, and the colour of its
    first pixel (where the bar of the program's style is)."""

    with _look(theme_name, base, program_style):
        listing = QListWidget()
        listing.addItems(["", "", ""])
        listing.setCurrentRow(1)
        _shown(listing, (200, 160))
        image = listing.viewport().grab().toImage()
        row = listing.visualItemRect(listing.item(1))
        ground = image.pixelColor(listing.viewport().width() // 2, listing.viewport().height() - 3).getRgb()[:3]
        line = _pixels(image, QRect(0, row.center().y(), listing.viewport().width(), 1))
        listing.close()
    return max(contrast(p, ground) for p in line), line[0]


def test_decision55_the_chosen_row_of_a_list_is_marked_at_3_to_1():
    # RF-3: with «windows11» on Windows the chosen row was the style's grey, 1.03 in dark and 1.09 in light (off
    # screen the same style paints it otherwise: the test asks for the bar of the style of the suite, which is the mark)
    from ogr_ui.themes import theme_color

    for base in ("windows11", "Fusion"):
        for name in THEMES:
            strongest, first = _chosen_row(base, name)
            assert strongest >= 3.0 and first == _rgb(theme_color("selection_mark", name)), (base, name)
    assert _chosen_row("windows11", "dark", program_style=False)[1] != _rgb(theme_color("selection_mark", "dark"))


def test_decision55_the_style_paints_a_chosen_row_also_when_the_style_beneath_paints_it_by_itself():
    # on Windows, «windows11» paints the chosen row of a list inside ``CE_ItemViewItem``, without asking for
    # ``PE_PanelItemViewItem`` (off screen it asks): the style of the suite paints it there too, the text in the colour
    # of a chosen row
    from ogr_ui.themes import theme_color
    from ogr_ui.themes.suite_style import SuiteStyle
    from PySide6.QtGui import QColor, QImage, QPainter, QPalette
    from PySide6.QtWidgets import QStyleOptionViewItem

    qapp()
    style = SuiteStyle(QStyleFactory.create("Fusion"))
    image = QImage(120, 24, QImage.Format.Format_RGB32)
    image.fill(QColor("#ffffff"))
    option = QStyleOptionViewItem()
    option.rect = QRect(0, 0, 120, 24)
    option.state = QStyle.StateFlag.State_Selected | QStyle.StateFlag.State_Enabled | QStyle.StateFlag.State_Active
    option.palette.setColor(QPalette.ColorRole.Highlight, QColor("#5b7398"))
    painter = QPainter(image)
    style.drawControl(QStyle.ControlElement.CE_ItemViewItem, option, painter, None)
    painter.end()
    assert image.pixelColor(1, 12).name() == theme_color("selection_mark", "light")
    assert image.pixelColor(60, 12).name() == "#5b7398"


def _tab_mark(theme_name: str) -> tuple[float, float, int, int]:
    """The strongest band of the active tab against the tab next to it, the same in the tab next to it against itself,
    and the heights of both."""

    with _look(theme_name, "Fusion"):
        page = QWidget()
        tabs = QTabWidget(page)
        tabs.addTab(QLabel(""), "")  # no text: off screen the letters are boxes, which would be a band
        tabs.addTab(QLabel(""), "")
        layout = QVBoxLayout(page)
        layout.addWidget(tabs)
        _shown(page, (240, 120))
        image = page.grab().toImage()
        bar = tabs.tabBar()
        origin = bar.mapTo(page, QPoint(0, 0))
        chosen, other = bar.tabRect(0).translated(origin), bar.tabRect(1).translated(origin)
        ground = _median(_pixels(image, other.adjusted(4, 4, -4, -4)))

        def strongest(rect):
            return max(contrast(_median(_pixels(image, QRect(rect.left() + 3, y, rect.width() - 6, 1))), ground)
                       for y in range(rect.top(), rect.bottom() + 1))

        found = strongest(chosen), strongest(other), bar.tabRect(0).height(), bar.tabRect(1).height()
        page.close()
    return found


def test_decision55_the_active_tab_has_a_mark_at_3_to_1_and_the_same_height():
    # RF-3: only its background changed, 1.24 (dark) and 1.27 (light) against the next tab; the mark is in the sheet
    # of OGR-GUI's theme since 0.2.7 (decision 61), the tab next to it has none and both are as high
    for name in THEMES:
        marked, plain, height, plain_height = _tab_mark(name)
        assert marked >= 3.0 > plain, (name, marked, plain)
        assert height == plain_height


def test_decision60_the_scheme_of_the_theme_is_told_by_ogr_gui_and_given_back():
    # RF-3 (the box of a check box, 1.34 in dark): OGR-GUI 0.2.6 tells Qt the scheme of the theme in ``apply_theme``
    # and gives it back with ``forget_color_scheme`` (its spec 013, its own tests); the copy of decision 55 (e) is gone
    # and the program goes through those two (spec 001, decision 60)
    import ogr_ui
    from ogr_ui import themes

    from ogr_infrablock.gui import theme

    assert tuple(int(p) for p in ogr_ui.__version__.split(".")[:3]) >= (0, 2, 6)
    assert not hasattr(theme, "_tell_scheme") and not hasattr(theme, "_scheme_is_ours")
    told = []
    applied, forget = themes.apply_theme, themes.forget_color_scheme
    themes.apply_theme = lambda app, name="light": told.append(("theme", app, name))
    themes.forget_color_scheme = lambda app=None: told.append(("forget", app))
    try:
        app = object()
        theme.apply(app, "dark")
        theme.apply(app, "nonsense")
        theme.forget_scheme(app)
    finally:
        themes.apply_theme, themes.forget_color_scheme = applied, forget
    assert told == [("theme", app, "dark"), ("theme", app, "nonsense"), ("forget", app)]


def test_decision55_the_style_is_put_at_start_once_and_the_tests_take_it_away():
    # OGR-GUI's style of the suite since 0.2.7 (decision 61), put by the program at start, not by ``apply_theme``
    from ogr_ui.themes.suite_style import installed

    from ogr_infrablock.gui.app import apply_saved_look, preferences

    with program():
        app = qapp()
        assert not installed(app)
        apply_saved_look(app, preferences())
        apply_saved_look(app, preferences())
        assert installed(app) and isinstance(app.style(), QStyle)
    assert not installed(qapp())


# ------------------------------------------------------------ T2: the status bar and a change of theme (RF-3, RF-4)

#: the background of the status bar in the sheets of OGR-GUI
BAR = {"light": "#e9e9e9", "dark": "#3a3a3a"}


def _sheet_colour(widget, key: str = "color"):
    found = re.search(r"(?<![-\w])%s:\s*(#[0-9a-fA-F]{6})" % key, widget.styleSheet())
    return _rgb(found.group(1)) if found else None


def test_decision55_the_labels_that_are_off_read_at_4_5_and_have_a_border():
    from ogr_ui import themes

    with program() as app:
        window = app.new_project()
        bar = window.statusBar()
        for name in THEMES:
            app.change_theme(name)
            for label in (bar.ortho, bar.osnap):
                assert not label.isChecked()
                text = _sheet_colour(label)
                assert contrast(text, _rgb(BAR[name])) >= 4.5, (name, label.text())
                assert "border: 1px solid" in label.styleSheet()
            # one that is on keeps OGR-GUI's look and is as large as one that is off
            size = bar.ortho.sizeHint()
            bar.ortho.setChecked(True)
            assert "#b9d7f7" in bar.ortho.styleSheet() and bar.ortho.sizeHint() == size
            bar.ortho.setChecked(False)
            assert _sheet_colour(bar.ortho) == _rgb({"light": "#444444", "dark": "#c8c8c8"}[name])
        assert themes.current_theme(qapp()) == "dark"


def _colours_of(window) -> dict:
    """Every colour written in the sheet of a widget of ``window``, by widget."""

    found = {}
    for widget in [window, *window.findChildren(QWidget)]:
        colours = re.findall(r"#[0-9a-fA-F]{6}", widget.styleSheet())
        if colours:
            found[widget] = {c.lower() for c in colours}
    return found


def test_decision56_a_change_of_theme_leaves_no_colour_of_the_other_in_an_open_window():
    # RF-4: the coordinates stayed in the colour of the theme before (1.27 on the new bar), with the separator and the
    # labels that are off
    from ogr_ui.themes import ROLE_COLORS

    from test_view3d_pages import _window

    with program() as app:
        window = _window(app)
        for key in ("stereonet", "wedges3d"):
            window.set_view(key)
        window.set_view_mode("perimeter")
        window.do_new_view_window()
        qapp().processEvents()
        for before, after in (("light", "dark"), ("dark", "light")):
            app.change_theme(before)
            qapp().processEvents()
            app.change_theme(after)
            qapp().processEvents()
            # the colours of the roles hold those of the labels that are off and of the marks (OGR-GUI 0.2.7)
            old = {c.lower() for c in ROLE_COLORS[before].values()} - {c.lower() for c in ROLE_COLORS[after].values()}
            stale = {type(w).__name__: c & old for w, c in _colours_of(window).items() if c & old}
            assert stale == {}, (after, stale)
            coordinates = window.statusBar().coord_label
            assert contrast(_sheet_colour(coordinates), _rgb(BAR[after])) >= 4.5


# ------------------------------------------------------------ T3: a datum of colour on the canvas (RF-3, decision 59)

def test_decision59_a_datum_of_colour_is_drawn_at_3_to_1_on_both_canvases_and_kept_when_it_has_it():
    from ogr_ui.themes import theme_color

    from ogr_infrablock.core.support.model import BOLT_COLOUR, SHOTCRETE_COLOUR
    from ogr_infrablock.core.views.model import ProbabilityDisplay
    from ogr_infrablock.gui.wedge_colours import shown_colour

    # the review: the blue of the bolts and of the bars, 2.49 on the dark canvas; the ochre, 2.32 on the light one
    for colour in (BOLT_COLOUR, SHOTCRETE_COLOUR, ProbabilityDisplay().colour, "#000000", "#ffffff", "#882255"):
        for name in THEMES:
            drawn = shown_colour(colour, name)
            assert contrast(_rgb(drawn), _rgb(theme_color("canvas_bg", name))) >= 3.0, (colour, name)
            if contrast(_rgb(colour), _rgb(theme_color("canvas_bg", name))) >= 3.0:
                assert drawn == colour.lower()
    assert shown_colour(BOLT_COLOUR, "light") == BOLT_COLOUR
    # the same hue, only lighter: the blue stays blue
    drawn = _rgb(shown_colour(BOLT_COLOUR, "dark"))
    assert drawn[2] > drawn[1] > drawn[0]


def test_decision59_the_bolts_and_the_bars_are_drawn_with_it_and_the_datum_does_not_change():
    from test_view3d_pages import _widget
    from test_view3d_support import _supported

    from ogr_infrablock.core.support.model import BOLT_COLOUR
    from ogr_infrablock.core.views.model import ProbabilityDisplay
    from ogr_infrablock.gui.probability_view import ProbabilityCanvas
    from ogr_infrablock.gui.wedge_colours import shown_colour

    with program() as app:
        window = _supported(app, shotcrete=False)
        app.change_theme("dark")
        qapp().processEvents()
        widget = _widget(window)
        bolts = [s for s in widget.data().segments if s.key.startswith("bolts")]
        assert bolts and {c for s in bolts for c in s.colours} == {shown_colour(BOLT_COLOUR, "dark")}
        assert window.document.project.section("support").bolt_properties[0].colour == BOLT_COLOUR
        view = ProbabilityCanvas()
        view.options = ProbabilityDisplay()
        assert view._colour().name() == shown_colour(view.options.colour, "dark") != view.options.colour
        # the perimeter designer: the pattern painted in the colour drawn, not in the datum's
        window.set_view_mode("perimeter")
        qapp().processEvents()
        image = window.view.grab().toImage()
        k = image.devicePixelRatio()
        seen = {image.pixelColor(x, y).name() for x in range(0, image.width(), 1) for y in range(0, image.height(), 2)}
        assert shown_colour(BOLT_COLOUR, "dark") in seen and BOLT_COLOUR not in seen, k


# ------------------------------------------------------------ T6: the names a new project starts with (RF-6)

def test_decision57_a_new_project_of_the_window_names_its_properties_in_its_language():
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = app.new_project()
        project = window.document.project
        assert project.section("joints").properties[0].name == "Propiedad de junta 1"
        assert project.section("support").bolt_properties[0].name == "Propiedad de bulón 1"
        assert not window.document.modified and not window.isWindowModified()


# ------------------------------------------------------------ T8: the status bar fits in 1280 px (RF-2)

def test_rf2_with_spanish_a_command_long_notes_and_a_long_message_the_window_fits_in_1280_px():
    # R01-28, RF-2: solved by the change of 2026-12-17 (decision 47, StatusLabel); measured in the window on Windows,
    # 1089 px with a command running. This keeps it: every text of the bar, as long as it gets
    from ogr_ui.i18n import set_language

    from ogr_infrablock.gui.section_commands import DrawSection
    from test_view3d_pages import _window

    with program() as app:
        set_language("es")
        window = _window(app)
        long = "Resultados probabilísticos sin calcular: Calcular (F9) los calcula · " * 8
        window.notes_label.setText(long)
        window.calc_label.setText(long)
        for key in ("joints", "wedges", "filter"):
            window.status_slot(key).setText(long)
        window.start_command(DrawSection(window))
        window.statusBar().showMessage(long, 5000)
        qapp().processEvents()
        assert window.minimumSizeHint().width() <= 1280
        window.end_command()
        qapp().processEvents()
        # the measure tells: one plain label with that text would ask for more
        plain = QLabel(long)
        window.statusBar().addPermanentWidget(plain)
        qapp().processEvents()
        assert window.minimumSizeHint().width() > 1280
        window.statusBar().removeWidget(plain)
