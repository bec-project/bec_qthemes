"""Compatibility of the old material_icon import path, and palette building."""

import pytest
from qtpy.QtGui import QPalette

from bec_qthemes import apply_theme
from bec_qthemes._derive import contrast_ratio, qcolor
from bec_qthemes._palette import build_palette_from_mapping


def test_old_material_icon_import_path_still_works():
    from bec_qthemes import apply_theme, clear_svg_cache, material_icon  # noqa: F401
    from bec_qthemes._icon.material_icons import material_icon as mi_legacy
    from bec_qthemes._theme import AccentColors  # noqa: F401

    assert mi_legacy is material_icon


def test_editor_symbols_importable():
    from bec_qthemes.editor import ThemeWidget, WidgetInspector  # noqa: F401


def test_palette_maps_core_roles():
    mapping = {"BG": "#1e1f22", "FG": "#dfe1e5", "FIELD_BG": "#26272a", "PRIMARY": "#6089ef"}
    palette = build_palette_from_mapping(mapping)
    assert palette.color(QPalette.Window) == qcolor("#1e1f22")
    assert palette.color(QPalette.WindowText) == qcolor("#dfe1e5")
    assert palette.color(QPalette.Base) == qcolor("#26272a")
    assert palette.color(QPalette.Highlight) == qcolor("#6089ef")


def test_palette_disabled_group_is_dimmed():
    mapping = {"BG": "#1e1f22", "FG": "#ffffff", "FIELD_BG": "#000000"}
    palette = build_palette_from_mapping(mapping)
    active = palette.color(QPalette.Active, QPalette.Text)
    disabled = palette.color(QPalette.Disabled, QPalette.Text)
    assert disabled != active
    assert disabled.lightness() < active.lightness()


def test_accent_colors_default_modes():
    from bec_qthemes._theme import ACCENT_COLORS, AccentColors

    dark_default = AccentColors()
    assert dark_default.default.name() == ACCENT_COLORS["dark"]["ACCENT_DEFAULT"].lower()
    light = AccentColors(mode="light")
    assert light.default.name() == ACCENT_COLORS["light"]["ACCENT_DEFAULT"].lower()


def test_palette_sets_the_accent_role(qapp):
    apply_theme("dark")
    role = getattr(QPalette, "Accent", None)
    if role is None:
        pytest.skip("Qt without QPalette.Accent")
    assert qapp.palette().color(role).name() == qapp.theme.color("PRIMARY").name()


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_link_text_is_readable(qapp, theme):
    apply_theme(theme)
    palette = qapp.palette()
    assert contrast_ratio(palette.color(QPalette.Link), palette.color(QPalette.Base)) >= 4.5
    apply_theme("dark")


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_placeholder_text_is_readable(qapp, theme):
    apply_theme(theme)
    palette = qapp.palette()
    ratio = contrast_ratio(palette.color(QPalette.PlaceholderText), palette.color(QPalette.Base))
    assert ratio >= 4.5
    apply_theme("dark")
