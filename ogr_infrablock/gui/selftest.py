# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Self-test of an installed or frozen OGR InfraBlock (spec 016, RF-15).

    OGR InfraBlock.exe --self-test REPORT.json        (or: python -m ogr_infrablock --self-test ...)

Without a screen, it checks what a frozen program can lose on the way:

* ``wedges``: two closed forms (rule 1: not what the program prints today). Under the flat roof of a 5 m wide square
  tunnel, three joints of dip 60° 120° apart leave a pyramid of equilateral base: V = (√3/4)·5²·h/3 with
  h = 5·tan 60°/(2√3), which falls (FS 0). And a wedge that slides on one joint without cohesion has
  FS = tan φ / tan β (Hoek and Bray, 1981);
* ``processes``: a probabilistic analysis in two processes gives, bit for bit, what it gives in this one (spec 012; a
  frozen program has to start its processes itself);
* ``project``: a project saved in a folder with spaces and an accent opens again with its results (spec 001);
* ``icons``: the icon set (spec 001, decision 73);
* ``window``: Qt's Spanish catalogue loads, and a project window opens, draws its 3D view (VTK) and closes; on a
  computer without OpenGL 3.2 the view says it cannot draw (RF-18);
* ``report``: the report of the default project is written as a PDF (spec 014).

It writes a JSON report and returns 0 when every check passes, 1 when one fails. The settings go to a temporary folder
(``OGR_SETTINGS_DIR``), so the user's are not touched.
"""

from __future__ import annotations

import json
import math
import os
import platform
import shutil
import sys
import tempfile
import traceback
from dataclasses import replace
from pathlib import Path
from typing import Callable

SAMPLES = 40
DIP, FRICTION = 60.0, 35.0


def _project(section, directions, trend: float):
    """The default project with this section, three joints of dip :data:`DIP` without cohesion, a horizontal axis and
    no end wedges."""

    from ogr_infrablock.core.joints.model import Joint, JointProperty, Joints, _default_parameters
    from ogr_infrablock.core.project.model import default_project
    from ogr_infrablock.core.section.model import section_of

    prop = JointProperty("p1", "p1", parameters={**_default_parameters(), "mohr_coulomb": (0.0, FRICTION, 0.0)})
    joints = Joints(tuple(Joint(DIP, float(d), "p1") for d in directions), (1, 2, 3), (prop,))
    project = default_project("metric_kpa")
    excavation = replace(project.section("excavation"), trend=trend, plunge=0.0)
    project = (project.with_section("section", section_of(section)).with_section("excavation", excavation)
               .with_section("joints", joints))
    return project.with_section("analysis", replace(project.section("analysis"), end_wedges=False))


def _sliding():
    """A 10 × 8 m tunnel towards 045: its upper left wedge slides on one joint."""

    return _project(((0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0)), (30, 150, 270), 45.0)


def _check_wedges() -> str:
    from ogr_infrablock.core.wedges.compute import compute_wedges

    square = _project(((-2.5, 0.0), (2.5, 0.0), (2.5, 5.0), (-2.5, 5.0)), (180, 60, 300), 0.0)
    falling = [w for w in compute_wedges(square).data()["wedges"] if w["mode"] == "falling"]
    volume = math.sqrt(3.0) / 4.0 * 25.0 * (5.0 * math.tan(math.radians(DIP)) / (2.0 * math.sqrt(3.0))) / 3.0
    if len(falling) != 1 or not math.isclose(falling[0]["volume"], volume, rel_tol=1e-9) or falling[0]["fs"] != 0.0:
        raise AssertionError(f"roof wedges {[(w['volume'], w['fs']) for w in falling]}, not V = {volume:.4f}, FS = 0")
    sliding = [w for w in compute_wedges(_sliding()).data()["wedges"] if w["mode"] == "sliding_one"]
    fs = math.tan(math.radians(FRICTION)) / math.tan(math.radians(DIP))
    if not sliding or not all(math.isclose(w["fs"], fs, rel_tol=1e-9) for w in sliding):
        raise AssertionError(f"sliding on one joint {[w['fs'] for w in sliding]}, not FS = {fs:.4f}")
    return f"V = {falling[0]['volume']:.4f} m³, falling; FS = {sliding[0]['fs']:.4f}, sliding on one joint"


def _check_processes() -> str:
    from ogr_infrablock.core.probabilistic import engine
    from ogr_infrablock.core.probabilistic.model import Dist

    project = _sliding()
    joints = project.section("joints")
    prop = replace(joints.properties[0], distributions={"friction_angle": Dist("normal", 5.0, 15.0, 15.0)})
    project = project.with_section("joints", replace(joints, properties=(prop,)))
    project = project.with_section("probabilistic", replace(project.section("probabilistic"), samples=SAMPLES))
    groups = []
    kept = engine._in_processes

    def watched(*arguments):
        groups.append(kept(*arguments))
        return groups[-1]

    engine._in_processes = watched
    try:
        parallel = engine.run(project, workers=2)
    finally:
        engine._in_processes = kept
    series = engine.run(project, workers=1)
    if not groups or groups[0].opened < 1 or groups[0].lost or groups[0].left or groups[0].alone:
        raise AssertionError(f"the processes did not compute the samples: {groups}, {parallel.get('notes')}")
    if json.dumps(parallel, default=str) != json.dumps(series, default=str):
        raise AssertionError("the samples in processes differ from those in this one")
    return f"{SAMPLES} samples in {groups[0].opened} processes, the same as in one"


def _check_project() -> str:
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace

    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-self-test-"))
    try:
        path = save_project(folder / "Túnel de prueba ñ.ogrib")
        found = call(Workspace(auto_compute=False), "project_open", path=str(path))
        if found["results"]["wedges"]["state"] != "current":
            raise AssertionError(f"the saved wedges open {found['results']['wedges']['state']}")
        if not call(Workspace(), "project_validate", path=str(path))["valid"]:
            raise AssertionError(f"{path.name} is not valid")
        return f"{path.name}, {path.stat().st_size} bytes"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def save_project(path: Path) -> Path:
    """The default project, computed, in ``path`` (also for ``packaging/check_installers.py``)."""

    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace

    workspace = Workspace(auto_compute=False)
    pid = call(workspace, "project_new", compute=True)["project_id"]
    call(workspace, "project_save", project_id=pid, path=str(path))
    return path


def _check_icons() -> str:
    from ogr_infrablock.gui.app_icon import ICO, SIZES, SVG, app_icon, icon_file

    files = [icon_file(size) for size in SIZES] + [ICO, SVG]
    missing = [str(f) for f in files if not f.is_file()]
    if missing:
        raise AssertionError("missing: " + ", ".join(missing))
    sizes = sorted(s.width() for s in app_icon().availableSizes())
    if sizes != sorted(SIZES):
        raise AssertionError(f"the icon has the sizes {sizes}")
    return f"{len(files)} files"


def _open_window():
    from PySide6.QtWidgets import QApplication

    from ogr_infrablock.gui.app import InfraBlockApp, preferences
    from ogr_infrablock.i18n import install

    install()
    window = InfraBlockApp(QApplication.instance(), preferences()).new_project()
    window.show()
    window.recompute()
    QApplication.processEvents()
    return window


def _close_window(window) -> None:
    from PySide6.QtWidgets import QApplication

    window.closing_quietly = True
    window.close()
    window.deleteLater()
    QApplication.processEvents()


def _check_window() -> str:
    from PySide6.QtCore import QLibraryInfo, QTranslator
    from PySide6.QtWidgets import QApplication

    # Qt's own texts in Spanish come from qtbase_es.qm, a file a freeze can leave out
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if not QTranslator().load("qtbase_es", folder):
        raise AssertionError(f"Qt's Spanish catalogue qtbase_es is not in {folder}")
    window = _open_window()
    try:
        title = window.windowTitle()
        if window.windowIcon().isNull():
            raise AssertionError("the window has no icon")
        if not window.set_view("wedges3d"):
            raise AssertionError(f"the 3D view cannot be shown: {window.view_reasons().get('wedges3d')}")
        QApplication.processEvents()
        canvas = window.pages["wedges3d"].views[0].canvas
        from ogr_coreblock.ui.view3d.scene import rendering_available, rendering_reason

        if not rendering_available():  # RF-18: a computer without OpenGL 3.2; the view says so instead of drawing
            if "OpenGL 3.2" not in canvas.message():
                raise AssertionError("no OpenGL 3.2 here, and the 3D view does not say so")
            return f"{title!r}, 3D view loaded, not drawn: no OpenGL 3.2 here ({rendering_reason()})"
        picture = canvas.render_image(320, 240)
        if picture.isNull() or len({picture.pixel(x, y) for x in range(0, 320, 16) for y in range(0, 240, 16)}) < 2:
            raise AssertionError("the 3D view drew an empty picture")
        return f"{title!r}, 3D view {picture.width()}x{picture.height()}"
    finally:
        _close_window(window)


def _check_report() -> str:
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-self-test-"))
    window = _open_window()
    try:
        path = folder / "Informe ñ.pdf"
        if not window.save_report(str(path)):
            raise AssertionError(f"the report was not saved: {window.statusBar().currentMessage()}")
        data = path.read_bytes()
        if not data.startswith(b"%PDF") or len(data) < 5000:
            raise AssertionError(f"{path.name} is not the report ({len(data)} bytes)")
        return f"PDF, {len(data)} bytes"
    finally:
        _close_window(window)
        shutil.rmtree(folder, ignore_errors=True)


CHECKS: tuple[tuple[str, Callable[[], str]], ...] = (
    ("wedges", _check_wedges), ("processes", _check_processes), ("project", _check_project), ("icons", _check_icons),
    ("window", _check_window), ("report", _check_report),
)


def run_self_test(report_path: str | os.PathLike, isolate_settings: bool = True) -> int:
    """Run every check, write the JSON report to ``report_path`` and return 0 (all pass) or 1."""

    from PySide6.QtWidgets import QApplication

    from ogr_infrablock import __version__

    if isolate_settings:  # the user's preferences are not read nor written (ogr_ui.user_prefs)
        os.environ["OGR_SETTINGS_DIR"] = tempfile.mkdtemp(prefix="ogr-infrablock-self-test-settings-")
    _app = QApplication.instance() or QApplication([sys.argv[0]])  # noqa: F841 - kept alive while checking
    checks = []
    for name, check in CHECKS:
        try:
            checks.append({"name": name, "ok": True, "detail": check()})
        except Exception as exc:  # noqa: BLE001 - one failed check must not hide the others
            checks.append({"name": name, "ok": False, "detail": f"{type(exc).__name__}: {exc}",
                           "traceback": traceback.format_exc()})
    report = {
        "ok": all(c["ok"] for c in checks),
        "version": __version__,
        "frozen": bool(getattr(sys, "frozen", False)),
        "executable": sys.executable,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "checks": checks,
    }
    Path(report_path).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if report["ok"] else 1


def self_test_main(report_path: str) -> int:
    """Entry point of ``--self-test``: no screen, isolated settings, one line on stdout when there is one."""

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    code = run_self_test(report_path)
    if sys.stdout is not None:  # a windowed executable has no console
        print(f"OGR InfraBlock self-test: {'passed' if code == 0 else 'FAILED'} ({report_path})")
    return code
