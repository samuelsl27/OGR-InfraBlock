# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The OGR InfraBlock icon: windows, dialogs, taskbar (spec 001, decision 73).

The icon set is the suite's (OpenGeoRock icons, Block round 1, December 2026): a block of rock with a
tunnel, and a green wedge in its roof. Small sizes are not scaled down: the 16, 24 and 32 px files are their own
pixel-fitted masters, so the icon is built from every PNG and Qt picks the closest one instead of shrinking the
256 px drawing into a blur. ``ogr-infrablock.ico`` (Windows) and ``ogr-infrablock.svg`` (the master) travel with them
for the executable and the installers.
"""

from __future__ import annotations

import sys
from pathlib import Path

ICON_DIR = Path(__file__).parent / "icons" / "app"
SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512)
ICO = ICON_DIR / "ogr-infrablock.ico"
SVG = ICON_DIR / "ogr-infrablock.svg"

#: Windows groups taskbar buttons by this id; without one, the window is shown as python.exe, with Python's icon
#: instead of ours
APP_USER_MODEL_ID = "OpenGeoRock.OGRInfraBlock"


def icon_file(size: int) -> Path:
    return ICON_DIR / f"ogr-infrablock-{size}.png"


def app_icon():
    """The program icon, with one pixmap per drawn size."""

    from PySide6.QtCore import QSize
    from PySide6.QtGui import QIcon

    icon = QIcon()
    for size in SIZES:
        icon.addFile(str(icon_file(size)), QSize(size, size))
    return icon


def set_windows_app_id() -> bool:
    """Give the process its own taskbar identity on Windows (no-op elsewhere).

    Returns whether it was set; a failure only leaves Python's taskbar icon, so it never stops the program from
    starting."""

    if sys.platform != "win32":
        return False
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except (AttributeError, OSError):
        return False
    return True
