"""Theme XML reading/writing and theme/template discovery.

Built-in themes and the QSS template ship as read-only package data
(``bec_qthemes/themes``, ``bec_qthemes/qss``). User-created themes are stored
in :func:`bec_qthemes._util.user_themes_dir` — the package directory is never
written to at runtime.
"""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from bec_qthemes._derive import DEFAULT_THEMES, is_dark, qcolor
from bec_qthemes._util import user_themes_dir

PACKAGE_ROOT = Path(__file__).parent
THEMES_PATH = PACKAGE_ROOT / "themes"
QSS_DIR = PACKAGE_ROOT / "qss"
QSS_PATH = QSS_DIR / "theme_base.qss"


def read_theme_xml(path: Path) -> tuple[str, dict[str, str]]:
    """Read a theme XML file; return ``(theme_name, mapping)``.

    Raises:
        ValueError: If the file is unreadable, empty, or not a valid theme XML.
    """
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Cannot read theme XML '{path}': {exc}") from exc
    if not text.strip():
        raise ValueError(f"Theme XML '{path}' is empty.")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML in '{path}': {exc}") from exc
    if root.tag != "theme":
        raise ValueError(f"Theme XML '{path}' must have root <theme>, got <{root.tag}>.")

    theme_name = root.attrib.get("name", Path(path).stem)
    mapping: dict[str, str] = {}
    for element in root.findall("./color"):
        name = element.attrib.get("name")
        value = (element.text or "").strip() or element.attrib.get("value", "").strip()
        if name and value:
            mapping[name] = value

    mode = (root.attrib.get("mode", "") or mapping.get("THEME_MODE", "")).strip().lower()
    if mode in ("dark", "light"):
        mapping.setdefault("THEME_MODE", mode)
        mapping.setdefault("IS_DARK", "true" if mode == "dark" else "false")
    return theme_name, mapping


def write_theme_xml(path: Path, theme_name: str, mapping: dict[str, str]) -> None:
    """Write a theme mapping as XML, stamping the light/dark mode on the root."""
    mode = (mapping.get("THEME_MODE") or "").strip().lower()
    if mode not in ("dark", "light"):
        mode = "dark" if is_dark(qcolor(mapping.get("BG", "#0f1115"))) else "light"
    mapping = dict(mapping)
    mapping.setdefault("THEME_MODE", mode)
    mapping.setdefault("IS_DARK", "true" if mode == "dark" else "false")

    root = ET.Element("theme", {"name": theme_name, "mode": mode})
    for key, value in mapping.items():
        element = ET.SubElement(root, "color", {"name": key})
        element.text = value
    ET.indent(root, space="  ")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def find_theme_file(theme: str) -> Path | None:
    """Resolve a theme name to an XML path (user themes shadow built-ins)."""
    for directory in (user_themes_dir(), THEMES_PATH):
        for candidate in (
            directory / f"{theme}.xml",
            directory / f"{theme.replace('_', ' ').title()}.xml",
        ):
            if candidate.exists():
                return candidate
    return None


def list_theme_files() -> list[Path]:
    """Return all available theme XMLs (built-in first, then user themes)."""
    files = sorted(THEMES_PATH.glob("*.xml"))
    user_dir = user_themes_dir()
    if user_dir.is_dir():
        files += sorted(user_dir.glob("*.xml"))
    return files


def list_qss_files() -> list[Path]:
    """Return available QSS templates shipped with the package."""
    return sorted(QSS_DIR.glob("*.qss"))


def ensure_default_user_themes(target_dir: Path | None = None) -> None:
    """Seed the user themes directory with the default editable themes (once)."""
    user_dir = Path(target_dir) if target_dir is not None else user_themes_dir()
    if user_dir.is_dir() and any(user_dir.glob("*.xml")):
        return
    for name, mapping in DEFAULT_THEMES:
        write_theme_xml(user_dir / f"{name}.xml", name, mapping)
