"""Compatibility of legacy import paths (used by bec_widgets) and palette building."""

from qtpy.QtGui import QPalette

from bec_qthemes._derive import qcolor
from bec_qthemes._palette import build_palette_from_mapping


def test_legacy_import_paths_still_work():
    from bec_qthemes import apply_theme, clear_svg_cache, material_icon  # noqa: F401
    from bec_qthemes._icon.material_icons import material_icon as mi_legacy
    from bec_qthemes._theme import AccentColors  # noqa: F401
    from bec_qthemes.qss_editor.qss_editor import THEMES_PATH
    from bec_qthemes.qss_editor.qss_editor import build_palette_from_mapping as legacy_palette
    from bec_qthemes.qss_editor.qss_editor import read_theme_xml

    assert mi_legacy is material_icon
    assert legacy_palette is build_palette_from_mapping
    assert (THEMES_PATH / "dark.xml").is_file()


def test_editor_symbols_importable():
    from bec_qthemes.editor import ThemeWidget, WidgetInspector  # noqa: F401
    from bec_qthemes.qss_editor.qss_editor import ThemeWidget as LegacyThemeWidget

    assert LegacyThemeWidget is ThemeWidget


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
