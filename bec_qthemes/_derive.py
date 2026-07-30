"""Theme-token normalization and derivation.

This is the single source of truth for turning a raw theme mapping (as read
from a theme XML or the editor) into a complete token set the stylesheet and
palette can rely on. It replaces three diverging copies that previously lived
in ``_main.apply_theme``, ``apply_qss_with_xml`` and ``ThemeWidget``.
"""

from __future__ import annotations

from qtpy.QtGui import QColor

from bec_qthemes._theme import ACCENT_COLORS

RADIUS_KEYS = ["RADIUS_SMALL", "RADIUS_MEDIUM", "RADIUS_LARGE"]
DEFAULT_RADIUS = {"RADIUS_SMALL": "4px", "RADIUS_MEDIUM": "6px", "RADIUS_LARGE": "9px"}

DEFAULT_THEMES = [
    (
        "Dark Blue",
        {
            "PRIMARY": "#3b82f6",
            "PRIMARY_LIGHT": "#60a5fa",
            "PRIMARY_DARK": "#1d4ed8",
            "ON_PRIMARY": "#ffffff",
            "BG": "#0f1115",
            "CARD_BG": "#171a21",
            "FIELD_BG": "#10131a",
            "BORDER": "#2a2f3a",
            "FG": "#e8ebf1",
            "ACCENT_DEFAULT": "#8ab4f7",
            "ACCENT_HIGHLIGHT": "#B53565",
            "ACCENT_WARNING": "#EAC435",
            "ACCENT_EMERGENCY": "#CC181E",
            "ACCENT_SUCCESS": "#2CA58D",
            **DEFAULT_RADIUS,
            "CONTRAST_FACTOR": "1.00",
        },
    ),
    (
        "Light Purple",
        {
            "PRIMARY": "#8b5cf6",
            "PRIMARY_LIGHT": "#a78bfa",
            "PRIMARY_DARK": "#6d28d9",
            "ON_PRIMARY": "#ffffff",
            "BG": "#f6f7fb",
            "CARD_BG": "#ffffff",
            "FIELD_BG": "#ffffff",
            "BORDER": "#d9dde6",
            "FG": "#151924",
            "ACCENT_DEFAULT": "#0a60ff",
            "ACCENT_HIGHLIGHT": "#B53565",
            "ACCENT_WARNING": "#EAC435",
            "ACCENT_EMERGENCY": "#CC181E",
            "ACCENT_SUCCESS": "#2CA58D",
            **DEFAULT_RADIUS,
            "CONTRAST_FACTOR": "1.00",
        },
    ),
]


def qcolor(hex_str: str, fallback: str = "#000000") -> QColor:
    """Parse a color string, falling back when invalid."""
    color = QColor(hex_str)
    if not color.isValid():
        color = QColor(fallback)
    return color


def mix(color1: QColor, color2: QColor, amount: float) -> QColor:
    """Linear blend between two colors (``amount`` = share of ``color2``)."""
    amount = max(0.0, min(1.0, float(amount)))
    result = QColor(
        round(color1.red() * (1.0 - amount) + color2.red() * amount),
        round(color1.green() * (1.0 - amount) + color2.green() * amount),
        round(color1.blue() * (1.0 - amount) + color2.blue() * amount),
    )
    result.setAlpha(round(color1.alpha() * (1.0 - amount) + color2.alpha() * amount))
    return result


def luminance(color: QColor) -> float:
    """Perceived luminance (0-255)."""
    return 0.299 * color.red() + 0.587 * color.green() + 0.114 * color.blue()


def is_dark(color: QColor) -> bool:
    return luminance(color) < 128


def contrast_text_for(color_str: str) -> str:
    """Black or white, whichever contrasts better with the given color."""
    color = QColor(color_str)
    if not color.isValid():
        return "#000000"
    yiq = (color.red() * 299 + color.green() * 587 + color.blue() * 114) / 1000
    return "#000000" if yiq >= 140 else "#ffffff"


def _alpha(color: QColor, percent: int) -> str:
    """QSS rgba() string with the given alpha percentage."""
    return f"rgba({color.red()}, {color.green()}, {color.blue()}, {percent}%)"


def normalize_mapping(mapping: dict[str, str]) -> dict[str, str]:
    """Return a complete token mapping with aliases and derived tokens filled in.

    The input mapping is not modified. Explicit values always win — every
    derived token uses ``setdefault``, so themes can override any of them.
    """
    result = dict(mapping)

    # Radius defaults
    for key, value in DEFAULT_RADIUS.items():
        result.setdefault(key, value)

    # Alias: INPUT_BG <-> FIELD_BG (kept in both directions for template use)
    if "INPUT_BG" in result and "FIELD_BG" not in result:
        result["FIELD_BG"] = result["INPUT_BG"]
    if "FIELD_BG" in result:
        result["INPUT_BG"] = result["FIELD_BG"]

    # Primary shades: a minimal theme only needs PRIMARY (or nothing at all)
    primary_base = qcolor(result.setdefault("PRIMARY", "#3b82f6"))
    result.setdefault("PRIMARY_LIGHT", primary_base.lighter(120).name())
    result.setdefault("PRIMARY_DARK", primary_base.darker(120).name())

    bg_probe = qcolor(result.get("BG", "#0f1115"))
    accent_defaults = ACCENT_COLORS["dark" if is_dark(bg_probe) else "light"]
    for key, value in accent_defaults.items():
        result.setdefault(key, value)

    # Contrasting text on primary/accent surfaces
    result.setdefault("ON_PRIMARY", contrast_text_for(result.get("PRIMARY", "#3b82f6")))
    result.setdefault("ON_EMERGENCY", contrast_text_for(result["ACCENT_EMERGENCY"]))
    result.setdefault("ON_SUCCESS", contrast_text_for(result["ACCENT_SUCCESS"]))

    # Core surfaces for minimal themes: everything derives from BG when absent
    bg = qcolor(result.setdefault("BG", "#0f1115"))
    dark = is_dark(bg)
    white, black = QColor("#ffffff"), QColor("#000000")
    result.setdefault("FG", mix(white if dark else black, bg, 0.15 if dark else 0.20).name())
    if dark:
        result.setdefault("CARD_BG", mix(bg, white, 0.06).name())
        result.setdefault("FIELD_BG", mix(qcolor(result["CARD_BG"]), bg, 0.35).name())
        result.setdefault("BORDER", mix(bg, white, 0.18).name())
    else:
        result.setdefault("CARD_BG", mix(bg, black, 0.04).name())
        result.setdefault("FIELD_BG", mix(qcolor(result["CARD_BG"]), bg, 0.15).name())
        result.setdefault("BORDER", mix(bg, black, 0.12).name())
    result.setdefault("INPUT_BG", result["FIELD_BG"])

    field_bg = qcolor(result["FIELD_BG"])
    card_bg = qcolor(result["CARD_BG"])
    fg = qcolor(result["FG"])
    border = qcolor(result["BORDER"])
    primary = qcolor(result.get("PRIMARY", "#3b82f6"))

    result.setdefault("THEME_MODE", "dark" if dark else "light")
    result.setdefault("IS_DARK", "true" if dark else "false")

    # Secondary surfaces (mirrors the palette fallbacks so QSS can use them)
    result.setdefault("ALT_BG", mix(field_bg, fg if dark else bg, 0.06).name())
    result.setdefault("HEADER_BG", mix(card_bg, fg if dark else bg, 0.07).name())
    result.setdefault("BUTTON_BG", card_bg.name())
    result.setdefault("SEPARATOR", border.name())

    # Disabled tokens — FG dimmed enough to look disabled but still >= ~3:1
    result.setdefault("DISABLED_FG", mix(fg, field_bg, 0.45).name())
    # Disabled controls stay visible as shapes: a quiet fill and an outline that still shows
    if dark:
        result.setdefault("DISABLED_BG", mix(field_bg, card_bg, 0.50).name())
    else:
        result.setdefault("DISABLED_BG", mix(bg, fg, 0.05).name())
    result.setdefault("DISABLED_BORDER", border.name())

    # Toggled toolbutton surface — neutral grey derived from surfaces
    result.setdefault("TOGGLE_BG", mix(field_bg, fg, 0.22).name())
    result.setdefault("TOGGLE_BORDER", mix(border, fg, 0.30).name())

    # Translucent primary overlays: hover keeps the foreground text readable
    # (solid PRIMARY_LIGHT hover backgrounds failed contrast in both themes).
    result.setdefault("HOVER_BG", _alpha(primary, 22 if dark else 15))
    result.setdefault("PRESSED_BG", _alpha(primary, 35 if dark else 28))

    # Plot colors for the pyqtgraph integration
    if dark:
        result.setdefault("PLOT_BG", "#141414")
        result.setdefault("PLOT_FG", "#e8ebf1")
        result.setdefault("PLOT_LABEL", "#ffffff")
        result.setdefault("PLOT_AXIS", "#cccccc")
    else:
        result.setdefault("PLOT_BG", "#e9ecef")
        result.setdefault("PLOT_FG", "#141414")
        result.setdefault("PLOT_LABEL", "#000000")
        result.setdefault("PLOT_AXIS", "#666666")

    return result


def auto_derive_colors(mapping: dict[str, str]) -> dict[str, str]:
    """Derive secondary surface/border/primary shades from the core colors.

    Used by the theme editor's "auto-derive palette" mode: given BG, FG,
    PRIMARY (and optionally CARD_BG/FIELD_BG/BORDER), produce a consistent set
    of derived shades scaled by CONTRAST_FACTOR (0.5-2.0).
    """
    try:
        factor = float(mapping.get("CONTRAST_FACTOR", "1.0"))
    except (TypeError, ValueError):
        factor = 1.0
    factor = max(0.5, min(2.0, factor))

    bg = qcolor(mapping.get("BG", "#0f1115"))
    primary = qcolor(mapping.get("PRIMARY", "#3b82f6"))
    dark = is_dark(bg)

    white = QColor("#ffffff")
    black = QColor("#000000")
    if dark:
        card = mix(bg, white, 0.06 * factor)
        field = mix(card, bg, 0.35 * factor)
        fg = mix(white, bg, 0.15 * factor)
        border = mix(bg, white, 0.18 * factor)
    else:
        card = mix(bg, black, 0.04 * factor)
        field = mix(card, bg, 0.15 * factor)
        fg = mix(black, bg, 0.20 * factor)
        border = mix(bg, black, 0.12 * factor)

    alt = mix(field, fg if dark else bg, 0.06 * factor)
    header = mix(card, fg if dark else bg, 0.07 * factor)

    return {
        "BG": bg.name(),
        "CARD_BG": card.name(),
        "FIELD_BG": field.name(),
        "INPUT_BG": field.name(),
        "FG": fg.name(),
        "BORDER": border.name(),
        "ALT_BG": alt.name(),
        "HEADER_BG": header.name(),
        "BUTTON_BG": card.name(),
        "SEPARATOR": border.name(),
        "PRIMARY_LIGHT": primary.lighter(int(100 + round(20 * factor))).name(),
        "PRIMARY_DARK": primary.darker(int(100 + round(20 * factor))).name(),
        "ON_PRIMARY": contrast_text_for(primary.name()),
        "CONTRAST_FACTOR": f"{factor:.2f}",
    }
