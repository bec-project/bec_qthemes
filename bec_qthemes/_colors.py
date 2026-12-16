"""Theme colors for widgets that paint or style themselves."""

from __future__ import annotations

from qtpy.QtGui import QColor
from qtpy.QtWidgets import QApplication


def theme_colors() -> dict[str, QColor]:
    """Return the main colors of the active theme, with fallbacks when no theme is applied.

    Keys: fg, muted, bg, card, field, border, primary, on_primary, ok, warn, bad, run.
    """
    app = QApplication.instance()
    theme = getattr(app, "theme", None)
    palette = app.palette() if app is not None else None

    def pick(key: str, fallback: str) -> QColor:
        return QColor(fallback) if theme is None else theme.color(key, fallback)

    fg = pick("FG", palette.text().color().name() if palette else "#1f2328")
    bg = pick("BG", palette.window().color().name() if palette else "#f6f7fb")
    muted = QColor(fg)
    muted.setAlphaF(0.62)
    return {
        "fg": fg,
        "muted": muted,
        "bg": bg,
        "card": pick("CARD_BG", bg.name()),
        "field": pick("FIELD_BG", bg.name()),
        "border": pick("BORDER", "#d4d9e2"),
        "primary": pick("PRIMARY", "#2f6df0"),
        "on_primary": pick("ON_PRIMARY", "#ffffff"),
        "ok": pick("ACCENT_SUCCESS", "#2CA58D"),
        "warn": pick("ACCENT_WARNING", "#EAC435"),
        "bad": pick("ACCENT_EMERGENCY", "#CC181E"),
        "run": pick("ACCENT_DEFAULT", "#0a60ff"),
    }


def css(color: QColor, alpha: float | None = None) -> str:
    """Return a QSS ``rgba()`` string for a color, optionally with a new alpha (0..1)."""
    c = QColor(color)
    if alpha is not None:
        c.setAlphaF(alpha)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {c.alpha()})"
