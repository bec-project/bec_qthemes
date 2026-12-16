from __future__ import annotations

import re

from qtpy.QtCore import Property, QObject, Signal
from qtpy.QtGui import QColor

_RGBA_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+)\s*(%?)\s*)?\)")
_PX_RE = re.compile(r"(\d+)(?:px)?")

ACCENT_COLORS = {
    "light": {
        "ACCENT_DEFAULT": "#0a60ff",
        "ACCENT_HIGHLIGHT": "#B53565",
        "ACCENT_WARNING": "#EAC435",
        "ACCENT_EMERGENCY": "#CC181E",
        "ACCENT_SUCCESS": "#2CA58D",
    },
    "dark": {
        "ACCENT_DEFAULT": "#8ab4f7",
        "ACCENT_HIGHLIGHT": "#B53565",
        "ACCENT_WARNING": "#EAC435",
        "ACCENT_EMERGENCY": "#CC181E",
        "ACCENT_SUCCESS": "#2CA58D",
    },
}


def parse_color(value: str) -> QColor:
    """Parse a theme token to a QColor; understands QSS ``rgba()`` on top of QColor names."""
    match = _RGBA_RE.fullmatch(value.strip())
    if match is None:
        return QColor(value)
    color = QColor(*(int(match.group(index)) for index in (1, 2, 3)))
    if match.group(4) is not None:
        alpha = float(match.group(4))
        if match.group(5) == "%":
            color.setAlphaF(alpha / 100.0)
        elif alpha <= 1.0:
            color.setAlphaF(alpha)
        else:
            color.setAlpha(int(alpha))
    return color


class AccentColors:
    """Semantic accent colors of a theme (default/highlight/warning/emergency/success)."""

    def __init__(self, colors: dict[str, QColor] | None = None, mode: str = "dark") -> None:
        if colors is None:
            defaults = ACCENT_COLORS["light" if mode == "light" else "dark"]
            self._colors = {key: QColor(value) for key, value in defaults.items()}
        else:
            self._colors = colors

    @property
    def default(self) -> QColor:
        """The default palette color for the accent."""
        return QColor(self._colors.get("ACCENT_DEFAULT", "#000000"))

    @property
    def highlight(self) -> QColor:
        """The highlight color, used for normal accent without any specific meaning."""
        return QColor(self._colors.get("ACCENT_HIGHLIGHT", "#000000"))

    @property
    def warning(self) -> QColor:
        """The warning color, used for warning accent."""
        return QColor(self._colors.get("ACCENT_WARNING", "#000000"))

    @property
    def emergency(self) -> QColor:
        """The emergency color; should only be used for critical situations."""
        return QColor(self._colors.get("ACCENT_EMERGENCY", "#000000"))

    @property
    def success(self) -> QColor:
        """The success color, used for success accent."""
        return QColor(self._colors.get("ACCENT_SUCCESS", "#000000"))


class Theme(QObject):
    """Holds the applied theme: its name and color tokens, with a change signal."""

    theme_changed = Signal(str)

    def __init__(self, theme: str, colors: dict[str, str], parent=None):
        super().__init__(parent)
        self._theme = theme
        self._colors = self._to_qcolors(colors)
        self._radii = self._to_radii(colors)
        self.accent_colors = AccentColors(self._colors)

    @staticmethod
    def _to_radii(tokens: dict[str, str]) -> dict[str, int]:
        """Pick the corner radius tokens, in pixels."""
        matches = {key: _PX_RE.fullmatch(value.strip()) for key, value in tokens.items()}
        return {key: int(match[1]) for key, match in matches.items() if match and "RADIUS" in key}

    @staticmethod
    def _to_qcolors(colors: dict[str, str]) -> dict[str, QColor]:
        """Convert color tokens to QColor, skipping non-color tokens (radii, flags)."""
        result: dict[str, QColor] = {}
        for key, value in colors.items():
            color = parse_color(value)
            if color.isValid():
                result[key] = color
        return result

    def change_theme(self, theme: str, colors: dict[str, str]) -> None:
        """Change the theme and its colors."""
        self._theme = theme
        self._colors = self._to_qcolors(colors)
        self._radii = self._to_radii(colors)
        self.accent_colors = AccentColors(self._colors)
        self.theme_changed.emit(theme)

    @Property(str, notify=theme_changed)
    def theme(self) -> str:
        """The name of the theme."""
        return self._theme

    def color(self, key: str, fallback: str = "#000000") -> QColor:
        """Get a color from the theme by key."""
        return QColor(self._colors.get(key, fallback))

    def radius(self, key: str, fallback: int = 0) -> int:
        """Get a corner radius in pixels, e.g. ``"CARD_RADIUS"``, for widgets that paint it."""
        return self._radii.get(key, fallback)

    def __getitem__(self, key: str) -> QColor:
        """Get a color from the theme by key."""
        return self.color(key)

    @Property("QVariantMap", notify=theme_changed)
    def colors(self) -> dict[str, QColor]:
        """A map of all colors in the theme."""
        return {key: QColor(color) for key, color in self._colors.items()}
