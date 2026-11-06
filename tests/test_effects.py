import pytest
from qtpy.QtCore import QAbstractAnimation, QEvent, QPoint, QPointF
from qtpy.QtGui import QEnterEvent
from qtpy.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from bec_qthemes import effects


@pytest.fixture(autouse=True)
def motion_on(monkeypatch):
    monkeypatch.delenv("BEC_WIDGETS_REDUCED_MOTION", raising=False)


def test_animate_reaches_the_end_value(qapp, qtbot):
    widget = QWidget()
    qtbot.addWidget(widget)
    widget.setMaximumHeight(10)
    finished = []
    animation = effects.animate(
        widget, b"maximumHeight", 40, duration=20, on_finished=lambda: finished.append(True)
    )
    assert animation is not None
    qtbot.waitUntil(lambda: finished == [True], timeout=1000)
    assert widget.maximumHeight() == 40


def test_reduced_motion_jumps_to_the_end(qapp, qtbot, monkeypatch):
    monkeypatch.setenv("BEC_WIDGETS_REDUCED_MOTION", "1")
    widget = QWidget()
    qtbot.addWidget(widget)
    finished = []
    assert (
        effects.animate(widget, "maximumHeight", 40, on_finished=lambda: finished.append(1)) is None
    )
    assert widget.maximumHeight() == 40
    assert finished == [1]


def test_new_animation_replaces_the_running_one(qapp, qtbot):
    widget = QWidget()
    qtbot.addWidget(widget)
    widget.setMaximumHeight(10)
    calls = []
    first = effects.animate(
        widget, b"maximumHeight", 100, duration=500, on_finished=lambda: calls.append("first")
    )
    second = effects.animate(
        widget, b"maximumHeight", 30, duration=20, on_finished=lambda: calls.append("second")
    )
    assert first.state() == QAbstractAnimation.State.Stopped
    qtbot.waitUntil(lambda: calls == ["second"], timeout=1000)
    assert second is not first
    assert widget.maximumHeight() == 30


def _card(qtbot) -> QWidget:
    card = QWidget()
    qtbot.addWidget(card)
    QVBoxLayout(card).addWidget(QLabel("content"))
    card.resize(120, 80)
    card.show()
    qtbot.waitExposed(card)
    return card


def _enter(widget: QWidget) -> None:
    point = QPointF(10, 10)
    QApplication.sendEvent(
        widget, QEnterEvent(point, point, QPointF(widget.mapToGlobal(QPoint(10, 10))))
    )


def test_hover_glow_fades_in_and_out(qapp, qtbot):
    card = _card(qtbot)
    effects.enable_hover_glow(card)
    glow = card.findChild(effects._HoverGlow)
    assert not glow.isVisible()
    _enter(card)
    qtbot.waitUntil(lambda: glow._level == 1.0, timeout=1000)
    assert glow.isVisible()
    QApplication.sendEvent(card, QEvent(QEvent.Type.Leave))
    qtbot.waitUntil(lambda: glow._level == 0.0, timeout=1000)
    assert not glow.isVisible()
    assert glow._fade.state() == QAbstractAnimation.State.Stopped


def test_hover_glow_is_added_once_and_can_be_removed(qapp, qtbot):
    card = _card(qtbot)
    effects.enable_hover_glow(card)
    effects.enable_hover_glow(card)
    assert len(card.findChildren(effects._HoverGlow)) == 1
    glow = card.findChild(effects._HoverGlow)
    effects.disable_hover_glow(card)
    assert card.findChild(effects._HoverGlow) is None
    assert glow._fade.state() == QAbstractAnimation.State.Stopped
    _enter(card)  # no filter left
    assert glow._level == 0.0


def test_hover_glow_ignores_disabled_widgets(qapp, qtbot):
    card = _card(qtbot)
    effects.enable_hover_glow(card)
    card.setEnabled(False)
    _enter(card)
    assert card.findChild(effects._HoverGlow)._fade.state() == QAbstractAnimation.State.Stopped


def test_hover_glow_does_not_outlive_the_widget(qapp, qtbot):
    card = QWidget()
    effects.enable_hover_glow(card)
    glow = card.findChild(effects._HoverGlow)
    fade = glow._fade
    from qtpy.compat import isalive

    card.deleteLater()
    qapp.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert not isalive(fade)
    assert not isalive(glow)


def test_elevation_is_owned_by_the_widget(qapp, qtbot):
    card = _card(qtbot)
    shadow = effects.add_elevation(card, level=2)
    assert card.graphicsEffect() is shadow
    assert shadow.blurRadius() > effects.add_elevation(card).blurRadius()


def test_hover_glow_can_be_removed_after_a_child_is_gone(qapp, qtbot):
    card = _card(qtbot)
    label = card.findChild(QLabel)
    effects.enable_hover_glow(card)
    label.deleteLater()
    qapp.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    effects.disable_hover_glow(card)
    assert card.findChild(effects._HoverGlow) is None
