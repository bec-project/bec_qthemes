"""The theme object and its colors."""

import pytest

from bec_qthemes import apply_theme
from bec_qthemes._theme import parse_color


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
