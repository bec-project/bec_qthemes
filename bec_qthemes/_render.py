"""QSS rendering."""

from __future__ import annotations

from bec_qthemes._template import render_template


def render_qss(vars_map: dict[str, str], template: str) -> str:
    """Render a QSS template against a (normalized) token mapping.

    Placeholders are ``{{ VAR }}`` and ``{{ "icon" | material_icon_url(...) }}``.

    Raises:
        ValueError: If the template uses tokens the mapping doesn't have; names all of them.
    """
    return render_template(template, vars_map)
