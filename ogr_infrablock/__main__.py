# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""``python -m ogr_infrablock [files…]``: open the program (spec 001, RF-5, RF-13, RF-14, RF-33), with the channel of
the MCP server (spec 015, RF-9).

With the program already open for this user, the files (or a new project, with none) go to it and
this process ends (RF-14). Otherwise: the language and the theme of the last session, then the files
given or the default project (RF-5).

``OGR_INFRABLOCK_QUIT_AFTER_SHOW`` (tests only): quit as soon as the first window is shown and print
the seconds since the start, for the timing test of the start (plan, «Rendimiento»).
"""

from __future__ import annotations

import os
import sys
import time

STARTED = time.perf_counter()


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    files = [a for a in args if not a.startswith("-")]

    from ogr_infrablock.gui.app_icon import set_windows_app_id

    set_windows_app_id()  # spec 001, decision 73: before the first window, so the taskbar groups them as ours

    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from ogr_infrablock.gui import single_instance
    from ogr_infrablock.gui.app import InfraBlockApp, apply_saved_look, preferences
    from ogr_infrablock.i18n import install

    qapp = QApplication.instance() or QApplication([sys.argv[0]])
    quit_after_show = bool(os.environ.get("OGR_INFRABLOCK_QUIT_AFTER_SHOW"))
    if not quit_after_show and single_instance.forward(files):
        return 0
    install()
    prefs = preferences()
    apply_saved_look(qapp, prefs)
    app = InfraBlockApp(qapp, prefs)
    server = single_instance.Server(lambda paths: app.open_paths(paths) if paths else app.new_project())
    bridge = None
    if not quit_after_show:
        server.listen()
        # spec 015, RF-9: the channel of the MCP server, while the window is open (OGR-CoreBlock's, decision 48)
        from ogr_infrablock.gui.agent_bridge import agent_bridge

        bridge = agent_bridge(app)
        try:
            bridge.start()
        except OSError:
            bridge = None  # the program works without it: the MCP server acts on its own projects
    shown = app.open_paths(files) if files else []
    if not shown:
        app.new_project()
    if quit_after_show:
        qapp.processEvents()
        print(f"shown after {time.perf_counter() - STARTED:.3f} s", flush=True)
        QTimer.singleShot(0, qapp.quit)
    code = qapp.exec()
    server.close()
    if bridge is not None:
        bridge.close()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
