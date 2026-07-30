"""Gallery main window, theme switching, and screenshot mode."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from qtpy.QtCore import QCoreApplication, Qt
from qtpy.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from bec_qthemes import apply_theme, material_icon
from bec_qthemes._theme_io import find_theme_file, list_theme_files, read_theme_xml
from bec_qthemes._util import sanitize_key
from bec_qthemes.gallery.pages import PAGES


class GalleryWindow(QWidget):
    """Sidebar-navigated gallery of all styled widget families."""

    def __init__(self, theme: str = "dark", parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("bec_qthemes — Widget Gallery")
        self.resize(1280, 860)

        app = QApplication.instance()
        apply_theme(theme)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Top bar: title + theme switching
        top_bar = QWidget()
        top_bar.setObjectName("galleryTopBar")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(12, 8, 12, 8)
        title = QLabel("Widget Gallery")
        title.setStyleSheet("font-size: 15px; font-weight: 600;")
        top_layout.addWidget(title)
        top_layout.addStretch(1)

        # Each button keeps its file: display names can differ from file names and repeat.
        self._theme_buttons: list[tuple[QPushButton, Path]] = []
        for theme_path in list_theme_files():
            try:
                name, _ = read_theme_xml(theme_path)
            except ValueError:
                continue
            button = QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(lambda _, path=theme_path: self.set_theme(path))
            self._theme_buttons.append((button, theme_path))
            top_layout.addWidget(button)
        self._check_theme_button(theme)

        editor_button = QPushButton("Theme editor")
        editor_button.setProperty("variant", "outline")
        editor_button.setIcon(material_icon("palette", convert_to_pixmap=False))
        editor_button.clicked.connect(self._open_editor)
        top_layout.addWidget(editor_button)

        # Sidebar + stacked pages
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(210)
        self.sidebar.setProperty("frameless", True)
        self.stack = QStackedWidget()
        for page_title, builder in PAGES:
            self.sidebar.addItem(page_title)
            self.stack.addWidget(builder())
        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sidebar.setCurrentRow(0)

        body_layout.addWidget(self.sidebar)
        body_layout.addWidget(self.stack, 1)

        root.addWidget(top_bar)
        root.addWidget(body, 1)

        self._editor = None

    def set_theme(self, theme: str | Path) -> None:
        """Apply a theme by name or XML path and sync the theme-button check states."""
        apply_theme(theme)
        self._check_theme_button(theme)

    def _check_theme_button(self, theme: str | Path) -> None:
        """Check only the button of the theme file that ``theme`` resolves to."""
        if isinstance(theme, Path):
            applied = theme
        else:
            applied = find_theme_file(theme) or Path(theme)
        for button, path in self._theme_buttons:
            button.setChecked(path.resolve() == applied.resolve())

    def _open_editor(self):
        from bec_qthemes.editor import ThemeWidget

        if self._editor is None:
            self._editor = ThemeWidget()
            self._editor.attach(target=None)
        self._editor.show()
        self._editor.raise_()

    # ---------- screenshot mode ----------
    def capture_all_pages(self, output_dir: Path, theme_names: list[str]) -> list[Path]:
        """Render every page under every theme and save PNGs; returns saved paths."""
        output_dir.mkdir(parents=True, exist_ok=True)
        app = QCoreApplication.instance()
        saved: list[Path] = []
        for theme_name in theme_names:
            self.set_theme(theme_name)
            app.processEvents()
            for index in range(self.stack.count()):
                self.sidebar.setCurrentRow(index)
                app.processEvents()
                page_slug = sanitize_key(self.sidebar.item(index).text())
                path = output_dir / f"{sanitize_key(theme_name)}__{index:02d}_{page_slug}.png"
                self.grab().save(str(path))
                saved.append(path)
        return saved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="bec_qthemes widget gallery")
    parser.add_argument("--theme", default="dark", help="Initial theme name (default: dark)")
    parser.add_argument(
        "--screenshot-dir",
        type=Path,
        default=None,
        help="Capture all pages as PNGs into this directory and exit (offscreen-friendly)",
    )
    parser.add_argument(
        "--themes",
        default="dark,light",
        help="Comma-separated theme names for screenshot mode (default: dark,light)",
    )
    args = parser.parse_args(argv)

    app = QApplication.instance() or QApplication(sys.argv)
    window = GalleryWindow(theme=args.theme)

    if args.screenshot_dir is not None:
        window.show()
        app.processEvents()
        saved = window.capture_all_pages(args.screenshot_dir, args.themes.split(","))
        for path in saved:
            print(path)
        return 0

    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
