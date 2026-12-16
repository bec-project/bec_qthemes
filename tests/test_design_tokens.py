"""The design contract of the built-in themes: readable text and visible focus in every state."""

import pytest
from qtpy.QtGui import QColor
from qtpy.QtWidgets import (
    QCheckBox,
    QComboBox,
    QLineEdit,
    QMenuBar,
    QPushButton,
    QSpinBox,
    QStatusBar,
    QTextEdit,
    QToolBar,
)

from bec_qthemes import apply_theme
from bec_qthemes._derive import contrast_ratio, ensure_contrast, normalize_mapping, qcolor
from bec_qthemes._render import render_qss
from bec_qthemes._theme_io import QSS_PATH, THEMES_PATH, read_theme_xml

THEMES = ["dark", "light"]


def tokens(theme: str) -> dict[str, str]:
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    return normalize_mapping(mapping)


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize(
    "background, foreground",
    [
        ("PRIMARY", "ON_PRIMARY"),
        ("DANGER_BG", "ON_DANGER_BG"),
        ("SUCCESS_BG", "ON_SUCCESS_BG"),
        ("BG", "FG"),
        ("CARD_BG", "FG"),
        ("BG", "MUTED_FG"),
        ("SIDE_BG", "SIDE_FG"),
        ("BAR_BG", "FG"),
        ("TOOL_BG", "FG"),
    ],
)
def test_filled_controls_carry_readable_text(theme, background, foreground):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping[background]), QColor(mapping[foreground])) >= 4.5


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize(
    "background, foreground",
    [
        ("PRIMARY_HOVER", "ON_PRIMARY"),
        ("PRIMARY_PRESSED", "ON_PRIMARY"),
        ("DANGER_HOVER", "ON_DANGER_BG"),
        ("SUCCESS_HOVER", "ON_SUCCESS_BG"),
    ],
)
def test_filled_controls_stay_readable_while_interacting(theme, background, foreground):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping[background]), QColor(mapping[foreground])) >= 3.8


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("surface", ["BG", "CARD_BG", "FIELD_BG", "HEADER_BG"])
def test_focus_ring_stands_out_from_every_surface(theme, surface):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping["FOCUS_RING"]), QColor(mapping[surface])) >= 3.0


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("surface", ["BG", "CARD_BG", "FIELD_BG", "HEADER_BG"])
def test_primary_on_a_surface_reads_as_text(theme, surface):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping["PRIMARY_FG"]), QColor(mapping[surface])) >= 4.5


@pytest.mark.parametrize("theme", THEMES)
def test_primary_fill_keeps_its_colour(theme):
    """Only the foreground token is lifted, so white text on primary buttons keeps its contrast."""
    _, raw = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    assert tokens(theme)["PRIMARY"] == raw["PRIMARY"]


def test_ensure_contrast_reaches_the_target_and_keeps_passing_colors():
    white = QColor("#ffffff")
    fixed = ensure_contrast(QColor("#59A869"), white)
    assert contrast_ratio(fixed, white) >= 4.5
    passing = QColor("#1f7a63")
    assert ensure_contrast(passing, white) == passing


def test_explicit_tokens_override_derived_ones():
    mapping = normalize_mapping({"BG": "#101010", "HOVER_BG": "#123456", "FOCUS_RING": "#ff0000"})
    assert mapping["HOVER_BG"] == "#123456"
    assert mapping["FOCUS_RING"] == "#ff0000"


def test_frame_tokens_default_to_the_page_and_card_colours():
    mapping = normalize_mapping({"BG": "#101010", "CARD_BG": "#202020", "FG": "#eeeeee"})
    assert (mapping["SIDE_BG"], mapping["BAR_BG"], mapping["TOOL_BG"]) == (
        "#202020",
        "#202020",
        "#101010",
    )
    assert mapping["SIDE_FG"] == "#eeeeee"
    assert mapping["SIDE_HOVER"] == mapping["HOVER_BG"]
    assert mapping["FRAME_EDGE"] == mapping["BORDER"]


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize(
    "factory, token", [(QMenuBar, "BAR_BG"), (QStatusBar, "BAR_BG"), (QToolBar, "TOOL_BG")]
)
def test_window_bars_show_the_frame_colours(qapp, qtbot, theme, factory, token):
    apply_theme(theme)
    bar = factory()
    qtbot.addWidget(bar)
    bar.resize(200, 30)
    assert _pixel(bar, x=150) == qapp.theme.color(token).name()


@pytest.mark.parametrize("theme", THEMES)
def test_stylesheet_renders_without_missing_tokens(theme):
    rendered = render_qss(tokens(theme), QSS_PATH.read_text(encoding="utf-8"))
    assert "{{" not in rendered


def _pixel(widget, x=10):
    image = widget.grab().toImage()
    return image.pixelColor(x, image.height() // 2).name()


@pytest.mark.parametrize("variant", ["primary", "danger", "success", "outline"])
def test_disabled_buttons_lose_their_color(qapp, qtbot, variant):
    apply_theme("dark")
    button = QPushButton("Run")
    qtbot.addWidget(button)
    button.setProperty("variant", variant)
    button.resize(80, 30)
    button.setEnabled(False)
    assert _pixel(button) == qapp.theme.color("DISABLED_BG").name()


def _editable_combo():
    combo = QComboBox()
    combo.setEditable(True)
    return combo


def _read_only(widget):
    widget.setReadOnly(True)
    return widget


@pytest.mark.parametrize(
    "factory",
    [
        _editable_combo,
        lambda: _read_only(QLineEdit()),
        lambda: _read_only(QSpinBox()),
        lambda: _read_only(QTextEdit()),
    ],
    ids=["editable combo", "line edit", "spin box", "text edit"],
)
def test_disabled_fields_look_disabled_in_every_state(qapp, qtbot, factory):
    apply_theme("light")
    widget = factory()
    qtbot.addWidget(widget)
    widget.resize(140, 30)
    widget.setEnabled(False)
    assert _pixel(widget, x=60) == qapp.theme.color("DISABLED_BG").name()


@pytest.mark.parametrize(
    "factory", [lambda: QLineEdit("x"), lambda: QPushButton("x")], ids=["edit", "button"]
)
def test_focus_ring_does_not_change_the_size_hint(qapp, qtbot, factory):
    apply_theme("dark")
    widget = factory()
    qtbot.addWidget(widget)
    widget.show()
    qtbot.waitExposed(widget)
    before = widget.sizeHint()
    widget.setFocus()
    qapp.processEvents()
    assert widget.sizeHint() == before


def test_checkbox_styles_only_its_indicator(qapp, qtbot):
    """A subcontrol rule written the wrong way round would frame the whole widget."""
    apply_theme("dark")
    box = QCheckBox("Relative")
    qtbot.addWidget(box)
    box.resize(160, 30)
    image = box.grab().toImage()
    assert image.pixelColor(box.width() - 2, 2).name() == qapp.palette().window().color().name()


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("surface", ["BG", "CARD_BG", "CARD_SURFACE", "FIELD_BG", "PANEL_BG"])
def test_switched_off_track_stands_out_from_every_surface(theme, surface):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping["SWITCH_OFF_BG"]), QColor(mapping[surface])) >= 3.0


@pytest.mark.parametrize("theme", THEMES)
def test_switched_off_track_carries_a_white_thumb(theme):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping["SWITCH_OFF_BG"]), QColor(mapping["ON_PRIMARY"])) >= 3.0


@pytest.mark.parametrize("theme", THEMES)
def test_primary_text_contrast_has_headroom_for_antialiasing(theme):
    mapping = tokens(theme)
    assert contrast_ratio(QColor(mapping["PRIMARY"]), QColor(mapping["ON_PRIMARY"])) >= 4.7


@pytest.mark.parametrize("theme", THEMES)
def test_disabled_controls_stand_out_from_the_page(theme):
    mapping = tokens(theme)
    page = QColor(mapping["BG"])
    assert contrast_ratio(QColor(mapping["DISABLED_BORDER"]), page) >= 1.3
    assert contrast_ratio(QColor(mapping["DISABLED_BG"]), page) >= 1.05


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("accent", ["ACCENT_WARNING", "ACCENT_EMERGENCY", "ACCENT_SUCCESS"])
def test_accent_text_is_readable(qapp, theme, accent):
    apply_theme(theme)
    colors = qapp.theme
    for surface in ("BG", "CARD_BG"):
        assert contrast_ratio(colors.color(accent), colors.color(surface)) >= 4.5
    apply_theme("dark")


def test_dark_accent_text_tokens_have_contrast():
    mapping = tokens("dark")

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
