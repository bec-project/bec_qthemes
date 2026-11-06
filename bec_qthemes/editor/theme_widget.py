"""Floating live theme editor: edit theme variables and apply them on the fly."""

from __future__ import annotations

import sys
from pathlib import Path

from qtpy.QtCore import QFileSystemWatcher, Qt, QTimer
from qtpy.QtGui import QColor
from qtpy.QtWidgets import (
    QApplication,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bec_qthemes._derive import (
    DEFAULT_RADIUS,
    RADIUS_KEYS,
    auto_derive_colors,
    contrast_text_for,
    normalize_mapping,
)
from bec_qthemes._palette import build_palette_from_mapping
from bec_qthemes._pyqtgraph import apply_pyqtgraph_theme
from bec_qthemes._render import render_qss
from bec_qthemes._theme_io import (
    QSS_PATH,
    THEMES_PATH,
    ensure_default_user_themes,
    list_qss_files,
    read_theme_xml,
    write_theme_xml,
)
from bec_qthemes._util import user_themes_dir
from bec_qthemes.editor.inspector import WidgetInspector

CORE_PRIMARY = ["PRIMARY", "PRIMARY_LIGHT", "PRIMARY_DARK", "ON_PRIMARY"]
CORE_BG_SURF = ["BG", "CARD_BG", "FIELD_BG"]
CORE_TEXT_BORDER = ["FG", "BORDER"]
ACCENTS = [
    "ACCENT_DEFAULT",
    "ACCENT_HIGHLIGHT",
    "ACCENT_WARNING",
    "ACCENT_EMERGENCY",
    "ACCENT_SUCCESS",
]
ADVANCED = ["BUTTON_BG", "ALT_BG", "HEADER_BG", "SEPARATOR"]


class ThemeWidget(QWidget):
    """Floating theming tool: manage XML color themes, render the QSS template,
    and apply live to the application or a specific widget.

    Built-in themes are read-only; edits are saved to the user themes directory
    (``~/.config/bec_qthemes/themes``), never into the installed package.

    Usage::

        tool = ThemeWidget()
        tool.attach(target=None)  # None => app-wide
        tool.show()
    """

    def __init__(
        self,
        qss_path: Path | None = None,
        themes_dir: Path | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(parent, Qt.Tool)
        self.setWindowTitle("Theme Tool")
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)

        self._var_rows: dict[str, dict] = {}
        self._is_setting_up = True
        self._locked: set[str] = set()

        self.qss_path = Path(qss_path) if qss_path else QSS_PATH
        self.user_themes_dir = Path(themes_dir) if themes_dir else user_themes_dir()
        ensure_default_user_themes(self.user_themes_dir)
        self._apply_target: QWidget | QApplication | None = None

        # Watch qss + theme dirs for external edits (e.g. editing the QSS in an IDE)
        self._watcher = QFileSystemWatcher()
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(150)
        self._debounce.timeout.connect(self._on_fs_changed)
        self._watcher.fileChanged.connect(lambda _: self._debounce.start())
        self._watcher.directoryChanged.connect(lambda _: self._debounce.start())
        self._arm_watcher()

        self._inspector = WidgetInspector(exclude_roots=[self])

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

        # Row 1: QSS + theme selection
        row1 = QHBoxLayout()
        self.qss_combo = QComboBox()
        self._qss_files: list[Path] = []
        self.qss_combo.currentIndexChanged.connect(self._on_qss_selected)
        self.theme_combo = QComboBox()
        self._theme_files: list[Path] = []
        self.theme_combo.currentIndexChanged.connect(self._on_theme_selected)
        row1.addWidget(QLabel("QSS:"))
        row1.addWidget(self.qss_combo, 1)
        row1.addSpacing(8)
        row1.addWidget(QLabel("Theme:"))
        row1.addWidget(self.theme_combo, 1)

        # Row 2: actions
        row2 = QHBoxLayout()
        for label, slot in [
            ("New", self._new_theme),
            ("Add Var", self._add_var),
            ("Save", self._save_theme),
            ("Save As…", self._save_theme_as),
            ("Apply", self.apply_theme),
        ]:
            button = QPushButton(label)
            button.clicked.connect(slot)
            row2.addWidget(button)
        inspect_button = QToolButton()
        inspect_button.setText("Inspect")
        inspect_button.setCheckable(True)
        inspect_button.toggled.connect(self._inspector.set_enabled)
        row2.insertStretch(0, 1)
        row2.addWidget(inspect_button)

        # Row 3: auto-derive controls
        row3 = QHBoxLayout()
        self.auto_derive_chk = QCheckBox("Auto-derive palette")
        self.auto_derive_chk.setChecked(True)
        self.auto_derive_chk.toggled.connect(lambda _: self._recompute_auto_vars(apply_now=True))
        self.fine_tune_toggle = QToolButton()
        self.fine_tune_toggle.setText("Palette fine tuning")
        self.fine_tune_toggle.setCheckable(True)
        self.fine_tune_toggle.toggled.connect(
            lambda _: self._on_theme_selected(self.theme_combo.currentIndex())
        )
        row3.addWidget(self.auto_derive_chk)
        row3.addSpacing(12)
        row3.addWidget(self.fine_tune_toggle)
        row3.addStretch(1)

        # Row 4: contrast factor
        row4 = QHBoxLayout()
        self.contrast_slider = QSlider(Qt.Horizontal)
        self.contrast_slider.setRange(50, 200)
        self.contrast_slider.setValue(100)
        self.contrast_val_lbl = QLabel("1.00x")
        self.contrast_val_lbl.setMinimumWidth(48)

        def _contrast_changed(value: int):
            self.contrast_val_lbl.setText(f"{value / 100:.2f}x")
            self._recompute_auto_vars(apply_now=True)

        self.contrast_slider.valueChanged.connect(_contrast_changed)
        row4.addWidget(QLabel("Contrast:"))
        row4.addWidget(self.contrast_slider, 1)
        row4.addWidget(self.contrast_val_lbl)

        self.vars_area = QScrollArea()
        self.vars_area.setWidgetResizable(True)
        self.vars_body = QWidget()
        self.vars_layout = QVBoxLayout(self.vars_body)
        self.vars_layout.setContentsMargins(0, 0, 0, 0)
        self.vars_layout.setSpacing(8)
        self.vars_layout.addStretch()
        self.vars_area.setWidget(self.vars_body)

        root.addLayout(row1)
        root.addLayout(row2)
        root.addLayout(row3)
        root.addLayout(row4)
        root.addWidget(self.vars_area, 1)

        self._load_qss_into_combo()
        self._load_themes_into_combo()
        self._on_theme_selected(self.theme_combo.currentIndex())
        self._on_qss_selected(self.qss_combo.currentIndex())
        self._is_setting_up = False
        self.apply_theme()

    # ---------- public ----------
    def attach(self, target: QWidget | QApplication | None = None):
        """Attach applying scope. ``None`` => application-wide."""
        self._apply_target = target
        self.apply_theme()

    # ---------- watcher ----------
    def _arm_watcher(self):
        paths = [str(self.qss_path.parent), str(self.user_themes_dir)]
        if self.qss_path.exists():
            paths.append(str(self.qss_path))
        try:
            self._watcher.addPaths(paths)
        except Exception:
            pass

    def _reset_watcher(self):
        files = self._watcher.files()
        directories = self._watcher.directories()
        if files:
            self._watcher.removePaths(files)
        if directories:
            self._watcher.removePaths(directories)
        self._arm_watcher()

    def _on_fs_changed(self):
        self._reset_watcher()  # re-arm in case of atomic replace
        self._load_qss_into_combo()
        self._load_themes_into_combo(keep_selection=True)
        self.apply_theme()

    # ---------- QSS selection ----------
    def _load_qss_into_combo(self):
        """Rebuild the QSS combo; the file list and combo items always stay in sync."""
        files = list_qss_files()
        if self.qss_path not in files and self.qss_path.exists():
            files = [self.qss_path] + files
        self._qss_files = files
        self.qss_combo.blockSignals(True)
        self.qss_combo.clear()
        for path in files:
            self.qss_combo.addItem(path.stem)
        current = next((i for i, path in enumerate(files) if path == self.qss_path), 0)
        self.qss_combo.setCurrentIndex(current)
        self.qss_combo.blockSignals(False)

    def _on_qss_selected(self, index: int):
        if 0 <= index < len(self._qss_files):
            new_path = self._qss_files[index]
            if new_path != self.qss_path:
                self.qss_path = new_path
                self._reset_watcher()
        if not self._is_setting_up:
            self.apply_theme()

    # ---------- theme selection ----------
    def _available_theme_files(self) -> list[Path]:
        """Built-in themes plus the (possibly custom) user themes directory."""
        files = sorted(THEMES_PATH.glob("*.xml"))
        if self.user_themes_dir.is_dir():
            files += sorted(self.user_themes_dir.glob("*.xml"))
        return files

    def _load_themes_into_combo(self, keep_selection: bool = False):
        """Rebuild the theme combo; the file list and combo items always stay in sync.

        With ``keep_selection`` the previously selected theme file stays selected
        (e.g. on filesystem-triggered refreshes) so the index->path mapping never
        drifts — Save must not write to a different file than the one shown.
        """
        selected = None
        if keep_selection and self._theme_files:
            index = self.theme_combo.currentIndex()
            if 0 <= index < len(self._theme_files):
                selected = self._theme_files[index]

        valid_files: list[Path] = []
        names: list[str] = []
        for path in self._available_theme_files():
            try:
                name, _ = read_theme_xml(path)
            except ValueError:
                continue
            valid_files.append(path)
            names.append(name)
        self._theme_files = valid_files

        self.theme_combo.blockSignals(True)
        self.theme_combo.clear()
        for name in names:
            self.theme_combo.addItem(name)
        if selected is not None:
            index = next((i for i, p in enumerate(valid_files) if p == selected), 0)
            self.theme_combo.setCurrentIndex(index)
        self.theme_combo.blockSignals(False)

    def _current_theme_path(self) -> Path:
        index = self.theme_combo.currentIndex()
        if self._theme_files and 0 <= index < len(self._theme_files):
            return self._theme_files[index]
        if self._theme_files:
            return self._theme_files[0]
        raise RuntimeError("No theme files available.")

    def _on_theme_selected(self, _index: int):
        try:
            path = self._current_theme_path()
            name, mapping = read_theme_xml(path)
        except (RuntimeError, ValueError) as exc:
            QMessageBox.warning(self, "Theme Error", f"Failed to load theme:\n{exc}")
            return
        app = QApplication.instance()
        if app is not None and name:
            app.setProperty("theme", name)
        for key, value in DEFAULT_RADIUS.items():
            mapping.setdefault(key, value)
        try:
            factor = float(mapping.get("CONTRAST_FACTOR", "1.0"))
        except ValueError:
            factor = 1.0
        self.contrast_slider.blockSignals(True)
        self.contrast_slider.setValue(max(50, min(200, round(factor * 100))))
        self.contrast_val_lbl.setText(f"{self.contrast_slider.value() / 100:.2f}x")
        self.contrast_slider.blockSignals(False)
        self._populate_vars(mapping)
        if not self._is_setting_up:
            self.apply_theme()

    # ---------- variable rows ----------
    def _clear_vars_panel(self):
        for parts in self._var_rows.values():
            row = parts.get("row")
            if row is not None:
                row.setParent(None)
        self._var_rows.clear()

    def _insert_section(self, title: str):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 8, 0, 4)
        label = QLabel(title)
        label.setStyleSheet("font-weight: 600;")
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Plain)
        layout.addWidget(label, 0)
        layout.addWidget(line, 1)
        self._var_rows["__section__" + title] = {"row": row, "type": "section"}
        self.vars_layout.insertWidget(self.vars_layout.count() - 1, row)

    def _insert_var_row(self, name: str, value: str):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        button = QPushButton(f"{name}  {value}")
        button.clicked.connect(lambda _, n=name: self._on_var_clicked(n))
        self._style_color_button(button, value)

        lock = QToolButton()
        lock.setCheckable(True)
        lock.setChecked(name in self._locked)
        lock.setText("🔒" if name in self._locked else "🔓")
        lock.setToolTip("Lock this variable so auto-derive won't change it")
        lock.setFixedWidth(24)

        def _on_lock(locked: bool, n=name, widget=lock):
            (self._locked.add if locked else self._locked.discard)(n)
            widget.setText("🔒" if locked else "🔓")

        lock.toggled.connect(_on_lock)

        remove = QToolButton()
        remove.setText("✕")
        remove.setToolTip(f"Remove '{name}'")
        remove.setFixedWidth(24)
        remove.clicked.connect(lambda _, n=name: self._remove_var(n))

        layout.addWidget(button, 1)
        layout.addWidget(lock, 0)
        layout.addWidget(remove, 0)
        self._var_rows[name] = {"row": row, "btn": button, "type": "color"}
        self.vars_layout.insertWidget(self.vars_layout.count() - 1, row)

    def _insert_radius_row(self, name: str, value_px: int):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        label = QLabel(name)
        label.setMinimumWidth(120)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 24)
        slider.setValue(value_px)
        value_label = QLabel(f"{value_px} px")
        value_label.setMinimumWidth(50)

        def _on_changed(value: int):
            value_label.setText(f"{value} px")
            self.apply_theme()

        slider.valueChanged.connect(_on_changed)

        remove = QToolButton()
        remove.setText("✕")
        remove.setFixedWidth(24)
        remove.clicked.connect(lambda: self._remove_var(name))

        layout.addWidget(label, 0)
        layout.addWidget(slider, 1)
        layout.addWidget(value_label, 0)
        layout.addWidget(remove, 0)
        self._var_rows[name] = {"row": row, "slider": slider, "type": "radius"}
        self.vars_layout.insertWidget(self.vars_layout.count() - 1, row)

    def _style_color_button(self, button: QPushButton, hex_color: str):
        button.setStyleSheet(
            "QPushButton {"
            f" background-color: {hex_color};"
            f" color: {contrast_text_for(hex_color)};"
            " border: 1px solid #40454f; padding: 8px 12px; border-radius: 8px; text-align: left;"
            "}"
        )

    def _populate_vars(self, mapping: dict[str, str]):
        self._clear_vars_panel()
        for key, value in DEFAULT_RADIUS.items():
            mapping.setdefault(key, value)
        mapping.setdefault("ON_PRIMARY", contrast_text_for(mapping.get("PRIMARY", "#3b82f6")))

        for section, keys in [
            ("Primary", CORE_PRIMARY),
            ("Background / Surfaces", CORE_BG_SURF),
            ("Text & Border", CORE_TEXT_BORDER),
            ("Accent", ACCENTS),
        ]:
            self._insert_section(section)
            for key in keys:
                if key in mapping:
                    self._insert_var_row(key, mapping[key])

        shown = set(CORE_PRIMARY + CORE_BG_SURF + CORE_TEXT_BORDER + ACCENTS)
        if self.fine_tune_toggle.isChecked():
            self._insert_section("Palette fine tuning")
            for key in ADVANCED:
                if key in mapping:
                    self._insert_var_row(key, mapping[key])
            for key in mapping:
                if key not in shown and key not in RADIUS_KEYS and key not in ADVANCED:
                    self._insert_var_row(key, mapping[key])

        self._insert_section("Radius")
        for key in RADIUS_KEYS:
            if key in mapping:
                try:
                    value = int(str(mapping[key]).replace("px", "").strip())
                except ValueError:
                    value = int(DEFAULT_RADIUS[key].replace("px", ""))
                self._insert_radius_row(key, value)

    def _gather_vars(self) -> dict[str, str]:
        mapping: dict[str, str] = {}
        for name, parts in self._var_rows.items():
            if parts["type"] == "radius":
                mapping[name] = f"{int(parts['slider'].value())}px"
            elif parts["type"] == "color":
                text = parts["btn"].text()
                value = text.split("  ", 1)[1] if "  " in text else ""
                if value:
                    mapping[name] = value
        mapping["CONTRAST_FACTOR"] = f"{self.contrast_slider.value() / 100:.2f}"
        return mapping

    def _set_var_value(self, name: str, value: str):
        parts = self._var_rows.get(name)
        if not parts:
            return
        if parts["type"] == "radius":
            try:
                parts["slider"].setValue(int(str(value).replace("px", "").strip()))
            except ValueError:
                pass
            return
        parts["btn"].setText(f"{name}  {value}")
        self._style_color_button(parts["btn"], value)

    def _remove_var(self, name: str):
        parts = self._var_rows.pop(name, None)
        if parts and parts.get("row") is not None:
            parts["row"].setParent(None)
        self.apply_theme()

    # ---------- actions ----------
    def _new_theme(self):
        name, ok = QInputDialog.getText(self, "New Theme", "Theme name:")
        if not ok or not name.strip():
            return
        name = name.strip()
        mapping = dict(self._gather_vars())
        path = self.user_themes_dir / f"{name}.xml"
        write_theme_xml(path, name, mapping)
        self._load_themes_into_combo()
        self._select_theme_path(path)

    def _add_var(self):
        name, ok = QInputDialog.getText(self, "Add Variable", "Variable name:")
        if not ok or not name.strip():
            return
        name = name.strip()
        if name in self._var_rows:
            QMessageBox.information(self, "Add Variable", f"'{name}' already exists.")
            return
        if name.upper() in RADIUS_KEYS:
            self._insert_radius_row(
                name.upper(), int(DEFAULT_RADIUS[name.upper()].replace("px", ""))
            )
            self.apply_theme()
            return
        chosen = QColorDialog.getColor(QColor("#3b82f6"), self, f"Choose color for {name}")
        if chosen.isValid():
            self._insert_var_row(name, chosen.name())
            self.apply_theme()

    def _save_theme(self):
        path = self._current_theme_path()
        name = self.theme_combo.currentText() or path.stem
        if not path.is_relative_to(self.user_themes_dir):
            # Built-in themes are read-only — redirect to a user copy
            path = self.user_themes_dir / path.name
        try:
            write_theme_xml(path, name, self._gather_vars())
            self._load_themes_into_combo()
            self._select_theme_path(path)
        except OSError as exc:
            QMessageBox.warning(self, "Save Theme", f"Failed to save theme:\n{exc}")

    def _save_theme_as(self):
        base = self.theme_combo.currentText() or "Untitled"
        name, ok = QInputDialog.getText(
            self, "Save Theme As", "New theme name:", text=f"{base} Copy"
        )
        if not ok or not name.strip():
            return
        name = name.strip()
        path = self.user_themes_dir / f"{name}.xml"
        try:
            write_theme_xml(path, name, self._gather_vars())
            self._load_themes_into_combo()
            self._select_theme_path(path)
        except OSError as exc:
            QMessageBox.warning(self, "Save Theme As", f"Failed to save:\n{exc}")

    def _select_theme_path(self, path: Path):
        index = next((i for i, p in enumerate(self._theme_files) if p == path), None)
        if index is not None:
            self.theme_combo.setCurrentIndex(index)

    # ---------- color picking ----------
    def _on_var_clicked(self, name: str):
        parts = self._var_rows.get(name)
        if not parts or parts["type"] != "color":
            return
        original = self._gather_vars().get(name, "#3b82f6")
        initial = QColor(original) if QColor(original).isValid() else QColor("#3b82f6")

        dialog = QColorDialog(self)
        dialog.setCurrentColor(initial)

        def _update(color: QColor):
            if color.isValid():
                self._set_var_value(name, color.name())
                self._recompute_auto_vars(apply_now=True)

        dialog.currentColorChanged.connect(_update)
        dialog.colorSelected.connect(_update)
        accepted = dialog.exec_()
        dialog.deleteLater()
        if not accepted:  # canceled -> restore
            self._set_var_value(name, original)
            self._recompute_auto_vars(apply_now=True)

    def _recompute_auto_vars(self, apply_now: bool = False):
        mapping = self._gather_vars()
        if self.auto_derive_chk.isChecked():
            for key, value in auto_derive_colors(mapping).items():
                if key.startswith("ACCENT_") or key in self._locked:
                    continue
                if key in self._var_rows and self._var_rows[key]["type"] == "color":
                    self._set_var_value(key, value)
        if apply_now:
            self.apply_theme()

    # ---------- apply ----------
    def apply_theme(self):
        try:
            template = self.qss_path.read_text(encoding="utf-8")
            mapping = self._gather_vars()

            app = QApplication.instance()
            theme_name = self.theme_combo.currentText().strip()
            if app is not None and theme_name:
                app.setProperty("theme", theme_name)

            if self.auto_derive_chk.isChecked():
                for key, value in auto_derive_colors(mapping).items():
                    if key.startswith("ACCENT_") or key in self._locked:
                        continue
                    mapping[key] = value
            mapping = normalize_mapping(mapping)

            app.setPalette(build_palette_from_mapping(mapping))
            stylesheet = render_qss(mapping, template)

            target = self._apply_target
            if target is None or isinstance(target, QApplication):
                app.setStyleSheet(stylesheet)
            else:
                target.setStyleSheet(stylesheet)

            # The editor bypasses bec_qthemes.apply_theme, so its skip-guard
            # must be invalidated or a later apply_theme() would be a no-op.
            from bec_qthemes._main import _SIGNATURE_PROPERTY

            app.setProperty(_SIGNATURE_PROPERTY, None)

            apply_pyqtgraph_theme(mapping)
        except Exception as exc:  # editor tool: never crash the host app on bad input
            QMessageBox.warning(self, "Apply Theme", f"Failed to apply theme:\n{exc}")


def main():
    """Launch the theme editor together with the widget gallery."""
    from bec_qthemes.gallery import GalleryWindow

    app = QApplication(sys.argv)

    gallery = GalleryWindow()
    gallery.show()

    tool = ThemeWidget()
    tool.attach(target=None)
    tool.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
