import pytest
from qtpy.QtGui import QColor

from bec_qthemes import apply_theme, css, theme_colors
from bec_qthemes._derive import normalize_mapping
from bec_qthemes._theme_io import THEMES_PATH, read_theme_xml

TOKENS = {
    "fg": "FG",
    "bg": "BG",
    "card": "CARD_BG",
    "field": "FIELD_BG",
    "border": "BORDER",
    "primary": "PRIMARY",
    "on_primary": "ON_PRIMARY",
    "ok": "ACCENT_SUCCESS",
    "warn": "ACCENT_WARNING",
    "bad": "ACCENT_EMERGENCY",
    "run": "ACCENT_DEFAULT",
}


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_theme_colors_come_from_the_active_theme(qapp, theme):
    apply_theme(theme)
    colors = theme_colors()
    assert {key: colors[key].name() for key in TOKENS} == {
        key: qapp.theme.colors[token].name() for key, token in TOKENS.items()
    }
    assert colors["muted"].name() == colors["fg"].name()
    assert colors["muted"].alphaF() < 1


def test_theme_colors_work_without_a_theme(qapp, monkeypatch):
    monkeypatch.setattr(qapp, "theme", None, raising=False)
    colors = theme_colors()
    assert colors["fg"].name() == qapp.palette().text().color().name()
    assert all(color.isValid() for color in colors.values())


def test_css_writes_a_color_for_stylesheets():
    assert css(QColor(10, 20, 30)) == "rgba(10, 20, 30, 255)"
    assert css(QColor(10, 20, 30), 0.5) == "rgba(10, 20, 30, 128)"


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_radius_matches_the_stylesheet_tokens(qapp, theme):
    apply_theme(theme)
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    tokens = normalize_mapping(mapping)
    for key in ("RADIUS_SMALL", "CARD_RADIUS", "POPUP_RADIUS"):
        assert f"{qapp.theme.radius(key)}px" == tokens[key]
    assert qapp.theme.radius("NO_SUCH_RADIUS", 5) == 5
