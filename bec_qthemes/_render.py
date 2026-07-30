"""QSS rendering: variable substitution plus template-filter processing."""

from __future__ import annotations

import re

from bec_qthemes._template import render_template

_UNRESOLVED_RE = re.compile(r"%%([A-Z0-9_]+)%%")


def render_qss(vars_map: dict[str, str], template: str) -> str:
    """Render a QSS template against a (normalized) token mapping.

    Supports two placeholder styles:
      - ``{{ VAR }}`` and ``{{ "icon" | material_icon_url(...) }}`` — the
        template engine (used by the shipped ``theme_base.qss``).
      - ``%%VAR%%`` — plain substitution, kept for external/legacy templates.

    Raises:
        ValueError: If placeholders remain unresolved after rendering (the
            template engine collects all missing ``{{ VAR }}`` names itself).
    """
    qss = template
    for key, value in vars_map.items():
        qss = qss.replace(f"%%{key}%%", value)

    qss = render_template(qss, vars_map)

    missing = sorted({match.group(1) for match in _UNRESOLVED_RE.finditer(qss)})
    if missing:
        raise ValueError(f"Unresolved stylesheet placeholders: {missing}")
    return qss
