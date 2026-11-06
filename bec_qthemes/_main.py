"""Public entry point: apply a theme to a Qt application or widget."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from qtpy.QtWidgets import QApplication, QWidget

from bec_qthemes._derive import normalize_mapping
from bec_qthemes._palette import build_palette_from_mapping
from bec_qthemes._pyqtgraph import apply_pyqtgraph_theme
from bec_qthemes._render import render_qss
from bec_qthemes._theme import Theme
from bec_qthemes._theme_io import QSS_PATH, find_theme_file, read_theme_xml

_SIGNATURE_PROPERTY = "_bec_qthemes_applied_signature"

logger = logging.getLogger(__name__)


def _resolve_theme_path(theme: str | Path) -> Path:
    """Resolve a theme name or path to the theme XML file."""
    if isinstance(theme, Path):
        return theme
    resolved = find_theme_file(theme)
    if resolved is None and theme.endswith(".xml") and Path(theme).is_file():
        resolved = Path(theme)
    if resolved is None:
        raise FileNotFoundError(f"Theme '{theme}' not found in built-in or user themes.")
    return resolved


def _file_fingerprint(path: Path) -> str:
    """Return a content hash of a file, or an empty string if it cannot be read."""
    try:
        return hashlib.blake2b(Path(path).read_bytes(), digest_size=16).hexdigest()
    except OSError:
        return ""


def apply_mapping(
    theme_name: str,
    mapping: dict[str, str],
    template: str,
    additional_qss: str = "",
    target: QWidget | QApplication | None = None,
) -> None:
    """Apply an already loaded theme mapping to an application or widget.

    A widget target gets only the stylesheet: the global theme (palette, ``app.theme``, the
    ``theme`` application property, pyqtgraph) stays untouched.

    Args:
        theme_name: Name reported through ``app.theme``.
        mapping: Theme tokens; missing tokens are derived.
        template: QSS template text.
        additional_qss: Extra QSS appended to the rendered stylesheet.
        target: Where to apply the stylesheet. ``None`` applies application-wide.

    Raises:
        RuntimeError: If no QApplication instance exists.
        ValueError: If placeholders are unresolved.
    """
    app = QApplication.instance()
    if not app:
        raise RuntimeError("QApplication instance not found. Please create a QApplication first.")

    mapping = normalize_mapping(mapping)

    if target is not None and not isinstance(target, QApplication):
        stylesheet = render_qss(mapping, template)
        target.setStyleSheet(f"{stylesheet}\n{additional_qss}" if additional_qss else stylesheet)
        return

    # Expose the theme name for icon-cache segregation BEFORE rendering. Rendering comes first:
    # a broken template must leave the running theme fully intact.
    previous_theme = app.property("theme")
    app.setProperty("theme", theme_name)
    try:
        stylesheet = render_qss(mapping, template)
    except Exception:
        app.setProperty("theme", previous_theme)
        raise

    app.setPalette(build_palette_from_mapping(mapping))
    app.setStyleSheet(f"{stylesheet}\n{additional_qss}" if additional_qss else stylesheet)

    try:
        apply_pyqtgraph_theme(mapping)
    except Exception:
        # Never let plot-widget teardown races break theming.
        logger.warning("pyqtgraph theme sync failed", exc_info=True)

    # Maintain the app.theme object consumers connect to (theme_changed signal).
    current = getattr(app, "theme", None)
    if isinstance(current, Theme):
        current.change_theme(theme_name, mapping)
    else:
        app.theme = Theme(theme_name, mapping, parent=app)

    # Any previous apply_theme() signature no longer describes what is on screen.
    app.setProperty(_SIGNATURE_PROPERTY, None)


def apply_theme(
    theme: str | Path,
    additional_qss: str = "",
    target: QWidget | QApplication | None = None,
    qss_template_path: Path | None = None,
) -> None:
    """Apply a theme from an XML file and a QSS template to an application or widget.

    Args:
        theme: Theme name (e.g. ``"dark"``, ``"light"``, or a user theme name)
            or a path to a theme XML file.
        additional_qss: Extra QSS appended to the rendered stylesheet.
        target: Where to apply the stylesheet. ``None`` applies application-wide.
        qss_template_path: Alternative QSS template; defaults to the built-in
            ``theme_base.qss``.

    Raises:
        RuntimeError: If no QApplication instance exists.
        FileNotFoundError: If the theme cannot be resolved.
        ValueError: If the theme XML is invalid or placeholders are unresolved.
    """
    app = QApplication.instance()
    if not app:
        raise RuntimeError("QApplication instance not found. Please create a QApplication first.")

    if qss_template_path is None:
        qss_template_path = QSS_PATH
    theme_path = _resolve_theme_path(theme)

    # Skip redundant application-wide re-application of the identical theme
    # (theme file, template file and additional_qss all unchanged, contents included).
    signature = "|".join(
        (
            str(theme_path),
            _file_fingerprint(theme_path),
            str(qss_template_path),
            _file_fingerprint(qss_template_path),
            str(hash(additional_qss)),
        )
    )
    app_wide = target is None or isinstance(target, QApplication)
    if (
        app_wide
        and app.property(_SIGNATURE_PROPERTY) == signature
        and isinstance(getattr(app, "theme", None), Theme)
    ):
        return

    theme_name, mapping = read_theme_xml(theme_path)
    template = Path(qss_template_path).read_text(encoding="utf-8")
    apply_mapping(theme_name, mapping, template, additional_qss, target)

    # Record the completed application last, so a failure above never leaves a
    # stale guard that would silently skip the retry.
    if app_wide:
        app.setProperty(_SIGNATURE_PROPERTY, signature)
