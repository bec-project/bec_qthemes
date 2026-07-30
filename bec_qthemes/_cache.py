"""Clearing of bec_qthemes icon caches (on-disk SVG files and in-memory memo tables)."""

from __future__ import annotations

import shutil
from pathlib import Path

from bec_qthemes._util import get_cache_root_path, package_version, sanitize_key


def _rmdir_if_empty(path: Path) -> None:
    try:
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    except OSError:
        pass


def _clear_disk(theme_key: str | None = None, purge: bool = False) -> None:
    root = get_cache_root_path(package_version())
    if not root.exists():
        return

    def _clear_under(base: Path) -> None:
        if purge:
            shutil.rmtree(base, ignore_errors=True)
            return
        for name in ("svg_cache", "material_icons_svg"):
            shutil.rmtree(base / name, ignore_errors=True)
        _rmdir_if_empty(base)

    if theme_key:
        _clear_under(root / sanitize_key(theme_key))
        _rmdir_if_empty(root)
    elif purge:
        # Full purge removes the whole bec_qthemes cache tree, including
        # orphaned version directories left behind by earlier releases.
        shutil.rmtree(root.parent, ignore_errors=True)
    else:
        for child in list(root.iterdir()):
            if child.is_dir():
                _clear_under(child)
        _rmdir_if_empty(root)


def _clear_memory() -> None:
    from bec_material_icons import clear_icon_cache

    from bec_qthemes._template import filter as template_filter

    template_filter._PATH_MEMO.clear()
    clear_icon_cache()


def clear_svg_cache(theme_key: str | None = None, purge: bool = False) -> None:
    """Clear generated SVG icon caches (disk + memory).

    Args:
        theme_key: Clear only this theme's cache directory; ``None`` clears all
            theme caches for the current package version.
        purge: Remove the entire theme folder (or the whole version cache root
            when ``theme_key`` is None) instead of only the known subfolders.

    Safe to call at any time; missing paths are ignored.
    """
    _clear_disk(theme_key, purge=purge)
    _clear_memory()
