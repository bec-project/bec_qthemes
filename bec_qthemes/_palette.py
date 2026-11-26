"""QPalette construction from a theme token mapping."""

from __future__ import annotations

from qtpy.QtGui import QPalette

from bec_qthemes._derive import ensure_contrast, is_dark, mix, qcolor


def build_palette_from_mapping(mapping: dict[str, str]) -> QPalette:
    """Create a QPalette from a theme mapping using Qt roles sensibly.

    Variables (all optional; smart fallbacks used if missing):
      BG, FG, FIELD_BG, CARD_BG, PRIMARY, ON_PRIMARY, BORDER,
      BUTTON_BG, ALT_BG, HEADER_BG, SEPARATOR
    """
    bg = qcolor(mapping.get("BG", "#0f1115"))
    fg = qcolor(mapping.get("FG", "#e8ebf1"))
    base = qcolor(mapping.get("FIELD_BG", "#10131a"))
    card = qcolor(mapping.get("CARD_BG", "#171a21"))
    border = qcolor(mapping.get("BORDER", "#2a2f3a"))
    primary = qcolor(mapping.get("PRIMARY", "#3b82f6"))
    on_primary = qcolor(mapping.get("ON_PRIMARY", "#ffffff"))

    button_bg = qcolor(mapping.get("BUTTON_BG", card.name()))
    separator = qcolor(mapping.get("SEPARATOR", border.name()))
    alt_bg = (
        qcolor(mapping["ALT_BG"])
        if "ALT_BG" in mapping
        else mix(base, fg if is_dark(base) else bg, 0.06)
    )
    header_bg = (
        qcolor(mapping["HEADER_BG"])
        if "HEADER_BG" in mapping
        else mix(card, fg if is_dark(card) else bg, 0.07)
    )

    # Legacy bevel roles derived from header/separator so headers don't pick BORDER
    light1 = header_bg.lighter(125)
    light2 = header_bg.lighter(112)
    darkline = separator.darker(120)
    shadow = separator.darker(150)

    link = (
        qcolor(mapping["PRIMARY_FG"]) if "PRIMARY_FG" in mapping else ensure_contrast(primary, base)
    )

    palette = QPalette()
    placeholder_role = getattr(QPalette, "PlaceholderText", None)
    accent_role = getattr(QPalette, "Accent", None)  # Qt >= 6.6

    common_roles = {
        QPalette.Window: bg,
        QPalette.WindowText: fg,
        QPalette.Base: base,
        QPalette.AlternateBase: alt_bg,
        QPalette.Text: fg,
        QPalette.Button: button_bg,
        QPalette.ButtonText: fg,
        QPalette.BrightText: on_primary,
        QPalette.ToolTipBase: card,
        QPalette.ToolTipText: fg,
        QPalette.Link: link,
        QPalette.LinkVisited: link,
        QPalette.Highlight: primary,
        QPalette.HighlightedText: on_primary,
        QPalette.Mid: header_bg,
        QPalette.Dark: darkline,
        QPalette.Shadow: shadow,
        QPalette.Light: light1,
        QPalette.Midlight: light2,
    }
    for group in (QPalette.Active, QPalette.Inactive):
        for role, color in common_roles.items():
            palette.setColor(group, role, color)
        if placeholder_role is not None:
            palette.setColor(group, placeholder_role, ensure_contrast(mix(fg, base, 0.55), base))
        if accent_role is not None:
            palette.setColor(group, accent_role, primary)

    # Disabled — keep surfaces, dim text & selection
    dim_fg = mix(fg, base, 0.45)
    disabled_overrides = {
        QPalette.WindowText: dim_fg,
        QPalette.Text: dim_fg,
        QPalette.Button: mix(button_bg, base, 0.2),
        QPalette.ButtonText: dim_fg,
        QPalette.ToolTipText: dim_fg,
        QPalette.Highlight: mix(primary, base, 0.75),
    }
    for role, color in {**common_roles, **disabled_overrides}.items():
        palette.setColor(QPalette.Disabled, role, color)
    if placeholder_role is not None:
        palette.setColor(QPalette.Disabled, placeholder_role, mix(fg, base, 0.7))
    if accent_role is not None:
        palette.setColor(QPalette.Disabled, accent_role, disabled_overrides[QPalette.Highlight])

    return palette
