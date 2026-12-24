# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 73: the program icon (windows, dialogs, taskbar) from the suite's icon set."""

from __future__ import annotations

import struct
import sys
import tomllib

from _gui import program, qapp
from _shared import ROOT


def test_decision73_the_icon_files_are_the_suite_set():
    """Every size, the Windows .ico and the master SVG are in the package, each the size it says."""

    qapp()
    from PySide6.QtGui import QPixmap

    from ogr_infrablock.gui.app_icon import ICO, SIZES, SVG, icon_file

    assert SIZES == (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512)
    for size in SIZES:
        path = icon_file(size)
        head = path.read_bytes()[:24]
        assert head[:8] == b"\x89PNG\r\n\x1a\n", path
        assert struct.unpack(">II", head[16:24]) == (size, size), path
        drawn = QPixmap(str(path))
        assert (drawn.width(), drawn.height()) == (size, size), path  # and Qt reads it
    assert not QPixmap(str(ICO)).isNull() and not QPixmap(str(SVG)).isNull()
    ico = ICO.read_bytes()
    assert ico[:4] == b"\x00\x00\x01\x00" and struct.unpack("<H", ico[4:6])[0] >= 4  # an ICONDIR with several sizes
    assert SVG.read_text(encoding="utf-8").lstrip().startswith("<svg")


def test_decision73_an_installed_copy_carries_them():
    """The package data of pyproject.toml takes every file of the set."""

    from ogr_infrablock.gui.app_icon import ICON_DIR

    patterns = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["setuptools"][
        "package-data"]["ogr_infrablock"]
    base = ROOT / "ogr_infrablock"
    packaged = {p for pattern in patterns for p in base.glob(pattern)}
    assert set(ICON_DIR.iterdir()) <= packaged


def test_decision73_small_sizes_use_their_own_masters():
    """At 16, 24 and 32 px Qt draws the pixel-fitted file, not the 256 px drawing shrunk."""

    qapp()
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QImage, QPixmap

    from ogr_infrablock.gui.app_icon import app_icon, icon_file

    icon = app_icon()
    assert not icon.isNull()
    assert {(16, 16), (24, 24), (32, 32), (256, 256)} <= {(s.width(), s.height()) for s in icon.availableSizes()}
    for size in (16, 24, 32):
        drawn = icon.pixmap(QSize(size, size)).toImage().convertToFormat(QImage.Format.Format_ARGB32)
        # through QPixmap, as the icon does: a raw QImage can differ by the rounding of premultiplied alpha
        master = QPixmap(str(icon_file(size))).toImage().convertToFormat(QImage.Format.Format_ARGB32)
        assert drawn == master, size
    # and the shrunk drawing would not be the same picture (the masters are their own)
    big = QPixmap(str(icon_file(256))).scaled(16, 16).toImage().convertToFormat(QImage.Format.Format_ARGB32)
    assert big != icon.pixmap(QSize(16, 16)).toImage().convertToFormat(QImage.Format.Format_ARGB32)


def test_decision73_the_application_and_every_window_have_the_icon():
    """The application, a project window, its window of views, a dialog and a window without a parent show the program's
    icon; the windows of the program carry it themselves, not only through the application."""

    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QDialog, QWidget

    from ogr_infrablock.gui.app_icon import app_icon

    with program() as app:
        window = app.new_project()
        views = window.do_new_view_window()
        dialog, orphan = QDialog(window), QWidget()
        try:
            for shown in (qapp(), window, views, dialog, orphan):
                icon = shown.windowIcon()
                assert not icon.isNull(), shown
                assert {16, 24, 32, 256} <= {s.width() for s in icon.availableSizes()}, shown
                assert icon.pixmap(32).toImage() == app_icon().pixmap(32).toImage(), shown
            for own in (window, views):
                assert own.testAttribute(Qt.WidgetAttribute.WA_SetWindowIcon), own
        finally:
            dialog.deleteLater()
            orphan.deleteLater()


def test_decision73_the_taskbar_identity_is_set_before_the_first_window():
    """``__main__`` gives the process its own taskbar id on Windows before any window; elsewhere it does nothing
    and says so."""

    source = (ROOT / "ogr_infrablock" / "__main__.py").read_text(encoding="utf-8")
    assert source.index("set_windows_app_id()") < source.index("QApplication([sys.argv[0]])")

    from ogr_infrablock.gui import app_icon as module

    assert module.APP_USER_MODEL_ID == "OpenGeoRock.OGRInfraBlock"
    assert module.set_windows_app_id() is (sys.platform == "win32")
