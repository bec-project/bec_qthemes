"""The column header band stays inside the rounded edge of trees and tables."""

import pytest
from qtpy.QtCore import QPoint, Qt
from qtpy.QtWidgets import (
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from bec_qthemes import apply_theme
from bec_qthemes._main import _SIGNATURE_PROPERTY


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def _tree():
    tree = QTreeWidget()
    tree.setHeaderLabels(["Name", "Shape", "Type"])
    tree.setColumnWidth(0, 400)
    for i in range(3):
        QTreeWidgetItem(tree, [f"item {i}", "(100,)", "float64"])
    return tree


def _table():
    table = QTableWidget(3, 3)
    table.setHorizontalHeaderLabels(["Key", "Value", "Unit"])
    table.verticalHeader().setVisible(False)
    table.setProperty("rowHeader", "hidden")
    for col in range(3):
        table.setColumnWidth(col, 200)
        table.setItem(0, col, QTableWidgetItem("x"))
    return table


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("make_view", [_tree, _table], ids=["tree", "table"])
@pytest.mark.parametrize("scrolled", [False, True], ids=["start", "scrolled"])
def test_header_band_stays_inside_the_rounded_corners(qapp, qtbot, theme, make_view, scrolled):
    apply_theme(theme)
    card = QFrame()
    card.setObjectName("card")
    card.setStyleSheet("QFrame#card { background: #808080; }")
    view = make_view()
    QVBoxLayout(card).addWidget(view)
    view.setFixedSize(300, 120)
    qtbot.addWidget(card)
    card.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    card.show()
    qtbot.waitExposed(card)
    if scrolled:
        bar = view.horizontalScrollBar()
        assert bar.maximum() > 0
        bar.setValue(bar.maximum() // 2)
    qapp.processEvents()

    image = card.grab().toImage()
    dpr = image.devicePixelRatio()
    origin = view.mapTo(card, QPoint(0, 0))
    left, top = round(origin.x() * dpr), round(origin.y() * dpr)
    right = round((origin.x() + view.width()) * dpr) - 1
    # One pixel in from each top corner lies outside the rounded edge: the card shows.
    inset = round(dpr)
    for x in (left + inset, right - inset):
        assert image.pixelColor(x, top + inset).name() == "#808080"
