"""Restyling of pyqtgraph plots."""

import pytest

from bec_qthemes import apply_theme
from bec_qthemes._main import _SIGNATURE_PROPERTY


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_plain_plot_widget_follows_theme_switch(qapp, qtbot):
    pg = pytest.importorskip("pyqtgraph")
    apply_theme("dark")
    widget = pg.PlotWidget()
    qtbot.addWidget(widget)
    widget.setTitle("title")
    widget.show()
    apply_theme("light")
    assert widget.backgroundBrush().color().name() == pg.getConfigOption("background")
    assert widget.getAxis("left").pen().color().name() == qapp.theme.color("PLOT_AXIS").name()
    apply_theme("dark")
    assert widget.backgroundBrush().color().name() == pg.getConfigOption("background")


def test_pyqtgraph_failure_does_not_break_theming(qapp, monkeypatch):
    apply_theme("dark")
    monkeypatch.setattr(
        "bec_qthemes._main.apply_pyqtgraph_theme",
        lambda mapping: (_ for _ in ()).throw(RuntimeError("Internal C++ object already deleted")),
    )
    apply_theme("light")  # must not raise
    assert qapp.theme.theme == "light"
