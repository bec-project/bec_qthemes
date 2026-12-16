from collections import Counter
from unittest import mock

import pytest
from qtpy.QtCore import QSize
from qtpy.QtGui import QColor, QIcon
from qtpy.QtWidgets import QApplication, QPushButton, QWidget

from bec_qthemes import apply_theme, crisp_icon, crisp_pixmap, theme_icon
from bec_qthemes._derive import normalize_mapping
from bec_qthemes._theme_io import THEMES_PATH, read_theme_xml


def _dominant_color(image) -> str:
    pixels = (image.pixelColor(x, y) for x in range(image.width()) for y in range(image.height()))
    return Counter(pixel.name() for pixel in pixels if pixel.alpha() == 255).most_common(1)[0][0]


def _icon_color(icon: QIcon) -> str:
    return _dominant_color(icon.pixmap(QSize(20, 20), 1.0).toImage())


@pytest.mark.parametrize("token", [None, "ACCENT_SUCCESS", "ACCENT_EMERGENCY"])
def test_theme_icon_follows_the_theme(qapp, token):
    icon = theme_icon("settings", token)
    shown = []
    for theme in ("dark", "light"):
        apply_theme(theme)
        shown.append(_icon_color(icon))
        assert shown[-1] == qapp.theme.color(token or "FG").name()
    assert shown[0] != shown[1]


def test_a_button_repaints_its_theme_icon_after_a_theme_switch(qapp, qtbot):
    apply_theme("dark")
    button = QPushButton()
    qtbot.addWidget(button)
    button.setIcon(theme_icon("square", "ACCENT_EMERGENCY", filled=True))
    button.setIconSize(QSize(24, 24))
    button.show()
    qtbot.waitExposed(button)
    for theme in ("light", "dark"):
        apply_theme(theme)
        image = button.grab().toImage()
        center = image.pixelColor(image.width() // 2, image.height() // 2)
        assert center.name() == qapp.theme.color("ACCENT_EMERGENCY").name()


def test_theme_icon_paints_an_unknown_token_in_the_text_color(qapp):
    icon = theme_icon("settings", "NO_SUCH_TOKEN")
    for theme in ("dark", "light"):
        apply_theme(theme)
        assert _icon_color(icon) == qapp.palette().text().color().name()


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_icon_tokens_exist_in_the_built_in_themes(theme):
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    tokens = normalize_mapping(mapping)
    used = {"FG", "SIDE_FG", "PRIMARY", "ON_PRIMARY"}
    used |= {f"ACCENT_{name}" for name in ("DEFAULT", "SUCCESS", "WARNING", "EMERGENCY")}
    assert used <= tokens.keys()


def test_crisp_icons_render_at_the_device_pixel_ratio(qtbot):
    host = QWidget()
    qtbot.addWidget(host)
    with mock.patch.object(host, "devicePixelRatioF", return_value=2.0):
        pixmap = crisp_pixmap("delete", 18, QColor("red"), widget=host)
        icon = crisp_icon("delete", 18, QColor("red"), widget=host)
    assert pixmap.size() == QSize(36, 36)
    assert pixmap.devicePixelRatio() == 2.0
    assert QSize(36, 36) in icon.availableSizes(QIcon.Mode.Normal)
    normal = icon.pixmap(QSize(18, 18), 2.0, QIcon.Mode.Normal).toImage()
    disabled = icon.pixmap(QSize(18, 18), 2.0, QIcon.Mode.Disabled).toImage()
    assert normal.size() == QSize(36, 36)
    assert normal != disabled


def test_crisp_pixmap_applies_the_ratio_once_on_hidpi_applications(qtbot):
    """The icon keeps its logical size when the application itself runs at ratio 2."""
    host = QWidget()
    qtbot.addWidget(host)
    app = QApplication.instance()
    with (
        mock.patch.object(host, "devicePixelRatioF", return_value=2.0),
        mock.patch.object(app, "devicePixelRatio", return_value=2.0),
    ):
        pixmap = crisp_pixmap("check_circle", 16, QColor("green"), filled=True, widget=host)
    assert pixmap.size() == QSize(32, 32)
    assert pixmap.deviceIndependentSize().toSize() == QSize(16, 16)
