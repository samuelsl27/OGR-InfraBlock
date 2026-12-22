# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decisions 62 and 66 (Revision 01, R01-11, RF-1 and RF-7): where the window of a project opens, how big,
how the windows are put side by side, and where the file dialogs start.

Before: every project opened at 1100 × 700 in a corner, a window opened from a maximized one came out small and
nothing was remembered; the file dialogs started in Documents whatever the folder of the project."""

from __future__ import annotations

from pathlib import Path

from _gui import answers, folder, program, qapp
from PySide6.QtCore import QRect, Qt
from PySide6.QtTest import QTest

from ogr_ui import file_folders, window_places

from ogr_infrablock.gui import questions


def _activate(window) -> None:
    """What a click on the window does: it becomes the one used last (offscreen there is no window manager)."""

    window.activateWindow()
    window.app.used(window)
    qapp().processEvents()


# ------------------------------------------------------------ decision 62: the size and the place (RF-1)


def test_decision62_a_project_opened_from_a_maximized_window_opens_maximized():
    with program() as app:
        first = app.new_project()
        first.showMaximized()
        _activate(first)
        second = app.new_project()
        qapp().processEvents()
        assert second.isMaximized()


def test_decision62_from_a_normal_window_it_takes_its_size_a_little_down_and_right():
    with program() as app:
        first = app.new_project()
        first.resize(1300, 600)  # offscreen a new window cannot be narrower than ~1250 px (its status bar)
        first.move(20, 30)
        _activate(first)
        second = app.new_project()
        qapp().processEvents()
        assert second.size() == first.size() and not second.isMaximized()
        expected = window_places.cascaded(first.frameGeometry(), first.screen().availableGeometry())
        assert second.frameGeometry().topLeft() == expected


def test_decision62_the_window_used_last_is_followed_not_the_last_opened():
    with program() as app:
        first = app.new_project()
        first.resize(1300, 600)
        second = app.new_project()
        second.resize(1350, 650)
        _activate(first)
        third = app.new_project()
        assert third.size() == first.size()


def test_decision62_with_none_open_the_last_closed_comes_back_also_in_another_session():
    with program() as app:
        window = app.new_project()
        window.resize(1300, 600)
        window.move(40, 50)
        qapp().processEvents()
        window.closing_quietly = True
        window.close()
        qapp().processEvents()
        assert app.prefs.settings().value(window_places.GEOMETRY_KEY) is not None
        from ogr_infrablock.gui.app import InfraBlockApp

        later = InfraBlockApp(app.qapp, app.prefs)  # another session, the same preferences
        again = later.new_project()
        try:
            # offscreen the screen is 800 px wide: Qt brings a saved width inside it and the window takes its least
            # width; the height, inside the screen, comes back as it was (the first window of all is 700 high)
            assert again.height() == 600
        finally:
            again.closing_quietly = True
            again.close()


def test_decision62_the_first_window_of_all_is_at_least_as_big_as_before():
    with program() as app:
        window = app.new_project()
        assert window.width() >= 1100 and window.height() >= 700 or window.isMaximized()


# ------------------------------------------------------------ decision 62: Cascade and Tile (RF-1)


def _frames(windows) -> list[QRect]:
    qapp().processEvents()
    return [w.frameGeometry() for w in windows]


def _small(window):
    """The window as small as it can be: the status bar and the panels hidden (offscreen the screen is 800 px wide and
    the status bar alone asks for more)."""

    for key in ("show_status_bar", "show_axis_panel", "show_view_panel", "show_wedges_panel"):
        if window.actions_by_key[key].isChecked():
            window.actions_by_key[key].trigger()
    return window


def test_decision62_the_tiles_fit_the_screen_and_take_fewer_columns_when_a_window_cannot_be_that_narrow():
    from PySide6.QtCore import QSize

    from ogr_infrablock.gui.app import tiles

    screen = QRect(0, 0, 1920, 1040)
    assert tiles(2, screen, QSize(874, 568), True) == [QRect(0, 0, 960, 1040), QRect(960, 0, 960, 1040)]
    # three cannot be 640 px wide: two columns, the third below the first
    assert tiles(3, screen, QSize(874, 568), True) == [QRect(0, 0, 960, 520), QRect(960, 0, 960, 520),
                                                        QRect(0, 520, 960, 520)]
    assert tiles(2, screen, QSize(874, 400), False) == [QRect(0, 0, 1920, 520), QRect(0, 520, 1920, 520)]
    # three cannot be 346 px high: two rows, the third beside the first
    assert tiles(3, screen, QSize(874, 400), False) == [QRect(0, 0, 960, 520), QRect(0, 520, 960, 520),
                                                         QRect(960, 0, 960, 520)]


def test_decision62_tile_side_by_side_and_stacked_put_the_windows_without_overlapping_inside_the_screen():
    with program() as app:
        windows = [_small(app.new_project()) for _ in range(3)]
        windows[1].showMaximized()
        _activate(windows[0])
        available = windows[0].screen().availableGeometry()
        for key, side_by_side in (("tile_side_by_side", True), ("tile_stacked", False)):
            windows[0].actions_by_key[key].trigger()
            frames = _frames(windows)
            assert not any(w.isMaximized() for w in windows)
            assert all(available.contains(frame) for frame in frames), (key, frames, available)
            for a in range(3):
                for b in range(a + 1, 3):
                    assert not frames[a].intersects(frames[b]), (key, frames)
            lefts = [f.left() for f in frames]
            tops = [f.top() for f in frames]
            if side_by_side:
                assert lefts == sorted(lefts) and len(set(tops)) == 1
            else:
                assert tops == sorted(tops) and len(set(lefts)) == 1


def test_decision62_cascade_puts_each_window_down_and_right_of_the_one_before():
    with program() as app:
        windows = [_small(app.new_project()) for _ in range(3)]
        _activate(windows[2])
        windows[2].actions_by_key["cascade"].trigger()
        frames = _frames(windows)
        available = windows[0].screen().availableGeometry()
        step = window_places.CASCADE
        assert [f.topLeft().toTuple() for f in frames] == [
            (available.left() + k * step, available.top() + k * step) for k in range(3)]
        assert all(f.size() == frames[0].size() for f in frames) and all(available.contains(f) for f in frames)


def test_decision62_the_orders_of_window_are_in_its_menu_and_grey_with_one_project():
    with program() as app:
        window = app.new_project()
        window.menus["window"].aboutToShow.emit()
        entries = [a.data() for a in window.menus["window"].actions()]
        assert {"cascade", "tile_side_by_side", "tile_stacked"} <= set(entries)
        action = window.actions_by_key["tile_side_by_side"]
        assert not action.isEnabled() and action.statusTip() == "There is only one project open"
        app.new_project()
        assert action.isEnabled()


# ------------------------------------------------------------ decision 66: the folders of the file dialogs (RF-7)


def test_decision66_open_and_save_as_start_in_the_folder_of_a_saved_project():
    with program() as app, folder() as place:
        window = app.new_project()
        target = Path(place) / "inside" / "tunnel.ogrib"
        target.parent.mkdir()
        with answers(save_path=lambda w, name: str(target)):
            assert window.save(as_new=True)
        other = Path(place) / "elsewhere"
        other.mkdir()
        window._last_folder = None  # the last folder of this window forgotten: the project's comes next
        assert Path(file_folders.start_folder(window)) == target.parent


def test_decision66_a_new_window_starts_in_the_folder_used_last_in_the_program():
    with program() as app, folder() as place:
        window = app.new_project()
        target = Path(place) / "tunnel.ogrib"
        with answers(save_path=lambda w, name: str(target)):
            assert window.save(as_new=True)
        fresh = app.new_project()  # never saved: the folder used last in the program
        assert Path(file_folders.start_folder(fresh)) == Path(place)


def test_decision66_a_name_with_another_extension_is_written_with_ogrib_and_asks_before_replacing():
    with program() as app, folder() as place:
        chosen = Path(place) / "plan.dxf"
        chosen.write_text("0\nEOF\n")
        written = Path(place) / "plan.dxf.ogrib"
        written.write_text("{}")
        window = app.new_project()
        asked = []
        picked = lambda w, title, filters, name="", parent=None: (str(chosen), filters)  # noqa: E731
        before = file_folders.get_save_file_name
        questions.file_folders.get_save_file_name = picked
        try:
            with answers(ask_replace=lambda w, name: asked.append(name) or False):
                assert questions.save_path(window, "x") == ""
            assert asked == ["plan.dxf.ogrib"] and written.read_text() == "{}"
            with answers(ask_replace=lambda w, name: asked.append(name) or True):
                assert questions.save_path(window, "x") == str(written)
            written.unlink()
            with answers(ask_replace=lambda w, name: asked.append(name) or False):
                assert questions.save_path(window, "x") == str(written)  # nothing there: nothing asked
            assert asked == ["plan.dxf.ogrib", "plan.dxf.ogrib"] and chosen.read_text() == "0\nEOF\n"
        finally:
            questions.file_folders.get_save_file_name = before
