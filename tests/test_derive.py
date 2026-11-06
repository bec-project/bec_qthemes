from qtpy.QtGui import QColor

from bec_qthemes._derive import (
    DEFAULT_RADIUS,
    auto_derive_colors,
    contrast_text_for,
    is_dark,
    mix,
    normalize_mapping,
    qcolor,
)
from bec_qthemes._render import render_qss
from bec_qthemes._theme_io import QSS_PATH


def test_qcolor_falls_back_on_invalid():
    assert qcolor("not-a-color", "#123456").name() == "#123456"
    assert qcolor("#ff0000").name() == "#ff0000"


def test_mix_endpoints():
    black, white = QColor("#000000"), QColor("#ffffff")
    assert mix(black, white, 0.0).name() == "#000000"
    assert mix(black, white, 1.0).name() == "#ffffff"
    assert mix(black, white, 0.5).name() == "#808080"


def test_contrast_text_for():
    assert contrast_text_for("#ffffff") == "#000000"
    assert contrast_text_for("#000000") == "#ffffff"
    assert contrast_text_for("invalid") == "#000000"


def test_normalize_fills_all_stylesheet_tokens():
    mapping = normalize_mapping({"BG": "#1e1f22", "FG": "#dddddd", "PRIMARY": "#6089ef"})
    for token in (
        "ON_PRIMARY",
        "ON_EMERGENCY",
        "ON_SUCCESS",
        "DISABLED_FG",
        "DISABLED_BG",
        "DISABLED_BORDER",
        "TOGGLE_BG",
        "TOGGLE_BORDER",
        "HOVER_BG",
        "PRESSED_BG",
        "ALT_BG",
        "HEADER_BG",
        "BUTTON_BG",
        "SEPARATOR",
        "PLOT_BG",
        "THEME_MODE",
        "IS_DARK",
        *DEFAULT_RADIUS,
    ):
        assert token in mapping, f"missing derived token {token}"


def test_normalize_does_not_mutate_input_and_respects_overrides():
    source = {"BG": "#ffffff", "HOVER_BG": "#ff0000"}
    result = normalize_mapping(source)
    assert source == {"BG": "#ffffff", "HOVER_BG": "#ff0000"}
    assert result["HOVER_BG"] == "#ff0000"
    assert result["THEME_MODE"] == "light"


def test_normalize_aliases_input_and_field_bg():
    assert normalize_mapping({"INPUT_BG": "#101010"})["FIELD_BG"] == "#101010"
    result = normalize_mapping({"FIELD_BG": "#202020"})
    assert result["INPUT_BG"] == "#202020"


def test_normalize_dark_light_detection():
    assert normalize_mapping({"BG": "#101010"})["IS_DARK"] == "true"
    assert normalize_mapping({"BG": "#fafafa"})["IS_DARK"] == "false"
    assert is_dark(QColor("#101010")) and not is_dark(QColor("#fafafa"))


def test_hover_bg_is_a_translucent_neutral_layer():
    result = normalize_mapping({"BG": "#1e1f22", "FG": "#dfe1e5", "PRIMARY": "#6089ef"})
    assert result["HOVER_BG"].startswith("rgba(223, 225, 229")
    assert result["PRESSED_BG"].startswith("rgba(223, 225, 229")


def test_auto_derive_scales_with_contrast_factor():
    base = {"BG": "#1e1f22", "PRIMARY": "#6089ef"}
    low = auto_derive_colors({**base, "CONTRAST_FACTOR": "0.5"})
    high = auto_derive_colors({**base, "CONTRAST_FACTOR": "2.0"})
    assert low["BORDER"] != high["BORDER"]
    assert auto_derive_colors({**base, "CONTRAST_FACTOR": "99"})["CONTRAST_FACTOR"] == "2.00"
    assert auto_derive_colors({**base, "CONTRAST_FACTOR": "bogus"})["CONTRAST_FACTOR"] == "1.00"


def test_normalize_mapping_covers_every_template_token():
    mapping = normalize_mapping({"BG": "#202225", "FG": "#e0e0e0", "PRIMARY": "#d08770"})
    render_qss(mapping, QSS_PATH.read_text(encoding="utf-8"))  # must not raise
