"""Regression tests for defects found in the adversarial review of the overhaul."""

import pytest
from qtpy.QtGui import QPalette
from qtpy.QtWidgets import QWidget

from bec_qthemes import apply_theme
from bec_qthemes._derive import normalize_mapping, qcolor
from bec_qthemes._main import _SIGNATURE_PROPERTY
from bec_qthemes._render import render_qss
from bec_qthemes._template.engine import MissingTemplateVariables, Template
from bec_qthemes._theme_io import QSS_PATH, write_theme_xml


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_widget_target_apply_does_not_mutate_global_state(qapp, qtbot):
    apply_theme("dark")
    dark_window = qapp.palette().color(QPalette.Window)
    emissions = []
    qapp.theme.theme_changed.connect(emissions.append)

    widget = QWidget()
    qtbot.addWidget(widget)
    apply_theme("light", target=widget)

    assert len(widget.styleSheet()) > 10000
    assert qapp.theme.theme == "dark"
    assert qapp.property("theme") == "dark"
    assert qapp.palette().color(QPalette.Window) == dark_window
    assert emissions == []

    # App-wide re-apply of the other theme must still go through afterwards
    apply_theme("light")
    assert qapp.theme.theme == "light"
    assert emissions == ["light"]


def test_signature_guard_commits_only_after_success(qapp, monkeypatch):
    apply_theme("dark")
    monkeypatch.setattr(
        "bec_qthemes._main.render_qss", lambda *a, **k: (_ for _ in ()).throw(ValueError("boom"))
    )
    with pytest.raises(ValueError, match="boom"):
        apply_theme("light")
    monkeypatch.undo()
    # The failed application must not have recorded a signature for 'light'
    apply_theme("light")
    assert qapp.theme.theme == "light"


def test_pyqtgraph_failure_does_not_break_theming(qapp, monkeypatch):
    apply_theme("dark")
    monkeypatch.setattr(
        "bec_qthemes._main.apply_pyqtgraph_theme",
        lambda mapping: (_ for _ in ()).throw(RuntimeError("Internal C++ object already deleted")),
    )
    apply_theme("light")  # must not raise
    assert qapp.theme.theme == "light"


def test_minimal_theme_xml_applies(qapp, tmp_path):
    """A theme defining only BG/FG/PRIMARY must render the full stylesheet."""
    path = tmp_path / "minimal.xml"
    write_theme_xml(path, "minimal", {"BG": "#202225", "FG": "#e0e0e0", "PRIMARY": "#d08770"})
    apply_theme(path)
    assert len(qapp.styleSheet()) > 10000
    assert qapp.theme.theme == "minimal"


def test_normalize_mapping_covers_every_template_token():
    mapping = normalize_mapping({"BG": "#202225", "FG": "#e0e0e0", "PRIMARY": "#d08770"})
    render_qss(mapping, QSS_PATH.read_text(encoding="utf-8"))  # must not raise


def test_unresolved_filter_argument_variable_raises():
    template = Template('{{ "x" | echo(color=NOT_A_VAR) }}', {"echo": lambda v, color=None: v})
    with pytest.raises(MissingTemplateVariables, match="NOT_A_VAR"):
        template.render({"FG": "#fff"})
    # lowercase literals (true/false) still pass through
    captured = {}

    def catch(value, filled=None):
        captured["filled"] = filled
        return value

    Template('{{ "x" | catch(filled=true) }}', {"catch": catch}).render({})
    assert captured["filled"] == "true"


def test_editor_invalidates_apply_theme_guard(qapp, qtbot, tmp_path, tmp_cache):
    from bec_qthemes.editor import ThemeWidget

    apply_theme("dark")
    assert qapp.property(_SIGNATURE_PROPERTY) is not None

    editor = ThemeWidget(themes_dir=tmp_path / "editor_themes")
    qtbot.addWidget(editor)
    editor.apply_theme()
    assert qapp.property(_SIGNATURE_PROPERTY) is None

    apply_theme("dark")  # must actually re-apply, not be skipped
    assert qapp.property(_SIGNATURE_PROPERTY) is not None


def test_editor_honors_custom_themes_dir(qapp, qtbot, tmp_path, tmp_cache):
    from bec_qthemes.editor import ThemeWidget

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
    from bec_qthemes.editor import ThemeWidget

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


def test_dark_accent_text_tokens_have_contrast():
    from bec_qthemes._theme_io import THEMES_PATH, read_theme_xml

    _, mapping = read_theme_xml(THEMES_PATH / "dark.xml")
    mapping = normalize_mapping(mapping)

    def _rel_luminance(color):
        def channel(v):
            v /= 255.0
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        c = qcolor(color)
        return 0.2126 * channel(c.red()) + 0.7152 * channel(c.green()) + 0.0722 * channel(c.blue())

    for fg_key, bg_key in (("ON_SUCCESS", "ACCENT_SUCCESS"), ("ON_EMERGENCY", "ACCENT_EMERGENCY")):
        lum_fg = _rel_luminance(mapping[fg_key])
        lum_bg = _rel_luminance(mapping[bg_key])
        ratio = (max(lum_fg, lum_bg) + 0.05) / (min(lum_fg, lum_bg) + 0.05)
        assert ratio >= 4.5, f"{fg_key} on {bg_key}: {ratio:.2f}:1"
