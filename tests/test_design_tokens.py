"""The design contract of the built-in themes: readable text and visible focus in every state."""

import pytest
from qtpy.QtGui import QColor

from bec_qthemes._derive import contrast_ratio, normalize_mapping, qcolor
from bec_qthemes._theme_io import THEMES_PATH, read_theme_xml

THEMES = ["dark", "light"]


def tokens(theme: str) -> dict[str, str]:
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    return normalize_mapping(mapping)


@pytest.mark.parametrize("theme", THEMES)
def test_disabled_controls_stand_out_from_the_page(theme):
    mapping = tokens(theme)
    page = QColor(mapping["BG"])
    assert contrast_ratio(QColor(mapping["DISABLED_BORDER"]), page) >= 1.3
    assert contrast_ratio(QColor(mapping["DISABLED_BG"]), page) >= 1.05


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
