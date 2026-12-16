"""BEC Qt themes: token-based QSS theming with Material Symbols icon support."""

from bec_material_icons import material_icon

from bec_qthemes._cache import clear_svg_cache
from bec_qthemes._colors import css, theme_colors
from bec_qthemes._icons import DPR_EVENTS, crisp_icon, crisp_pixmap, theme_icon
from bec_qthemes._main import apply_theme
from bec_qthemes._theme import AccentColors, Theme
from bec_qthemes._util import package_version

__version__ = package_version()

__all__ = [
    # Icons (re-exported from bec_material_icons)
    "material_icon",
    # Icons that follow the theme
    "theme_icon",
    # For widgets that paint or style themselves
    "theme_colors",
    "css",
    "crisp_icon",
    "crisp_pixmap",
    "DPR_EVENTS",
    # Theming
    "apply_theme",
    "clear_svg_cache",
    "Theme",
    "AccentColors",
]
