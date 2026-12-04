# Material icons in QSS templates

QSS templates rendered by bec_qthemes can embed Google Material Symbols directly. The
`material_icon_url` filter (alias: `material_icon`) generates an SVG file with the requested
color/size/rotation and returns a `url(...)` reference to it. Icon data and rendering come from
the [bec_material_icons](https://github.com/bec-project/bec_material_icons) package.

## Syntax

```qss
QComboBox::down-arrow {
    image: {{ "arrow_drop_down" | material_icon_url(size="20,20", color=FG) }};
}

QToolButton[action="save"] {
    qproperty-icon: {{ "save" | material_icon_url(size="24,24", filled=true, color=PRIMARY) }};
}
```

### Parameters

| Parameter | Meaning | Default |
| --- | --- | --- |
| `size` | Icon dimensions as `"width,height"` | `"24,24"` |
| `color` | Theme variable (unquoted, e.g. `FG`) or literal color string | palette-derived |
| `filled` | Use the filled variant (`true`/`false`); falls back to outlined | `false` |
| `rotate` | Rotation in degrees around the icon center | `0` |

Unquoted argument values are resolved as theme variables, so `color=FG` uses the theme's
foreground; quoted values (`color="#ff0000"`) pass through literally.

`material_icon_path` works the same but returns the bare file path without the `url()` wrapper.

## Caching

Generated SVGs are cached per theme and package version under
`<cache base>/.cache/bec_qthemes/v<version>/<theme>/material_icons_svg/`. The cache base comes
from the bec_lib client `ServiceConfig` when available, else the user home. The active theme is
read from the `theme` application property, which `apply_theme()` and the theme editor both set.

Clear caches with:

```python
from bec_qthemes import clear_svg_cache
clear_svg_cache()                 # all themes, current version
clear_svg_cache("dark")           # one theme
clear_svg_cache(purge=True)       # remove the whole version cache root
```

## In Python code

For icons in Python (not QSS), use `bec_material_icons` directly — re-exported by bec_qthemes:

```python
from bec_qthemes import material_icon

icon = material_icon("home", convert_to_pixmap=False)   # palette-aware QIcon
pixmap = material_icon("science", size=(32, 32), color="#3b82f6")
```

Any icon name from https://fonts.google.com/icons is available (3479 outlined, 2253 filled).
