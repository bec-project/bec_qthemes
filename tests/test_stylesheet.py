"""How styled widgets look and behave once the stylesheet is applied."""

import pytest
from qtpy.QtCore import QRect, Qt
from qtpy.QtWidgets import (
    QDateEdit,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTabWidget,
    QTimeEdit,
    QToolButton,
    QWidget,
)

from bec_qthemes import apply_theme


@pytest.mark.parametrize("position", [QTabWidget.North, QTabWidget.South, QTabWidget.West])
def test_tab_scroll_buttons_do_not_overlap(qapp, qtbot, position):
    apply_theme("dark")
    tabs = QTabWidget()
    qtbot.addWidget(tabs)
    tabs.setTabPosition(position)
    for name in ("First", "Second", "Third", "Fourth"):
        tabs.addTab(QWidget(), name)
    tabs.resize(170, 120)
    tabs.show()
    qtbot.waitExposed(tabs)
    buttons = [b for b in tabs.tabBar().findChildren(QToolButton) if b.isVisible()]
    assert len(buttons) == 2
    shared = buttons[0].geometry().intersected(buttons[1].geometry())
    assert min(shared.width(), shared.height()) <= 1  # at most a shared border


def test_line_edit_buttons_fit_their_slot(qapp, qtbot):
    apply_theme("dark")
    edit = QLineEdit("text")
    qtbot.addWidget(edit)
    edit.setClearButtonEnabled(True)
    edit.show()
    qtbot.waitExposed(edit)
    button = edit.findChild(QToolButton)
    assert button.minimumSizeHint().height() <= 26


def _arrow_area(widget, qtbot):
    qtbot.addWidget(widget)
    widget.resize(140, 30)
    widget.show()
    qtbot.waitExposed(widget)
    image = widget.grab().toImage()
    return image.copy(QRect(image.width() - 22, 0, 22, image.height()))


def _ink(image) -> int:
    background = image.pixelColor(2, 2)
    return sum(
        1
        for x in range(image.width())
        for y in range(image.height())
        if abs(image.pixelColor(x, y).lightness() - background.lightness()) > 40
    )


def test_time_edit_shows_spin_arrows_not_a_calendar(qapp, qtbot):
    apply_theme("dark")
    spin = _ink(_arrow_area(QSpinBox(), qtbot))
    time = _ink(_arrow_area(QTimeEdit(), qtbot))
    calendar_edit = QDateEdit()
    calendar_edit.setCalendarPopup(True)
    calendar = _ink(_arrow_area(calendar_edit, qtbot))
    assert abs(time - spin) < abs(time - calendar)


def test_disabled_default_button_looks_disabled(qapp, qtbot):
    apply_theme("dark")
    button = QPushButton("Start")
    qtbot.addWidget(button)
    button.setDefault(True)
    button.setEnabled(False)
    button.resize(80, 30)
    pixel = button.grab().toImage().pixelColor(8, 15)
    assert pixel.name() == qapp.theme.color("DISABLED_BG").name()


def test_tabs_and_tables_keep_their_forced_properties(qapp, qtbot):
    apply_theme("dark")
    tabs = QTabWidget()
    table = QTableWidget(2, 2)
    qtbot.addWidget(tabs)
    qtbot.addWidget(table)
    tabs.addTab(QWidget(), "one")
    tabs.show()
    table.show()
    qtbot.waitExposed(tabs)
    assert tabs.tabBar().documentMode()
    assert table.alternatingRowColors()
    assert not table.showGrid()


def _focused_edge_color(qapp, qtbot, widget):
    qtbot.addWidget(widget)
    widget.resize(120, 40)
    widget.show()
    qtbot.waitExposed(widget)
    widget.setFocus()
    qtbot.waitUntil(widget.hasFocus, timeout=1000)
    qapp.processEvents()
    image = widget.grab().toImage()
    return image.pixelColor(0, image.height() // 2).name()


def test_read_only_fields_show_the_focus_ring(qapp, qtbot):
    apply_theme("dark")
    edit = QLineEdit("value")
    edit.setReadOnly(True)
    assert _focused_edge_color(qapp, qtbot, edit) == qapp.theme.color("FOCUS_RING").name()


@pytest.mark.parametrize(
    "variant, token",
    [
        ("outline", "FOCUS_RING"),
        ("ghost", "FOCUS_RING"),
        ("primary", "FOCUS_RING_FILLED"),
        ("danger", "DANGER_FOCUS"),
        ("success", "SUCCESS_FOCUS"),
    ],
)
def test_tool_button_variants_show_focus(qapp, qtbot, variant, token):
    apply_theme("dark")
    button = QToolButton()
    button.setFocusPolicy(Qt.StrongFocus)
    button.setProperty("variant", variant)
    assert _focused_edge_color(qapp, qtbot, button) == qapp.theme.color(token).name()
