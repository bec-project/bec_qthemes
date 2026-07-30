"""Hover-based widget inspector for QSS development."""

from __future__ import annotations

from qtpy.QtCore import QEvent, QObject, QPoint, Qt, QTimer
from qtpy.QtGui import QCursor
from qtpy.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QPushButton,
    QRubberBand,
    QToolButton,
    QWidget,
)


class WidgetInspector(QWidget):
    """Highlights the widget under the cursor and shows QSS selector hints.

    Clicking a highlighted widget copies a ready-to-fill QSS rule for its most
    specific selector to the clipboard.
    """

    def __init__(self, exclude_roots: list[QWidget] | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._exclude_roots = exclude_roots or []
        self._rubber = QRubberBand(QRubberBand.Rectangle)
        self._hint = QLabel()
        self._hint.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self._hint.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._hint.setStyleSheet(
            "QLabel {"
            " background: rgba(20,20,28,190);"
            " color: white;"
            " border: 1px solid rgba(255,255,255,100);"
            " padding: 6px 8px;"
            " border-radius: 6px;"
            " font-size: 12px;"
            "}"
        )
        self._pos = QCursor.pos()
        self._timer = QTimer(self)
        self._timer.setInterval(60)
        self._timer.timeout.connect(self._tick)
        self._enabled = False
        self._info_to_copy = ""

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if not self._enabled:
            return super().eventFilter(watched, event)
        if event.type() == QEvent.MouseButtonPress:
            widget = QApplication.widgetAt(QCursor.pos())
            if widget and not self._is_excluded(widget):
                clipboard = QApplication.clipboard()
                if clipboard and self._info_to_copy:
                    clipboard.setText(self._info_to_copy)
                    self._rubber.setStyleSheet("border: 2px solid #3b82f6;")
                    QTimer.singleShot(300, lambda: self._rubber.setStyleSheet(""))
                return True
        return super().eventFilter(watched, event)

    def set_enabled(self, enabled: bool):
        if self._enabled == enabled:
            return
        self._enabled = enabled
        app = QApplication.instance()
        if enabled:
            if app:
                app.installEventFilter(self)
            self._rubber.show()
            self._hint.show()
            self._timer.start()
        else:
            if app:
                app.removeEventFilter(self)
            self._timer.stop()
            self._rubber.hide()
            self._hint.hide()

    def _is_excluded(self, widget: QWidget | None) -> bool:
        if widget is None:
            return False
        for root in self._exclude_roots:
            parent = widget
            while parent is not None:
                if parent is root:
                    return True
                parent = parent.parentWidget()
        return False

    def _tick(self):
        pos = QCursor.pos()
        if pos == self._pos:
            return
        self._pos = pos
        widget = QApplication.widgetAt(pos)
        if widget is None or self._is_excluded(widget):
            self._rubber.hide()
            self._hint.hide()
            return

        top_left = widget.mapToGlobal(QPoint(0, 0))
        rect = widget.rect()
        self._rubber.setGeometry(top_left.x(), top_left.y(), rect.width(), rect.height())
        self._rubber.show()

        cls = widget.metaObject().className()
        obj = widget.objectName() or "<no objectName>"
        props = []
        for raw_name in widget.dynamicPropertyNames():
            key = bytes(raw_name).decode()
            value = widget.property(key)
            if key.startswith("_q_") or not isinstance(value, (str, int, float, bool)):
                continue
            if isinstance(value, bool):
                value = str(value).lower()
            props.append(f'[{key}="{value}"]')

        chain = []
        parent = widget.parentWidget()
        depth = 0
        while parent is not None and depth < 3:
            chain.append(parent.metaObject().className())
            parent = parent.parentWidget()
            depth += 1
        chain_str = " → ".join(chain) if chain else "<top>"

        inheritance = []
        for base_class in widget.__class__.__mro__:
            inheritance.append(base_class.__name__)
            if base_class is QWidget:
                break
        inheritance_str = " → ".join(inheritance)

        states = ["<b><code>:hover</code></b>"]
        states.append(
            "<b><code>:enabled</code></b>"
            if widget.isEnabled()
            else "<b><code>:disabled</code></b>"
        )
        if widget.hasFocus():
            states.append("<b><code>:focus</code></b>")
        if hasattr(widget, "isCheckable") and widget.isCheckable():
            states.append(
                "<b><code>:checked</code></b>" if widget.isChecked() else "<code>:checked</code>"
            )
        if isinstance(widget, (QPushButton, QToolButton)) and widget.isDown():
            states.append("<b><code>:pressed</code></b>")
        if isinstance(widget, QComboBox):
            states.append(
                "<b><code>:open</code></b>" if widget.view().isVisible() else "<code>:closed</code>"
            )

        selectors = [cls]
        if obj != "<no objectName>":
            selectors.append(f"{cls}#{obj}")
        selectors += [f"{cls}{prop}" for prop in props]
        self._info_to_copy = f"{selectors[-1]} {{\n\n}}"

        selector_lines = "<br>".join(f"&nbsp;&nbsp;<code>{s}</code>" for s in selectors)
        self._hint.setText(
            f"<b>{cls}</b>  (objectName: <code>{obj}</code>)<br>"
            f"Inheritance: <code>{inheritance_str}</code><br>"
            f"States: {' '.join(states)}<br>"
            f"Parents: {chain_str}<br>"
            f"Selectors (click widget to copy rule):<br>{selector_lines}"
        )
        self._hint.adjustSize()
        self._hint.move(pos.x() + 16, pos.y() + 20)
        self._hint.show()
