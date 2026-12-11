"""Shared utilities: string replacement, cache locations, package version."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def package_version() -> str:
    """Return the installed bec_qthemes version (``0.0.0`` when unavailable)."""
    try:
        from importlib.metadata import version

        return version("bec_qthemes")
    except Exception:
        return "0.0.0"


def multi_replace(target: str, replacements: dict[str, str]) -> str:
    """Replace every key of ``replacements`` in ``target`` in a single pass.

    See https://gist.github.com/bgusach/a967e0587d6e01e889fd1d776c5f3729.
    """
    if not replacements:
        return target
    replacements_sorted = sorted(replacements, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(key) for key in replacements_sorted))
    return pattern.sub(lambda match: replacements[match.group()], target)


def sanitize_key(name: str) -> str:
    """Return a filesystem-safe key (lowercase, spaces -> ``-``, strip invalid)."""
    name = name.strip().lower().replace(" ", "-")
    name = re.sub(r"[^a-z0-9._-]", "_", name)
    name = re.sub(r"_+", "_", name).strip("_.-")
    return name or "default"


@lru_cache(maxsize=1)
def _cache_base_path() -> Path:
    """Return the base directory for bec_qthemes caches.

    When bec_lib is available, the location comes from the client ServiceConfig
    (so caches land in the writable per-deployment location, e.g. on NFS-mounted
    beamline nodes). Without bec_lib the user home is used, keeping the package
    usable standalone.
    """
    try:
        from bec_lib.service_config import ServiceConfig

        base = Path(ServiceConfig(config_name="client").model.widgets_settings.base_path)
        return base.expanduser()
    except Exception:
        return Path.home()


def get_cache_root_path(version: str) -> Path:
    """Return the versioned cache root for generated SVG assets.

    The directory also carries the icon package version: new icon sources must not be
    shadowed by SVG files cached from an older bec_material_icons.
    """
    from bec_material_icons import __version__ as icons_version

    return _cache_base_path() / ".cache" / "bec_qthemes" / f"v{version}-icons{icons_version}"


def user_themes_dir() -> Path:
    """Directory for user-created themes (the editor writes here, never into the package)."""
    return Path.home() / ".config" / "bec_qthemes" / "themes"
