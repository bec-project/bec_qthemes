"""Backward-compatible import path for the pre-restructure module layout.

The implementation moved to focused modules:

- palette: :mod:`bec_qthemes._palette`
- token derivation: :mod:`bec_qthemes._derive`
- QSS rendering: :mod:`bec_qthemes._render`
- theme XML IO / data paths: :mod:`bec_qthemes._theme_io`
- editor GUI + inspector: :mod:`bec_qthemes.editor`

Import from those modules in new code.
"""

from bec_qthemes._derive import DEFAULT_RADIUS, DEFAULT_THEMES, RADIUS_KEYS
from bec_qthemes._derive import normalize_mapping
from bec_qthemes._derive import normalize_mapping as _augment_mapping_with_derived
from bec_qthemes._palette import build_palette_from_mapping
from bec_qthemes._render import render_qss
from bec_qthemes._theme_io import (
    QSS_PATH,
    THEMES_PATH,
    list_qss_files,
    list_theme_files,
    read_theme_xml,
    write_theme_xml,
)
from bec_qthemes.editor import ThemeWidget, WidgetInspector, main

__all__ = [
    "DEFAULT_RADIUS",
    "DEFAULT_THEMES",
    "RADIUS_KEYS",
    "QSS_PATH",
    "THEMES_PATH",
    "ThemeWidget",
    "WidgetInspector",
    "build_palette_from_mapping",
    "list_qss_files",
    "list_theme_files",
    "main",
    "normalize_mapping",
    "_augment_mapping_with_derived",
    "read_theme_xml",
    "render_qss",
    "write_theme_xml",
]
