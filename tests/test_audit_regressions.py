"""Regression tests for the findings of the repository audit."""

from pathlib import Path

import pytest
from qtpy.compat import isalive
from qtpy.QtCore import QEvent, Qt
from qtpy.QtGui import QColor, QPalette
from qtpy.QtWidgets import (
    QApplication,
    QInputDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTabWidget,
    QToolButton,
    QWidget,
)

from bec_qthemes import apply_theme
from bec_qthemes._derive import contrast_ratio
from bec_qthemes._template import filter as template_filter
from bec_qthemes._theme import parse_color
from bec_qthemes._theme_io import THEMES_PATH
from bec_qthemes.editor import ThemeWidget


def test_translucent_tokens_are_exposed_as_colors(qapp):
    apply_theme("dark")
    hover = qapp.theme.color("HOVER_BG", "#123456")
    assert hover.name() != "#123456"
    assert 0 < hover.alpha() < 255


@pytest.mark.parametrize(
    "text, alpha",
    [("rgba(1, 2, 3, 50%)", 128), ("rgba(1, 2, 3, 0.5)", 128), ("rgba(1, 2, 3, 128)", 128)],
)
def test_parse_color_understands_qss_alpha(text, alpha):
    color = parse_color(text)
    assert (color.red(), color.green(), color.blue()) == (1, 2, 3)
    assert abs(color.alpha() - alpha) <= 1


def test_plain_plot_widget_follows_theme_switch(qapp, qtbot):
    pg = pytest.importorskip("pyqtgraph")
    apply_theme("dark")
    widget = pg.PlotWidget()
    qtbot.addWidget(widget)
    widget.setTitle("title")
    widget.show()
    apply_theme("light")
    assert widget.backgroundBrush().color().name() == pg.getConfigOption("background")
    assert widget.getAxis("left").pen().color().name() == qapp.theme.color("PLOT_AXIS").name()
    apply_theme("dark")
    assert widget.backgroundBrush().color().name() == pg.getConfigOption("background")


def test_palette_sets_the_accent_role(qapp):
    apply_theme("dark")
    role = getattr(QPalette, "Accent", None)
    if role is None:
        pytest.skip("Qt without QPalette.Accent")
    assert qapp.palette().color(role).name() == qapp.theme.color("PRIMARY").name()


def test_icon_files_are_written_atomically(tmp_path, monkeypatch):
    target = tmp_path / "sub" / "icon.svg"
    template_filter._write_atomic(target, "<svg/>")
    assert target.read_text() == "<svg/>"
    assert [path.name for path in target.parent.iterdir()] == ["icon.svg"]

    def fail(*_):
        raise OSError("disk full")

    monkeypatch.setattr(template_filter.os, "replace", fail)
    with pytest.raises(OSError):
        template_filter._write_atomic(target, "<svg>new</svg>")
    assert target.read_text() == "<svg/>"
    assert [path.name for path in target.parent.iterdir()] == ["icon.svg"]


def test_bad_rotate_argument_returns_empty_url():
    assert template_filter.material_icon_url("home", rotate="x") == ""


def test_apply_theme_accepts_a_path_string(qapp):
    apply_theme(str(THEMES_PATH / "light.xml"))
    assert qapp.theme.theme == "light"
    apply_theme("dark")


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


def test_disabled_default_button_looks_disabled(qapp, qtbot):
    apply_theme("dark")
    button = QPushButton("Start")
    qtbot.addWidget(button)
    button.setDefault(True)
    button.setEnabled(False)
    button.resize(80, 30)
    pixel = button.grab().toImage().pixelColor(8, 15)
    assert pixel.name() == qapp.theme.color("DISABLED_BG").name()


def test_tabs_and_tables_keep_their_forced_properties(qapp, qtbot):
    apply_theme("dark")
    tabs = QTabWidget()
    table = QTableWidget(2, 2)
    qtbot.addWidget(tabs)
    qtbot.addWidget(table)
    tabs.addTab(QWidget(), "one")
    tabs.show()
    table.show()
    qtbot.waitExposed(tabs)
    assert tabs.tabBar().documentMode()
    assert table.alternatingRowColors()
    assert not table.showGrid()


def test_editor_file_watcher_goes_away_with_the_editor(qapp, qtbot, tmp_path):
    """A watcher outliving the editor fired into its deleted debounce timer."""
    editor = ThemeWidget(themes_dir=Path(tmp_path))
    watcher = editor._watcher
    assert watcher.parent() is editor
    editor.deleteLater()
    qapp.sendPostedEvents(None, QEvent.DeferredDelete)
    assert not isalive(watcher)


def test_changing_a_returned_color_does_not_change_the_theme(qapp):
    apply_theme("dark")
    theme = qapp.theme
    theme.color("FG").setAlpha(10)
    theme.accent_colors.success.setAlpha(10)
    theme.colors["PRIMARY"].setAlpha(10)
    assert theme.color("FG").alpha() == 255
    assert theme.accent_colors.success.alpha() == 255
    assert theme.color("PRIMARY").alpha() == 255


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_link_text_is_readable(qapp, theme):
    apply_theme(theme)
    palette = qapp.palette()
    assert contrast_ratio(palette.color(QPalette.Link), palette.color(QPalette.Base)) >= 4.5
    apply_theme("dark")


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_placeholder_text_is_readable(qapp, theme):
    apply_theme(theme)
    palette = qapp.palette()
    ratio = contrast_ratio(palette.color(QPalette.PlaceholderText), palette.color(QPalette.Base))
    assert ratio >= 4.5
    apply_theme("dark")


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize("accent", ["ACCENT_WARNING", "ACCENT_EMERGENCY", "ACCENT_SUCCESS"])
def test_accent_text_is_readable(qapp, theme, accent):
    apply_theme(theme)
    colors = qapp.theme
    for surface in ("BG", "CARD_BG"):
        assert contrast_ratio(colors.color(accent), colors.color(surface)) >= 4.5
    apply_theme("dark")


def _focused_edge_color(qapp, qtbot, widget):
    qtbot.addWidget(widget)
    widget.resize(120, 40)
    widget.show()
    qtbot.waitExposed(widget)
    widget.setFocus()
    qtbot.waitUntil(widget.hasFocus, timeout=1000)
    qapp.processEvents()
    image = widget.grab().toImage()
    return image.pixelColor(0, image.height() // 2).name()


def test_read_only_fields_show_the_focus_ring(qapp, qtbot):
    apply_theme("dark")
    edit = QLineEdit("value")
    edit.setReadOnly(True)
    assert _focused_edge_color(qapp, qtbot, edit) == qapp.theme.color("FOCUS_RING").name()


@pytest.mark.parametrize(
    "variant, token",
    [
        ("outline", "FOCUS_RING"),
        ("ghost", "FOCUS_RING"),
        ("primary", "FOCUS_RING_FILLED"),
        ("danger", "DANGER_FOCUS"),
        ("success", "SUCCESS_FOCUS"),
    ],
)
def test_tool_button_variants_show_focus(qapp, qtbot, variant, token):
    apply_theme("dark")
    button = QToolButton()
    button.setFocusPolicy(Qt.StrongFocus)
    button.setProperty("variant", variant)
    assert _focused_edge_color(qapp, qtbot, button) == qapp.theme.color(token).name()


def test_failed_render_leaves_the_running_theme_intact(qapp, tmp_path):
    apply_theme("dark")
    window_color = qapp.palette().color(QPalette.Window).name()
    broken = tmp_path / "broken.qss"
    broken.write_text("QWidget { color: {{ NOT_A_TOKEN }}; }")
    with pytest.raises(ValueError):
        apply_theme("light", qss_template_path=broken)
    assert qapp.property("theme") == "dark"
    assert qapp.palette().color(QPalette.Window).name() == window_color


def test_icons_survive_an_unwritable_cache(tmp_path, tmp_cache, monkeypatch):
    real_write = template_filter._write_atomic
    fallback = tmp_path / "fallback"

    def write(path, text):
        if fallback not in path.parents:
            raise PermissionError("read-only file system")
        real_write(path, text)

    monkeypatch.setattr(template_filter, "_write_atomic", write)
    monkeypatch.setattr(template_filter, "_fallback_cache_dir", lambda: fallback, raising=False)
    url = template_filter.material_icon_url("home", color="#ff0000")
    assert url.startswith(f"url({fallback}")
    assert Path(url[4:-1]).is_file()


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
