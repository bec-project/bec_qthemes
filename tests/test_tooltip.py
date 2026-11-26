import pytest
from qtpy.QtCore import QPoint
from qtpy.QtWidgets import QApplication, QComboBox, QPushButton, QToolTip

from bec_qthemes import apply_theme


@pytest.mark.parametrize("host_class", [QPushButton, QComboBox])
def test_tooltip_is_compact(qapp, qtbot, host_class):
    """The text has about 5px above and below and 8px left and right, plus the border."""
    apply_theme("light")
    host = host_class()
    qtbot.addWidget(host)
    QToolTip.showText(QPoint(100, 100), "Save profile", host)
    tips = [w for w in QApplication.topLevelWidgets() if w.inherits("QTipLabel") and w.isVisible()]
    assert len(tips) == 1
    metrics = tips[0].fontMetrics()
    QToolTip.hideText()
    assert 10 <= tips[0].height() - metrics.height() <= 16
    assert 16 <= tips[0].width() - metrics.horizontalAdvance("Save profile") <= 24
