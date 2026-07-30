# bec_qthemes

Token-based Qt theming for the BEC ecosystem: XML color themes + a QSS template with
[Material Symbols](https://fonts.google.com/icons) icon support, applied at runtime with a single
call. Icons come from the standalone
[bec_material_icons](https://github.com/bec-project/bec_material_icons) package, which can also be
used without bec_qthemes.

## Usage

```python
from qtpy.QtWidgets import QApplication
from bec_qthemes import apply_theme, material_icon

app = QApplication([])
apply_theme("dark")            # or "light", a user theme name, or a Path to a theme XML

button.setIcon(material_icon("home", convert_to_pixmap=False))
```

`apply_theme()` renders the QSS template with the theme's tokens, sets a matching `QPalette`,
recolors pyqtgraph plots (when pyqtgraph is installed), and exposes the active theme on the
application object:

```python
app.theme.theme            # "dark"
app.theme.color("PRIMARY") # QColor
app.theme.accent_colors    # semantic accents (.default/.warning/.emergency/.success/.highlight)
app.theme.theme_changed    # Qt signal emitted on theme switches
```

## Widget gallery

A gallery app showcases every styled widget family in all themes — use it to inspect a theme or
verify stylesheet changes:

```bash
bec-qthemes-gallery                      # interactive, with theme switching + editor
bec-qthemes-gallery --screenshot-dir shots --themes dark,light   # offscreen PNG capture
```

## Theme editor

`bec-qthemes-editor` (or `from bec_qthemes.editor import ThemeWidget`) opens a floating live
editor: pick colors, auto-derive a consistent palette from BG/FG/PRIMARY, inspect widgets to grab
QSS selectors, and save custom themes. Built-in themes are read-only; edits are written to
`~/.config/bec_qthemes/themes/` and shadow the built-ins by name.

## Theming model

Themes are flat token maps stored as XML (`bec_qthemes/themes/*.xml`). Core tokens: `PRIMARY`,
`PRIMARY_LIGHT`, `PRIMARY_DARK`, `ON_PRIMARY`, `BG`, `CARD_BG`, `FIELD_BG`, `FG`, `BORDER`,
`ACCENT_*`, `RADIUS_*`. Everything else (`HOVER_BG`, `DISABLED_*`, `ALT_BG`, plot colors, ...) is
derived automatically by `bec_qthemes._derive.normalize_mapping` and can be overridden per theme.

The stylesheet template (`bec_qthemes/qss/theme_base.qss`) references tokens as `{{ TOKEN }}` and
material icons as `{{ "name" | material_icon_url(size="16,16", color=FG) }}` — see
[MATERIAL_ICONS_USAGE.md](MATERIAL_ICONS_USAGE.md).

## Installation

```bash
pip install -e ./bec_material_icons
pip install -e ./bec_qthemes[dev]
```

Requires Python ≥ 3.10 and a qtpy-supported Qt binding. `bec_lib` and `pyqtgraph` are optional:
with `bec_lib` present the icon cache lands in the location configured by the client
`ServiceConfig`; without it, `~/.cache/bec_qthemes` is used.

## Development

```bash
python -m pytest --random-order tests/
black . --line-length=100 --skip-magic-trailing-comma
isort . --line-length=100 --profile=black --multi-line=3 --trailing-comma
```

See [AUDIT.md](AUDIT.md) for the 2026-07 technical audit that motivated the current structure.
