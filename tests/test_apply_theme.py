import pytest
from qtpy.QtGui import QPalette
from qtpy.QtWidgets import QApplication, QWidget

from bec_qthemes import apply_theme
from bec_qthemes._derive import qcolor
from bec_qthemes._main import _SIGNATURE_PROPERTY
from bec_qthemes._theme import Theme
from bec_qthemes._theme_io import THEMES_PATH, write_theme_xml


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_apply_theme_sets_stylesheet_palette_and_theme_object(qapp):
    apply_theme("dark")
    assert len(qapp.styleSheet()) > 10000
    assert qapp.property("theme") == "dark"
    assert isinstance(qapp.theme, Theme)
    assert qapp.theme.theme == "dark"
    assert qapp.palette().color(QPalette.Window) == qcolor("#1e1f22")
    accents = qapp.theme.accent_colors
    assert accents.success.isValid() and accents.emergency.isValid()


def test_apply_theme_switch_emits_theme_changed(qapp):
    apply_theme("dark")
    received = []
    qapp.theme.theme_changed.connect(received.append)
    apply_theme("light")
    assert received == ["light"]
    assert qapp.property("theme") == "light"


def test_apply_theme_skips_redundant_reapplication(qapp):
    apply_theme("dark")
    signature = qapp.property(_SIGNATURE_PROPERTY)
    qapp.setStyleSheet("QWidget {}")  # marker: a no-op reapply must not overwrite this
    apply_theme("dark")
    assert qapp.styleSheet() == "QWidget {}"
    assert qapp.property(_SIGNATURE_PROPERTY) == signature


def test_apply_theme_reapplies_when_additional_qss_changes(qapp):
    apply_theme("dark")
    apply_theme("dark", additional_qss="/* marker-123 */")
    assert "/* marker-123 */" in qapp.styleSheet()


def test_apply_theme_to_single_widget_leaves_app_stylesheet(qapp, qtbot):
    qapp.setStyleSheet("")
    widget = QWidget()
    qtbot.addWidget(widget)
    apply_theme("dark", target=widget)
    assert len(widget.styleSheet()) > 10000
    assert qapp.styleSheet() == ""


def test_apply_theme_unknown_theme_raises(qapp):
    with pytest.raises(FileNotFoundError):
        apply_theme("no-such-theme-xyz")


def test_apply_theme_requires_qapplication(monkeypatch):
    monkeypatch.setattr(QApplication, "instance", staticmethod(lambda: None))
    with pytest.raises(RuntimeError, match="QApplication instance not found"):
        apply_theme("dark")


def test_theme_object_skips_non_color_tokens(qapp):
    apply_theme("dark")
    assert "RADIUS_SMALL" not in qapp.theme.colors
    assert qapp.theme.color("FG").isValid()
    assert qapp.theme["PRIMARY"].isValid()


def test_apply_theme_rereads_edited_theme_and_template_files(qapp, tmp_path):
    theme_file = tmp_path / "custom.xml"
    theme_file.write_text(
        (THEMES_PATH / "dark.xml").read_text(encoding="utf-8").replace("#dfe1e5", "#112233"),
        encoding="utf-8",
    )
    template = tmp_path / "custom.qss"
    template.write_text("QWidget { color: {{ FG }}; } /* template-1 */", encoding="utf-8")

    apply_theme(theme_file, qss_template_path=template)
    assert qapp.theme.color("FG") == qcolor("#112233")
    assert "#112233" in qapp.styleSheet()

    theme_file.write_text(
        theme_file.read_text(encoding="utf-8").replace("#112233", "#aabbcc"), encoding="utf-8"
    )
    apply_theme(theme_file, qss_template_path=template)
    assert qapp.theme.color("FG") == qcolor("#aabbcc")
    assert "#aabbcc" in qapp.styleSheet()

    template.write_text("QWidget { color: {{ FG }}; } /* template-2 */", encoding="utf-8")
    apply_theme(theme_file, qss_template_path=template)
    assert "/* template-2 */" in qapp.styleSheet()


def test_apply_theme_rereads_edited_user_theme_applied_by_name(qapp, tmp_user_themes):
    tmp_user_themes.mkdir(parents=True, exist_ok=True)
    user_theme = tmp_user_themes / "beamline.xml"
    user_theme.write_text(
        (THEMES_PATH / "dark.xml").read_text(encoding="utf-8").replace("#dfe1e5", "#112233"),
        encoding="utf-8",
    )
    apply_theme("beamline")
    user_theme.write_text(
        user_theme.read_text(encoding="utf-8").replace("#112233", "#aabbcc"), encoding="utf-8"
    )
    apply_theme("beamline")
    assert qapp.theme.color("FG") == qcolor("#aabbcc")


def test_apply_theme_accepts_a_path_string(qapp):
    apply_theme(str(THEMES_PATH / "light.xml"))
    assert qapp.theme.theme == "light"
    apply_theme("dark")


def test_failed_render_leaves_the_running_theme_intact(qapp, tmp_path):
    apply_theme("dark")
    window_color = qapp.palette().color(QPalette.Window).name()
    broken = tmp_path / "broken.qss"
    broken.write_text("QWidget { color: {{ NOT_A_TOKEN }}; }")
    with pytest.raises(ValueError):
        apply_theme("light", qss_template_path=broken)
    assert qapp.property("theme") == "dark"
    assert qapp.palette().color(QPalette.Window).name() == window_color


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


def test_minimal_theme_xml_applies(qapp, tmp_path):
    """A theme defining only BG/FG/PRIMARY must render the full stylesheet."""
    path = tmp_path / "minimal.xml"
    write_theme_xml(path, "minimal", {"BG": "#202225", "FG": "#e0e0e0", "PRIMARY": "#d08770"})
    apply_theme(path)
    assert len(qapp.styleSheet()) > 10000
    assert qapp.theme.theme == "minimal"
