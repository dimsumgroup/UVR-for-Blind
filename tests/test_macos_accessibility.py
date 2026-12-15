"""Regression tests for macOS VoiceOver and full-keyboard Tab accessibility."""
from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QSlider, QVBoxLayout,
    QWidget,
)

from uvr6.ui import accessibility, windows
from uvr6.ui.panels.base import DisclosureBar
from uvr6.ui.waveform.view import RangeWaveformView, WaveformView
from uvr6.ui.widgets.common import ConsoleWidget, PathRow
from uvr6.ui.widgets.enhancements import EnhancementsButton, EnhancementsPopup
from uvr6.ui.widgets.form_grid import LabeledControl
from uvr6.ui.widgets.segmented import SegmentedControl


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance()
    if instance is None:
        instance = QApplication([])
    yield instance


def _send_key(target: QWidget, key: Qt.Key, modifiers: Qt.KeyboardModifiers = Qt.NoModifier) -> bool:
    event = QKeyEvent(QEvent.KeyPress, key, modifiers)
    return QApplication.sendEvent(target, event)


def test_mac_tab_navigation_reaches_all_controls_and_respects_roving_tabindex(app):
    win = QWidget()
    layout = QVBoxLayout(win)
    line = QLineEdit(win)
    btn = QPushButton("Run", win)
    btn.setFocusPolicy(Qt.TabFocus)
    combo = QComboBox(win)
    combo.addItems(["A", "B"])
    check = QCheckBox("Enable", win)
    slider = QSlider(Qt.Horizontal, win)
    seg = SegmentedControl([("sep", "Separation"), ("ens", "Ensemble"), ("tools", "Audio Tools")], parent=win)
    console = ConsoleWidget(win)
    disabled_btn = QPushButton("Disabled", win)
    disabled_btn.setEnabled(False)

    for w in (line, btn, combo, check, slider, seg, console, disabled_btn):
        layout.addWidget(w)

    win.resize(500, 400)
    win.show()
    app.processEvents()
    windows.order_tabs(win)

    expected = [line, btn, combo, check, slider, seg.button("sep"), console]

    # Walk forward through the entire chain using next_tab_widget
    visited = []
    current = line
    for _ in range(len(expected)):
        visited.append(current)
        nxt = accessibility.next_tab_widget(win, current, forward=True)
        assert nxt is not None
        current = nxt
    assert visited == expected
    assert current is line  # wraps back to the start
    assert disabled_btn not in visited

    # Walk backward with Shift+Tab logic
    prev = accessibility.next_tab_widget(win, line, forward=False)
    assert prev is console
    prev2 = accessibility.next_tab_widget(win, console, forward=False)
    assert prev2 is seg.button("sep")

    # Verify MacTabNavigation eventFilter drives focus changes directly
    nav = accessibility.MacTabNavigation(win)
    line.setFocus(Qt.TabFocusReason)
    app.processEvents()
    tab_ev = QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier)
    assert nav.eventFilter(line, tab_ev) is True
    assert QApplication.focusWidget() is btn

    backtab_ev = QKeyEvent(QEvent.KeyPress, Qt.Key_Backtab, Qt.ShiftModifier)
    assert nav.eventFilter(btn, backtab_ev) is True
    assert QApplication.focusWidget() is line

    # Ctrl+Tab must NOT be intercepted by MacTabNavigation
    ctrl_tab = QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.ControlModifier)
    assert nav.eventFilter(line, ctrl_tab) is False

    win.close()


def test_mac_tab_navigation_skips_editable_multiline_without_tab_changes_focus(app):
    win = QWidget()
    layout = QVBoxLayout(win)
    editor = QPlainTextEdit(win)
    editor.setReadOnly(False)
    editor.setTabChangesFocus(False)
    btn = QPushButton("Next", win)
    layout.addWidget(editor)
    layout.addWidget(btn)
    win.show()
    app.processEvents()

    nav = accessibility.MacTabNavigation(win)
    editor.setFocus(Qt.TabFocusReason)
    app.processEvents()
    tab_ev = QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier)
    assert nav.eventFilter(editor, tab_ev) is False

    # ConsoleWidget is read-only and has tabChangesFocus(True)
    console = ConsoleWidget(win)
    assert console.tabChangesFocus() is True
    win.close()


def test_mac_tab_navigation_reveals_widget_in_scroll_area(app):
    win = QWidget()
    outer = QVBoxLayout(win)
    scroll = QScrollArea(win)
    scroll.setFocusPolicy(Qt.NoFocus)
    scroll.setWidgetResizable(True)
    body = QWidget()
    bl = QVBoxLayout(body)
    top_btn = QPushButton("Top", body)
    bl.addWidget(top_btn)
    bl.addSpacing(500)
    bottom_btn = QPushButton("Bottom", body)
    bl.addWidget(bottom_btn)
    scroll.setWidget(body)
    outer.addWidget(scroll)
    win.resize(300, 150)
    win.show()
    app.processEvents()

    nav = accessibility.MacTabNavigation(win)
    top_btn.setFocus(Qt.TabFocusReason)
    app.processEvents()
    assert scroll.verticalScrollBar().value() == 0

    tab_ev = QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier)
    assert nav.eventFilter(top_btn, tab_ev) is True
    app.processEvents()
    assert QApplication.focusWidget() is bottom_btn
    assert scroll.verticalScrollBar().value() > 0
    win.close()


def test_path_row_keyboard_activation_and_accessible_name(app):
    row = PathRow("Select Input")
    row.show()
    app.processEvents()

    assert row.entry.accessibleName() == "Select Input"
    triggered = []
    row.entry_clicked.connect(lambda: triggered.append(True))

    row.entry.setFocus(Qt.TabFocusReason)
    app.processEvents()
    _send_key(row.entry, Qt.Key_Return)
    _send_key(row.entry, Qt.Key_Space)
    assert len(triggered) == 2
    row.close()


def test_disclosure_bar_accessible_state_and_announcement(app):
    accessibility.clear_announcements()
    accessibility.set_announcements_enabled(True)
    bar = DisclosureBar()
    bar.set_info("Roformer")
    bar.show()
    app.processEvents()

    assert "Advanced Controls" in bar.accessibleName()
    assert "Roformer" in bar.accessibleName()
    assert "collapsed" in bar.accessibleName().lower()

    bar.setChecked(True)
    app.processEvents()
    assert "expanded" in bar.accessibleName().lower()
    assert any("expanded" in msg.lower() for msg in accessibility.recent_announcements())

    bar.setChecked(False)
    app.processEvents()
    assert "collapsed" in bar.accessibleName().lower()
    assert any("collapsed" in msg.lower() for msg in accessibility.recent_announcements())
    bar.close()


def test_enhancements_button_assistive_click_focuses_popup_and_restores_focus(app):
    win = QWidget()
    layout = QVBoxLayout(win)
    btn = EnhancementsButton(win)
    layout.addWidget(btn)
    win.resize(300, 120)
    win.show()
    app.processEvents()

    import time
    from PySide6.QtWidgets import QLabel

    popup = EnhancementsPopup(win)
    combo = QComboBox(popup)
    combo.addItems(["Off", "On"])
    popup.set_boxes([LabeledControl(QLabel("TTA", popup), combo)])

    opened_flags = []
    btn.open_requested.connect(lambda by_kb: (opened_flags.append(by_kb), popup.open_at(btn, keyboard=by_kb)))

    if win.focusWidget() is not None:
        win.focusWidget().clearFocus()
    assert win.focusWidget() is None
    # Programmatic click() (as triggered by VoiceOver VO+Space / NSAccessibility pressAction)
    btn.click()
    app.processEvents()
    assert opened_flags == [True]
    assert popup.accessibleName() == "Inference Enhancements"
    assert QApplication.focusWidget() is combo

    popup.close()
    for _ in range(10):
        app.processEvents()
        if win.focusWidget() is btn:
            break
        time.sleep(0.01)
    assert win.focusWidget() is btn
    if win.isActiveWindow():
        assert QApplication.focusWidget() is btn
    win.close()


def test_waveform_accessible_description_and_seek_announcement(app):
    accessibility.clear_announcements()
    accessibility.set_announcements_enabled(True)

    wave = WaveformView()
    wave.set_name("Vocals")
    wave.set_duration(120.0)
    wave.show()
    app.processEvents()

    assert wave.accessibleName() == "Vocals"
    assert "0:00" in wave.accessibleDescription()
    assert "2:00" in wave.accessibleDescription()

    _send_key(wave, Qt.Key_Right)
    assert "0:05" in wave.accessibleDescription()
    assert "0:05" in accessibility.recent_announcements()

    rwave = RangeWaveformView()
    rwave.set_duration(100.0)
    rwave.set_range(10.0, 40.0)
    assert "0:10" in rwave.accessibleDescription()
    assert "0:40" in rwave.accessibleDescription()
    wave.close()
    rwave.close()


def test_announce_supports_assertive_politeness(app):
    accessibility.clear_announcements()
    accessibility.set_announcements_enabled(True)
    w = QWidget()
    assert accessibility.supports_announcements() is True
    assert accessibility.announce(w, "Processing failed", assertive=True) is True
    assert accessibility.recent_announcements()[-1] == "Processing failed"
    w.close()


def test_macos_menubar_creation_has_no_duplicate_shortcuts(app, tmp_path):
    from uvr6.app import build_context
    from uvr6.paths import AppPaths
    from uvr6.ui.main_window import MainWindow

    paths = AppPaths(models_dir=tmp_path / "models", user_data_dir=tmp_path / "user")
    paths.ensure_dirs()
    ctx = build_context(paths)
    win = MainWindow(ctx)
    win._install_macos_menubar(force=True)
    app.processEvents()

    expected_actions = {
        "select_input", "select_output", "input_manager", "results", "download_center",
        "settings", "workflow_separation", "workflow_ensemble", "workflow_tools",
        "advanced", "start", "stop", "context_help", "help_guide", "shortcuts",
    }
    assert expected_actions.issubset(set(win._mac_menu_actions))
    # Ensure menu bar actions do not register conflicting QKeySequences on top of MainWindow.shortcuts
    for act in win._mac_menu_actions.values():
        assert act.shortcut().isEmpty()
    win.close()
