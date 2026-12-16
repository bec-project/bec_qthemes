"""Material icons that follow the active theme, and icon pixmaps that are sharp on every screen."""

from __future__ import annotations

from bec_material_icons import material_icon
from qtpy.QtCore import QEvent, QSize
from qtpy.QtGui import QColor, QGuiApplication, QIcon, QPixmap
from qtpy.QtWidgets import QApplication, QWidget

from bec_qthemes._colors import theme_colors

# Events after which a widget may sit on a screen with another device pixel ratio.
DPR_EVENTS = tuple(
    getattr(QEvent.Type, name)
    for name in ("DevicePixelRatioChange", "ScreenChangeInternal")
    if hasattr(QEvent.Type, name)
)

_PIXMAPS: dict[tuple, QPixmap] = {}


def theme_icon(name: str, token: str | None = None, filled: bool = False) -> QIcon:
    """Return a Material icon that follows the theme: set it once, no theme handler needed.

    Args:
        name: Name of the Material icon; see https://fonts.google.com/icons
        token: Theme color to paint with, e.g. ``"ACCENT_SUCCESS"``. Defaults to the text color,
            with the matching disabled and selected colors.
        filled: Use the filled variant when available.
    """

    def color() -> QColor | None:
        theme = getattr(QApplication.instance(), "theme", None)
        # An unknown token gives an invalid color, which is painted in the text color
        return None if token is None or theme is None else theme.color(token, "")

    return material_icon(name, color=color, filled=filled, convert_to_pixmap=False)


def _device_pixel_ratio(widget: QWidget | None) -> float:
    if widget is not None:
        return widget.devicePixelRatioF()
    screen = QGuiApplication.primaryScreen() if QGuiApplication.instance() else None
    return screen.devicePixelRatio() if screen is not None else 1.0


def crisp_pixmap(
    name: str, size: int, color: QColor, filled: bool = False, widget: QWidget | None = None
) -> QPixmap:
    """Return a Material icon rendered at the device pixel ratio of the widget's screen.

    It is sharp on HiDPI screens, also when that ratio differs from the application's. Render it
    again after one of ``DPR_EVENTS``.

    Args:
        name: Name of the Material icon.
        size: Logical size in pixels.
        color: Icon color.
        filled: Use the filled variant when available.
        widget: Widget whose screen decides the pixel ratio.
    """
    dpr = _device_pixel_ratio(widget)
    key = (name, size, QColor(color).name(QColor.NameFormat.HexArgb), filled, dpr)
    pixmap = _PIXMAPS.get(key)
    if pixmap is None:
        # material_icon renders pixmaps at the application's ratio, which can differ from dpr
        icon = material_icon(name, color=color, filled=filled, convert_to_pixmap=False)
        pixmap = icon.pixmap(QSize(size, size), dpr)
        _PIXMAPS[key] = pixmap
    return pixmap


def crisp_icon(
    name: str,
    size: int,
    color: QColor,
    filled: bool = False,
    widget: QWidget | None = None,
    disabled_color: QColor | None = None,
) -> QIcon:
    """Return a QIcon from ``crisp_pixmap``, with its own pixmap for the disabled state."""
    if disabled_color is None:
        disabled_color = QColor(theme_colors()["muted"])
        disabled_color.setAlphaF(0.45)
    icon = QIcon()
    icon.addPixmap(crisp_pixmap(name, size, color, filled, widget), QIcon.Mode.Normal)
    icon.addPixmap(crisp_pixmap(name, size, disabled_color, filled, widget), QIcon.Mode.Disabled)
    return icon
