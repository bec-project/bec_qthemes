# bec_qthemes

Token-based Qt theming for the BEC ecosystem: XML color themes + a QSS template with
[Material Symbols](https://fonts.google.com/icons) icon support, applied at runtime with a single
call. Icons come from the standalone
[bec_material_icons](https://github.com/bec-project/bec_material_icons) package, which can also be
used without bec_qthemes.

## Usage

```python
from qtpy.QtWidgets import QApplication
from bec_qthemes import apply_theme, theme_icon

app = QApplication([])
apply_theme("dark")  # or "light", a user theme name, or a Path to a theme XML

button.setIcon(theme_icon("home"))
button.setIcon(theme_icon("check_circle", "ACCENT_SUCCESS"))
```

`theme_icon()` returns a `QIcon` that looks up its color at every paint, so it follows theme switches
without extra code. Use `material_icon()` for a pixmap or a fixed color.

Widgets that paint or style themselves use `theme_colors()` (the main theme colors as `QColor`),
`css()` (a color as a QSS `rgba()` string) and `crisp_icon()` / `crisp_pixmap()` (icons rendered for
the screen of one widget).

`apply_theme()` renders the QSS template with the theme's tokens, sets a matching `QPalette`,
recolors pyqtgraph plots (when pyqtgraph is installed), and exposes the active theme on the
application object:

```python
# "dark"
app.theme.theme
# QColor
app.theme.color("PRIMARY")
# semantic accents (.default/.warning/.emergency/.success/.highlight)
app.theme.accent_colors
# corner radius in pixels
app.theme.radius("CARD_RADIUS")
# Qt signal emitted on theme switches
app.theme.theme_changed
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

## Design model

Every control follows one interaction model, defined at the top of `theme_base.qss`:

| State | Look |
| --- | --- |
| Hover | Neutral overlay `HOVER_BG`, one lighter step on filled controls; fields strengthen their outline |
| Pressed | Neutral overlay `PRESSED_BG`, one darker step on filled controls; text colors never flip |
| Focus | 2px ring `FOCUS_RING`; padding shrinks by one pixel, so nothing moves |
| Toggled | Tint `TOGGLE_BG` on tool buttons, solid `PRIMARY` on push buttons |
| Selected | Solid `PRIMARY` with `ON_PRIMARY` text |
| Disabled | `DISABLED_*` tokens on every variant, including default and semantic buttons |

Filled controls and their text reach 4.5:1 contrast in the built-in themes (`tests/test_design_tokens.py`).

## Effects

Stylesheets cannot animate, so motion lives in the opt-in `bec_qthemes.effects` module. Nothing is
installed automatically. The gallery has a page showing all of them.

```python
from bec_qthemes.effects import add_elevation, animate, enable_hover_glow

# replaces a running animation of the same property
animate(panel, b"maximumHeight", 240)
# soft spot of light following the mouse
enable_hover_glow(card, radius=8)
# soft drop shadow; not for plots or OpenGL content
add_elevation(card)
```

Set `BEC_WIDGETS_REDUCED_MOTION=1` to make animations jump to their end value.

## Theming model

Themes are flat token maps stored as XML (`bec_qthemes/themes/*.xml`). Core tokens: `PRIMARY`,
`PRIMARY_LIGHT`, `PRIMARY_DARK`, `ON_PRIMARY`, `BG`, `CARD_BG`, `FIELD_BG`, `FG`, `BORDER`,
`ACCENT_*`, `RADIUS_*`. Everything else (`HOVER_BG`, `FOCUS_RING`, `DISABLED_*`, `ALT_BG`, plot
colors, ...) is derived automatically by `bec_qthemes._derive.normalize_mapping` and can be overridden per theme.

`PRIMARY` is the fill of buttons, selections and checked boxes. Where the primary colour is drawn
on a surface instead (accent text, links, tab underlines, marks in custom widgets), use
`PRIMARY_FG`: the same hue, lifted until it reads at 4.5:1 on the page, cards, fields and headers.
Widgets read it with `QApplication.instance().theme.color("PRIMARY_FG")`.

The frame around the work area has its own tokens: `SIDE_BG`, `SIDE_FG` and `SIDE_HOVER` for the
side panel, `BAR_BG` for the menu and status bar, `TOOL_BG` for the window's toolbar and
`FRAME_EDGE` for the lines between them. A theme that leaves them out gets the card, page, text and
border colours.

The stylesheet template (`bec_qthemes/qss/theme_base.qss`) references tokens as `{{ TOKEN }}` and
material icons as `{{ "name" | material_icon_url(size="16,16", color=FG) }}` — see
[MATERIAL_ICONS_USAGE.md](MATERIAL_ICONS_USAGE.md).

## Installation

```bash
pip install bec_qthemes
```

Requires Python ≥ 3.11 and a qtpy-supported Qt binding. `bec_lib` and `pyqtgraph` are optional:
with `bec_lib` present the icon cache lands in the location configured by the client
`ServiceConfig`; without it, `~/.cache/bec_qthemes` is used.

## Development

```bash
pip install -e '.[dev]'
python -m pytest --random-order tests/
ruff format .
ruff check --fix .
```

## License

BSD 3-Clause, see [LICENSE](LICENSE). The template engine is derived from
[PyQtDarkTheme](https://github.com/5yutan5/PyQtDarkTheme) (MIT); its notice is kept in
[THIRD-PARTY-LICENCES](THIRD-PARTY-LICENCES).
