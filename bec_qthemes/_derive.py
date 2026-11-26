"""Theme-token normalization and derivation.

This is the single source of truth for turning a raw theme mapping (as read
from a theme XML or the editor) into a complete token set the stylesheet and
palette can rely on.
"""

from __future__ import annotations

import sys

from qtpy.QtGui import QColor

from bec_qthemes._theme import ACCENT_COLORS

RADIUS_KEYS = ["RADIUS_SMALL", "RADIUS_MEDIUM", "RADIUS_LARGE"]
DEFAULT_RADIUS = {"RADIUS_SMALL": "6px", "RADIUS_MEDIUM": "8px", "RADIUS_LARGE": "12px"}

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


def relative_luminance(color: QColor) -> float:
    """WCAG relative luminance (0-1)."""

    def channel(value: int) -> float:
        value /= 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    return (
        0.2126 * channel(color.red())
        + 0.7152 * channel(color.green())
        + 0.0722 * channel(color.blue())
    )


def contrast_ratio(color1: QColor, color2: QColor) -> float:
    """WCAG contrast ratio between two opaque colors (1-21)."""
    lighter, darker = sorted((relative_luminance(color1), relative_luminance(color2)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def ensure_contrast(color: QColor, against: QColor, ratio: float = 4.5) -> QColor:
    """Darken or lighten ``color`` just enough to reach ``ratio`` against ``against``."""
    if contrast_ratio(color, against) >= ratio:
        return color
    target = QColor("#000000" if relative_luminance(against) > 0.18 else "#ffffff")
    for step in range(1, 21):
        candidate = mix(color, target, step / 20)
        if contrast_ratio(candidate, against) >= ratio:
            return candidate
    return target


def contrast_text_for(color_str: str) -> str:
    """Black or white, whichever contrasts better with the given color."""
    color = QColor(color_str)
    if not color.isValid():
        return "#000000"
    white, black = QColor("#ffffff"), QColor("#000000")
    return "#ffffff" if contrast_ratio(color, white) >= contrast_ratio(color, black) else "#000000"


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
    primary_base = qcolor(result.setdefault("PRIMARY", "#2563eb"))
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

    # Secondary text and control outlines
    result.setdefault("MUTED_FG", mix(fg, bg, 0.28).name())
    result.setdefault("CONTROL_BORDER", mix(border, fg, 0.14).name())
    result.setdefault("BORDER_STRONG", mix(border, fg, 0.38).name())
    # Popup windows (menus, combo box lists, completer lists) share one edge and one corner.
    # macOS gives popups a translucent window (its style does so for menus and combo lists,
    # bec_widgets for completers) and draws the window edge itself along the rounded shape, so
    # the stylesheet draws none there. Elsewhere popups are opaque windows: corners stay square,
    # since rounded ones would show the window behind them, and the stylesheet draws the edge.
    on_macos = sys.platform == "darwin"
    result.setdefault("POPUP_EDGE", "transparent" if on_macos else result["CONTROL_BORDER"])
    result.setdefault("POPUP_RADIUS", result["RADIUS_MEDIUM"] if on_macos else "0px")

    # State layers: a neutral overlay, so hover and pressed read the same on every surface and
    # the foreground text stays readable.
    result.setdefault("HOVER_BG", _alpha(fg, 11 if dark else 7))
    result.setdefault("PRESSED_BG", _alpha(fg, 19 if dark else 13))

    # Neutral buttons get opaque steps of their own surface
    button_bg = qcolor(result["BUTTON_BG"])
    result.setdefault("BUTTON_HOVER_BG", mix(button_bg, fg, 0.11 if dark else 0.06).name())
    result.setdefault("BUTTON_PRESSED_BG", mix(button_bg, fg, 0.20 if dark else 0.13).name())

    # Filled controls move towards the page background's opposite on hover, then press darker
    away = QColor("#ffffff") if dark else QColor("#000000")
    hover_step = 0.06 if dark else 0.10
    result.setdefault("PRIMARY_HOVER", mix(primary, away, hover_step).name())
    result.setdefault("PRIMARY_PRESSED", mix(primary, QColor("#000000"), 0.16).name())

    # Semantic buttons keep their hue but always carry readable text
    for accent_key, on_key, prefix in (
        ("ACCENT_EMERGENCY", "ON_DANGER_BG", "DANGER"),
        ("ACCENT_SUCCESS", "ON_SUCCESS_BG", "SUCCESS"),
    ):
        on_color = QColor("#ffffff")
        filled = ensure_contrast(qcolor(result[accent_key]), on_color)
        result.setdefault(on_key, on_color.name())
        result.setdefault(f"{prefix}_BG", filled.name())
        result.setdefault(f"{prefix}_HOVER", mix(filled, away, hover_step).name())
        result.setdefault(f"{prefix}_PRESSED", mix(filled, QColor("#000000"), 0.16).name())
        result.setdefault(f"{prefix}_FOCUS", mix(filled, on_color, 0.7).name())

    # The primary colour drawn on a surface (accent text, links, tab underlines) stays readable
    # as text on every surface a control sits on. Fills (buttons, selections, checked boxes)
    # keep PRIMARY, which their ON_PRIMARY text is measured against.
    surfaces = (bg, card_bg, field_bg, qcolor(result["HEADER_BG"]))
    primary_fg = primary
    for surface in surfaces:
        primary_fg = ensure_contrast(primary_fg, surface, 4.5)
    result.setdefault("PRIMARY_FG", primary_fg.name())

    # Focus: clearly visible against the page, cards, fields and filled controls
    focus_ring = primary
    for surface in surfaces:
        focus_ring = ensure_contrast(focus_ring, surface, 3.0)
    result.setdefault("FOCUS_RING", focus_ring.name())
    result.setdefault("FOCUS_RING_FILLED", mix(primary, qcolor(result["ON_PRIMARY"]), 0.7).name())

    # Toggled surfaces: a tint of the primary color
    result.setdefault("TOGGLE_BG", _alpha(primary, 30 if dark else 18))
    result.setdefault("TOGGLE_HOVER_BG", _alpha(primary, 38 if dark else 24))
    result.setdefault("TOGGLE_PRESSED_BG", _alpha(primary, 46 if dark else 30))
    result.setdefault("TOGGLE_BORDER", _alpha(primary, 60))

    # Tracks of sliders, progress bars and the like; they must still read on the
    # tinted panel behind the cards, which is close to FIELD_BG in light themes. The light
    # step is the darkest that keeps a primary or success mark on the track at 3:1.
    result.setdefault("TRACK_BG", mix(field_bg, fg, 0.18 if dark else 0.25).name())

    # Scroll bars: translucent, so they sit quietly on any surface
    result.setdefault("SCROLL_HANDLE", _alpha(fg, 26 if dark else 28))
    result.setdefault("SCROLL_HANDLE_HOVER", _alpha(fg, 42 if dark else 44))
    result.setdefault("SCROLL_HANDLE_PRESSED", _alpha(fg, 58 if dark else 60))

    # Separators between docks and panes light up when they can be dragged
    result.setdefault("SPLITTER_HOVER", _alpha(primary, 60 if dark else 45))

    # Field tints for validation states
    result.setdefault("ERROR_BG", _alpha(qcolor(result["ACCENT_EMERGENCY"]), 10 if dark else 6))
    result.setdefault("WARNING_BG", _alpha(qcolor(result["ACCENT_WARNING"]), 10 if dark else 8))
    success = qcolor(result["ACCENT_SUCCESS"])
    result.setdefault("SUCCESS_TINT_BG", _alpha(success, 10 if dark else 6))

    # Soft cards: dock areas are cards on a canvas one step darker than the page (dark) or the
    # page itself (light, where the cards are white)
    result.setdefault("CANVAS", mix(bg, black, 0.30).name() if dark else bg.name())
    result.setdefault("CARD_SURFACE", bg.name() if dark else card_bg.name())
    result.setdefault("CARD_EDGE", mix(border, qcolor(result["CARD_SURFACE"]), 0.35).name())
    # The frame around the work area: side panel, menu and status bar, and the window's toolbar
    result.setdefault("SIDE_BG", card_bg.name())
    result.setdefault("SIDE_FG", fg.name())
    result.setdefault("SIDE_HOVER", result["HOVER_BG"])
    result.setdefault("BAR_BG", card_bg.name())
    result.setdefault("TOOL_BG", bg.name())
    result.setdefault("FRAME_EDGE", border.name())
    # Card corners; shapes nested in a card (group box panels, the plot panel) stay smaller
    result.setdefault("CARD_RADIUS", "8px")
    # Item views and fields
    result.setdefault("HEADER_FG", mix(fg, bg, 0.30).name())
    # Column header band of trees and tables: translucent, so it is one step off any surface
    result.setdefault("HEADER_BAND_BG", _alpha(fg, 10 if dark else 8))
    result.setdefault("HEADER_SEPARATOR", _alpha(fg, 16 if dark else 14))
    # Cell lines of grid trees (variant="grid"), where editors fill their cells
    result.setdefault("GRID_LINE", _alpha(fg, 14 if dark else 12))
    result.setdefault("ROW_ALT", result["ALT_BG"])
    result.setdefault("ROW_HOVER", _alpha(fg, 7 if dark else 4))
    # Tree rows use opaque tints: Qt paints a tree's ::item background twice per cell (row pass
    # and delegate) but its ::branch area once, so a translucent fill comes out uneven
    surface = qcolor(result["CARD_SURFACE"])
    result.setdefault("TREE_HOVER_BG", mix(surface, fg, 0.07 if dark else 0.04).name())
    result.setdefault("TREE_SELECTED_BG", mix(surface, primary, 0.26 if dark else 0.18).name())
    result.setdefault(
        "TREE_SELECTED_HOVER_BG", mix(surface, primary, 0.32 if dark else 0.24).name()
    )
    result.setdefault(
        "TREE_SELECTED_INACTIVE_BG", mix(surface, primary, 0.17 if dark else 0.12).name()
    )
    result.setdefault("FIELD_BG2", field_bg.name())
    result.setdefault("FIELD_EDGE", field_bg.name() if dark else border.name())
    result.setdefault("BTN_HOVER", mix(field_bg, fg, 0.08 if dark else 0.04).name())

    # Dock drop indicators (Qt-ADS CDockOverlayCross iconColors): #AARRGGBB, no rgba()
    def _argb(color: QColor, alpha: int) -> str:
        c = QColor(color)
        c.setAlpha(alpha)
        return c.name(QColor.NameFormat.HexArgb)

    card_surface = qcolor(result["CARD_SURFACE"])
    result.setdefault(
        "DOCK_CROSS_COLORS",
        " ".join(
            (
                f"Frame={_argb(primary, 255)}",
                f"Background={_argb(card_surface, 245)}",
                f"Overlay={_argb(primary, 70 if dark else 55)}",
                f"Arrow={_argb(primary, 255)}",
                f"Shadow={_argb(black, 110 if dark else 45)}",
            )
        ),
    )
    # Group boxes: a panel sunk from the card towards the canvas, with a soft edge, so it is clear
    # which controls belong to it (in light the panel is the canvas colour)
    result.setdefault(
        "PANEL_BG",
        mix(qcolor(result["CARD_SURFACE"]), qcolor(result["CANVAS"]), 0.6 if dark else 1.0).name(),
    )
    result.setdefault(
        "PANEL_EDGE", mix(qcolor(result["PANEL_BG"]), fg, 0.10 if dark else 0.09).name()
    )

    # Track of a switch that is off: clear as a shape on the page, cards, fields and group boxes,
    # and dark enough for its white thumb
    switch_off = qcolor(result["TRACK_BG"])
    for key in ("BG", "CARD_BG", "CARD_SURFACE", "FIELD_BG", "PANEL_BG"):
        switch_off = ensure_contrast(switch_off, qcolor(result[key]), 3.0)
    result.setdefault("SWITCH_OFF_BG", switch_off.name())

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
