"""Material icons that follow the active theme."""

from __future__ import annotations

from bec_material_icons import material_icon
from qtpy.QtGui import QColor, QIcon
from qtpy.QtWidgets import QApplication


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
