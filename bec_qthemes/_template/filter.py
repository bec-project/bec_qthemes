"""Template filters: material icons rendered as cached SVG files for QSS url()."""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path

from bec_material_icons import material_icon_svg
from qtpy.QtCore import QCoreApplication

from bec_qthemes._util import get_cache_root_path, package_version, sanitize_key

_logger = logging.getLogger(__name__)

# Memoized icon-file paths, keyed by theme + filename (cleared by clear_svg_cache)
_PATH_MEMO: dict[str, str] = {}


def _get_theme_cache_key() -> str:
    """Return a short theme key for cache directory segregation.

    Reads the ``theme`` application property set by ``apply_theme()`` and the
    theme editor. Falls back to ``"default"`` when unavailable (e.g. in tests
    without a QApplication).
    """
    app = QCoreApplication.instance()
    if app is not None:
        value = app.property("theme")
        if isinstance(value, str) and value:
            return sanitize_key(value)
    return "default"


def _fallback_cache_dir() -> Path:
    """Per-user temporary directory for icons when the configured cache cannot be written."""
    return Path(tempfile.gettempdir()) / f"bec_qthemes_{os.getuid()}"


def _write_atomic(path: Path, text: str) -> None:
    """Write ``text`` so that concurrent readers never see a partial file.

    Several processes can share one cache directory, also over a network file system.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(text)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def material_icon_url(icon_name: str | int | float, **kwargs) -> str:
    """Generate a material icon as a cached SVG file and return a ``url(...)`` to it.

    Usage in QSS templates::

        {{ "home" | material_icon_url(size="24,24", color=FG) }}
        {{ "settings" | material_icon_url(size="32,32", filled=true) }}

    Args:
        icon_name: The material icon name.
        size: Icon size as ``"width,height"`` string (default ``"24,24"``).
        color: Color string resolved by the template engine (optional).
        filled: Use the filled variant (``true``/``false``, default ``false``).
        rotate: Rotation in degrees (default 0).

    Returns:
        ``url(<svg path>)`` for use in QSS, or ``""`` on error (logged).
    """
    if not isinstance(icon_name, str):
        _logger.error("Icon name must be a string, got %s", type(icon_name))
        return ""

    color = kwargs.get("color")
    filled = str(kwargs.get("filled", "false")).lower() == "true"
    try:
        width, height = (int(v) for v in str(kwargs.get("size", "24,24")).split(","))
    except ValueError:
        width, height = 24, 24

    try:
        rotate = int(kwargs.get("rotate", 0))
        theme_key = _get_theme_cache_key()
        color_part = (str(color) if color else "auto").replace("#", "").replace("/", "_")
        color_part = color_part.replace(":", "_").replace(" ", "").replace("(", "").replace(")", "")
        color_part = color_part.replace(",", "-").replace("%", "p")
        filename = f"{icon_name}_{width}x{height}_{color_part}_{filled}_{rotate}.svg"
        cache_dir = get_cache_root_path(package_version()) / theme_key / "material_icons_svg"
        file_path = cache_dir / filename

        memo_key = f"mi:{theme_key}:{filename}"
        memoized = _PATH_MEMO.get(memo_key)
        if memoized:
            return f"url({memoized})"
        if not file_path.exists():
            svg = material_icon_svg(
                icon_name,
                size=(width, height),
                color=str(color) if color else None,
                rotate=rotate,
                filled=filled,
            )
            try:
                _write_atomic(file_path, svg)
            except OSError:
                # Read-only or full cache location: icons must not vanish from the GUI.
                _logger.warning("Icon cache %s is not writable, using a temporary one", cache_dir)
                file_path = _fallback_cache_dir() / theme_key / filename
                _write_atomic(file_path, svg)
        path_str = file_path.as_posix()
        _PATH_MEMO[memo_key] = path_str
        return f"url({path_str})"
    except Exception:
        _logger.exception("Error generating material icon %r as SVG", icon_name)
        return ""


def material_icon_path(icon_name: str | int | float, **kwargs) -> str:
    """Like :func:`material_icon_url` but returns the bare file path."""
    url_result = material_icon_url(icon_name, **kwargs)
    if url_result.startswith("url(") and url_result.endswith(")"):
        return url_result[4:-1]
    return url_result
