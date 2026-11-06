"""The live theme editor."""

from pathlib import Path

import pytest
from qtpy.compat import isalive
from qtpy.QtCore import QEvent
from qtpy.QtGui import QColor, QPalette
from qtpy.QtWidgets import QApplication, QInputDialog, QMessageBox, QPushButton

from bec_qthemes import apply_theme
from bec_qthemes._main import _SIGNATURE_PROPERTY
from bec_qthemes._theme_io import QSS_PATH, write_theme_xml
from bec_qthemes.editor import ThemeWidget


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_editor_changes_notify_theme_consumers(qapp, qtbot, tmp_path):
    apply_theme("dark")
    editor = ThemeWidget(themes_dir=Path(tmp_path))
    qtbot.addWidget(editor)
    editor.attach(target=None)
    primary = "#ff00ff"
    editor._set_var_value("PRIMARY", primary)
    with qtbot.waitSignal(qapp.theme.theme_changed, timeout=1000):
        editor.apply_theme()
    assert qapp.theme.color("PRIMARY") == QColor(primary)
    apply_theme("dark")
    assert qapp.theme.color("PRIMARY") != QColor(primary)


def test_editor_widget_target_leaves_global_theme_alone(qapp, qtbot, tmp_path):
    apply_theme("dark")
    palette_before = QApplication.palette().color(QPalette.Window).name()
    target = QPushButton()
    qtbot.addWidget(target)
    editor = ThemeWidget(themes_dir=Path(tmp_path))
    qtbot.addWidget(editor)
    editor.attach(target=target)
    index = editor.theme_combo.findText("light")
    editor.theme_combo.setCurrentIndex(index)
    assert target.styleSheet()
    assert QApplication.palette().color(QPalette.Window).name() == palette_before
    assert qapp.theme.theme == "dark"


def test_editor_file_watcher_goes_away_with_the_editor(qapp, qtbot, tmp_path):
    """A watcher outliving the editor fired into its deleted debounce timer."""
    editor = ThemeWidget(themes_dir=Path(tmp_path))
    watcher = editor._watcher
    assert watcher.parent() is editor
    editor.deleteLater()
    qapp.sendPostedEvents(None, QEvent.DeferredDelete)
    assert not isalive(watcher)


def test_editor_refuses_unsafe_names_and_asks_before_replacing(qapp, qtbot, tmp_path, monkeypatch):
    themes = tmp_path / "themes"
    editor = ThemeWidget(themes_dir=themes)
    qtbot.addWidget(editor)
    monkeypatch.setattr(QMessageBox, "warning", lambda *_: None)

    monkeypatch.setattr(QInputDialog, "getText", lambda *_, **__: ("../outside", True))
    editor._new_theme()
    assert not (tmp_path / "outside.xml").exists()

    (themes / "mine.xml").write_text("keep me")
    monkeypatch.setattr(QInputDialog, "getText", lambda *_, **__: ("mine", True))
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.No)
    editor._new_theme()
    assert (themes / "mine.xml").read_text() == "keep me"


def test_editor_invalidates_apply_theme_guard(qapp, qtbot, tmp_path, tmp_cache):
    apply_theme("dark")
    assert qapp.property(_SIGNATURE_PROPERTY) is not None

    editor = ThemeWidget(themes_dir=tmp_path / "editor_themes")
    qtbot.addWidget(editor)
    editor.apply_theme()
    assert qapp.property(_SIGNATURE_PROPERTY) is None

    apply_theme("dark")  # must actually re-apply, not be skipped
    assert qapp.property(_SIGNATURE_PROPERTY) is not None


def test_editor_honors_custom_themes_dir(qapp, qtbot, tmp_path, tmp_cache):
    custom_dir = tmp_path / "custom_themes"
    write_theme_xml(custom_dir / "mytheme.xml", "mytheme", {"BG": "#101010", "FG": "#eeeeee"})
    editor = ThemeWidget(themes_dir=custom_dir)
    qtbot.addWidget(editor)

    names = [editor.theme_combo.itemText(i) for i in range(editor.theme_combo.count())]
    assert "mytheme" in names
    package_root = str(QSS_PATH.parents[1])
    assert all(str(p).startswith((str(custom_dir), package_root)) for p in editor._theme_files), (
        "theme files must come from the custom dir or the built-in package themes"
    )
    assert len(editor._theme_files) == editor.theme_combo.count()


def test_editor_combo_refresh_preserves_selection(qapp, qtbot, tmp_path, tmp_cache):
    custom_dir = tmp_path / "custom_themes"
    write_theme_xml(custom_dir / "aaa.xml", "aaa", {"BG": "#101010", "FG": "#eeeeee"})
    write_theme_xml(custom_dir / "zzz.xml", "zzz", {"BG": "#fefefe", "FG": "#111111"})
    editor = ThemeWidget(themes_dir=custom_dir)
    qtbot.addWidget(editor)

    editor.theme_combo.setCurrentIndex(editor.theme_combo.count() - 1)
    selected_path = editor._theme_files[editor.theme_combo.currentIndex()]

    # New file appears (sorts before the selection) and the list refreshes
    write_theme_xml(custom_dir / "mmm.xml", "mmm", {"BG": "#202020", "FG": "#dddddd"})
    editor._load_themes_into_combo(keep_selection=True)

    assert editor._theme_files[editor.theme_combo.currentIndex()] == selected_path
    assert len(editor._theme_files) == editor.theme_combo.count()
