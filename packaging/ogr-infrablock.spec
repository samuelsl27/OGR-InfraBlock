# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
# PyInstaller spec of OGR InfraBlock (spec 016). Run it through packaging/build.py,
# which sets OGR_INFRABLOCK_ICON and checks the result. One folder (onedir): Qt and
# PySide6 stay as separate, replaceable shared libraries (LGPL-3). As OGR Slip2D's
# (its spec 011) and OGR SupraBlock's (its spec 021).
# -*- mode: python -*-

import importlib.util
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

_spec = importlib.util.spec_from_file_location("ogr_infrablock_build", Path(SPECPATH) / "build.py")
ogr_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ogr_build)

ROOT = ogr_build.ROOT
NAME = ogr_build.exe_name()
ICON = os.environ.get("OGR_INFRABLOCK_ICON") or None
VERSION = ogr_build.version()

# Never imported by the window: the MCP server is installed with pip (spec 016, «Fuera de alcance»), the test
# machinery, and libraries some hooks drag in.
EXCLUDES = ["tkinter", "mcp", "ogr_infrablock.mcp_server", "ogr_coreblock.testing", "ogr_coreblock.automation.mcp",
            "ezdxf", "pytest", "IPython", "jupyter_client", "ipywidgets", "trame", "PyQt5", "PyQt6", "PySide2",
            "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
            "PySide6.QtWebChannel", "PySide6.QtQuick", "PySide6.QtQml", "PySide6.Qt3DCore", "PySide6.QtMultimedia",
            "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtGraphs", "PySide6.QtPdf",
            "PySide6.QtPdfWidgets"]


def _ours(name: str) -> bool:
    return not any(name == e or name.startswith(e + ".") for e in EXCLUDES)


# Imported by name at run time, which PyInstaller does not follow: the 3D views and the editors of OGR-CoreBlock, the
# dictionaries and the functions the processes of the group look up (``core/processes.py``). The whole of the three
# packages of the suite, then, but what is excluded above. And ``pyvistaqt``, which ``ogr_coreblock.ui`` looks for
# (``find_spec``) before anything imports it: without it the window does not open (OGR SupraBlock, its spec 021).
HIDDEN = [name for package in ("ogr_infrablock", "ogr_coreblock", "ogr_ui")
          for name in collect_submodules(package) if _ours(name)] + collect_submodules("pyvistaqt")

a = Analysis(
    [str(Path(SPECPATH) / "launcher.py")],
    pathex=[str(ROOT)],
    datas=[(str(path), folder) for path, folder in ogr_build.package_data_files()],
    hiddenimports=HIDDEN,
    excludes=EXCLUDES,
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name=NAME, console=False, icon=ICON,
          upx=False, debug=False, strip=False)
coll = COLLECT(exe, a.binaries, a.datas, name=NAME, upx=False, strip=False)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{ogr_build.APP_NAME}.app",
        icon=ICON,
        bundle_identifier=ogr_build.BUNDLE_ID,
        version=VERSION,
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "LSMinimumSystemVersion": ogr_build.MACOS_MINIMUM,
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": "© 2026 Samuel Sáez López — AGPL-3.0-or-later",
            # spec 016 RF-8: .ogrib opens with the program, with its icon
            "CFBundleDocumentTypes": [{
                "CFBundleTypeName": "OGR InfraBlock project",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Owner",
                "CFBundleTypeIconFile": "ogr-infrablock.icns",
                "LSItemContentTypes": [ogr_build.UTI],
            }],
            "UTExportedTypeDeclarations": [{
                "UTTypeIdentifier": ogr_build.UTI,
                "UTTypeDescription": "OGR InfraBlock project",
                "UTTypeConformsTo": ["public.json", "public.data"],
                "UTTypeIconFile": "ogr-infrablock.icns",
                "UTTypeTagSpecification": {"public.filename-extension": ["ogrib"]},
            }],
        },
    )
