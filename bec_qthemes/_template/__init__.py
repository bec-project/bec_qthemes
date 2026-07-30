"""Template system for QSS processing with material icon support."""

from __future__ import annotations

from bec_qthemes._template.engine import MissingTemplateVariables, Template
from bec_qthemes._template.filter import material_icon_path, material_icon_url

TEMPLATE_FILTERS = {
    "material_icon_url": material_icon_url,
    "material_icon": material_icon_url,  # alias for convenience
    "material_icon_path": material_icon_path,
}


def render_template(template_text: str, variables: dict[str, str]) -> str:
    """Render a QSS template with material icon support.

    Args:
        template_text: QSS template with placeholders like
            ``{{ FG }}`` or ``{{ "icon_name" | material_icon(size="24,24") }}``.
        variables: Variables to substitute (e.g. PRIMARY, BG, ...).

    Returns:
        Rendered QSS with material icons and variables resolved.
    """
    template = Template(template_text, TEMPLATE_FILTERS)
    return template.render(variables)


__all__ = [
    "MissingTemplateVariables",
    "Template",
    "TEMPLATE_FILTERS",
    "render_template",
    "material_icon_url",
    "material_icon_path",
]
