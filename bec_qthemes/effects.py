"""Opt-in motion and hover effects for widgets.

Qt stylesheets cannot animate, so everything that moves lives here. Nothing in this module is
installed automatically: a widget only gets an effect when the application asks for it.

    from bec_qthemes.effects import add_elevation, animate, enable_hover_glow

    animate(panel, b"maximumHeight", 240)
    enable_hover_glow(card, radius=8)
    add_elevation(card)

Motion can be switched off with the environment variable ``BEC_WIDGETS_REDUCED_MOTION`` (useful on
remote desktops) or the application property ``_qthemes_reduced_motion``: animations then jump
straight to their end value.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any, Literal

from qtpy.compat import isalive
from qtpy.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    QEvent,
    QObject,
    QPointF,
    QPropertyAnimation,
    QRectF,
    Qt,
    QVariantAnimation,
)
from qtpy.QtGui import QColor, QCursor, QPainter, QPainterPath, QPaintEvent, QRadialGradient
from qtpy.QtWidgets import QApplication, QGraphicsDropShadowEffect, QWidget

DURATION_SHORT_MS = 120
DURATION_MEDIUM_MS = 200
EASING = QEasingCurve.Type.OutCubic

_ANIMATION_NAME = "_qthemes_animation_{prop}"
_GLOW_NAME = "_qthemes_hover_glow"


def reduced_motion_enabled() -> bool:
    """Whether animations should jump straight to their end value."""
    env = os.environ.get("BEC_WIDGETS_REDUCED_MOTION", "").strip().lower()
    if env and env not in ("0", "false", "no"):
        return True
    app = QApplication.instance()
    return bool(app.property("_qthemes_reduced_motion")) if app else False


def _resolve_duration(duration: int | Literal["short", "medium"]) -> int:
    if reduced_motion_enabled():
        return 0
    if duration == "short":
        return DURATION_SHORT_MS
    if duration == "medium":
        return DURATION_MEDIUM_MS
    return int(duration)


def stop_animation(target: QObject, prop: bytes | str) -> None:
    """Stop a running :func:`animate` animation; the property keeps its current value."""
    name = prop.decode() if isinstance(prop, (bytes, bytearray)) else str(prop)
    for animation in target.findChildren(
        QPropertyAnimation,
        _ANIMATION_NAME.format(prop=name),
        Qt.FindChildOption.FindDirectChildrenOnly,
    ):
        # stop() emits finished; disconnect first so a superseded callback does not fire.
        animation.finished.disconnect()
        animation.stop()
        animation.setObjectName("")
        animation.deleteLater()


def animate(
    target: QObject,
    prop: bytes | str,
    end_value: Any,
    *,
    duration: int | Literal["short", "medium"] = "medium",
    easing: QEasingCurve.Type = EASING,
    on_finished: Callable[[], None] | None = None,
) -> QPropertyAnimation | None:
    """Animate a Qt property of ``target`` to ``end_value``.

    A new animation of the same property replaces the running one and starts from the current
    value, so rapid toggling converges on the latest request. The animation is a child of
    ``target``: a deleted target takes it down, and nothing keeps targets alive.

    Args:
        target: The object owning the property.
        prop: Property name, e.g. ``b"maximumHeight"``.
        end_value: The value to reach.
        duration: Milliseconds, or ``"short"`` / ``"medium"``.
        easing: The easing curve.
        on_finished: Called once when the end value is reached; not called when the animation
            is replaced or the target dies.

    Returns:
        The running animation, or None when the value was applied immediately.
    """
    prop_bytes = prop if isinstance(prop, (bytes, bytearray)) else str(prop).encode()
    name = prop_bytes.decode()
    stop_animation(target, name)

    duration_ms = _resolve_duration(duration)
    if duration_ms <= 0:
        target.setProperty(name, end_value)
        if on_finished is not None:
            on_finished()
        return None

    animation = QPropertyAnimation(target, prop_bytes, target)
    animation.setObjectName(_ANIMATION_NAME.format(prop=name))
    animation.setStartValue(target.property(name))
    animation.setEndValue(end_value)
    animation.setDuration(duration_ms)
    animation.setEasingCurve(easing)

    def finish() -> None:
        animation.setObjectName("")
        animation.deleteLater()
        if on_finished is not None:
            on_finished()

    animation.finished.connect(finish)
    animation.start(QAbstractAnimation.DeletionPolicy.KeepWhenStopped)
    return animation


class _HoverGlow(QWidget):
    """Transparent overlay painting a soft spot of light under the mouse cursor."""

    def __init__(self, target: QWidget, color: QColor | None, strength: float, radius: int):
        super().__init__(target)
        self.setObjectName(_GLOW_NAME)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._target = target
        self._color = color
        self._strength = strength
        self._radius = radius
        self._position = QPointF()
        self._level = 0.0
        self._fade = QVariantAnimation(self)
        self._fade.setDuration(DURATION_SHORT_MS)
        self._fade.setEasingCurve(EASING)
        self._fade.valueChanged.connect(self._set_level)

        self.setGeometry(target.rect())
        self.hide()
        target.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self._watched = [w for w in (target, *target.findChildren(QWidget)) if w is not self]
        for widget in self._watched:
            widget.setMouseTracking(True)
            widget.installEventFilter(self)

    def detach(self) -> None:
        """Stop tracking the target; the overlay removes itself."""
        self._fade.stop()
        for widget in self._watched:
            if isalive(widget):
                widget.removeEventFilter(self)
        self._watched = []
        self.hide()
        self.setParent(None)
        self.deleteLater()

    def _set_level(self, level: float) -> None:
        self._level = float(level)
        self.setVisible(self._level > 0.0)
        self.update()

    def _fade_to(self, level: float) -> None:
        self._fade.stop()
        if reduced_motion_enabled():
            self._set_level(level)
            return
        self._fade.setStartValue(self._level)
        self._fade.setEndValue(level)
        self._fade.start()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        kind = event.type()
        if kind == QEvent.Type.Resize and watched is self._target:
            self.setGeometry(self._target.rect())
        elif kind in (QEvent.Type.Enter, QEvent.Type.MouseMove, QEvent.Type.HoverMove):
            if self._target.isEnabled():
                self._position = QPointF(self._target.mapFromGlobal(QCursor.pos()))
                self.raise_()
                self.update()
                if self._fade.endValue() != 1.0 and self._level < 1.0:
                    self._fade_to(1.0)
        elif kind == QEvent.Type.Leave and watched is self._target:
            self._fade_to(0.0)
        return False

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        color = QColor(self._color or QApplication.palette().highlight().color())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        spot = QRadialGradient(self._position, max(self.width(), self.height()) * 0.6)
        color.setAlphaF(self._strength * self._level)
        spot.setColorAt(0.0, color)
        color.setAlphaF(0.0)
        spot.setColorAt(1.0, color)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), self._radius, self._radius)
        painter.fillPath(path, spot)
        painter.end()


def enable_hover_glow(
    widget: QWidget, color: QColor | str | None = None, strength: float = 0.22, radius: int = 8
) -> None:
    """Add a soft spot of light that follows the mouse cursor across ``widget``.

    Meant for cards and tiles. The effect is a child of the widget and goes away with it. Child
    widgets added later do not move the spot; enable the glow after building the widget.

    Args:
        widget: The widget to enhance.
        color: Glow color; ``None`` follows the theme's highlight color.
        strength: Opacity at the center of the spot (0-1).
        radius: Corner radius of the widget.
    """
    if widget.findChild(_HoverGlow, _GLOW_NAME) is None:
        _HoverGlow(widget, QColor(color) if color is not None else None, strength, radius)


def disable_hover_glow(widget: QWidget) -> None:
    """Remove the effect added by :func:`enable_hover_glow`."""
    glow = widget.findChild(_HoverGlow, _GLOW_NAME)
    if glow is not None:
        glow.detach()


def add_elevation(widget: QWidget, level: int = 1) -> QGraphicsDropShadowEffect:
    """Give ``widget`` a soft drop shadow, lifting it off the page.

    A graphics effect renders the widget through a pixmap: use it on cards and popups, never on
    plots or other OpenGL content.

    Args:
        widget: The widget to lift.
        level: 1 for cards, 2 for floating panels.

    Returns:
        The installed effect, owned by the widget.
    """
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(14 * level + 6)
    shadow.setOffset(0, 2 * level)
    shadow.setColor(QColor(0, 0, 0, 70 + 25 * level))
    widget.setGraphicsEffect(shadow)
    return shadow


__all__ = [
    "DURATION_MEDIUM_MS",
    "DURATION_SHORT_MS",
    "add_elevation",
    "animate",
    "disable_hover_glow",
    "enable_hover_glow",
    "reduced_motion_enabled",
    "stop_animation",
]
