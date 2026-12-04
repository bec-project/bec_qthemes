"""Regression tests for the findings of the UI probe audit."""

import pytest
from qtpy.QtCore import QRect
from qtpy.QtGui import QColor
from qtpy.QtWidgets import (
    QDateEdit,
    QLineEdit,
    QSpinBox,
    QTabWidget,
    QTimeEdit,
    QToolButton,
    QWidget,
)

from bec_qthemes import apply_theme
from bec_qthemes._derive import contrast_ratio, normalize_mapping
from bec_qthemes._theme_io import THEMES_PATH, read_theme_xml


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


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_primary_text_contrast_has_headroom_for_antialiasing(theme):
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    mapping = normalize_mapping(mapping)
    assert contrast_ratio(QColor(mapping["PRIMARY"]), QColor(mapping["ON_PRIMARY"])) >= 4.7


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_disabled_controls_stand_out_from_the_page(theme):
    _, mapping = read_theme_xml(THEMES_PATH / f"{theme}.xml")
    mapping = normalize_mapping(mapping)
    page = QColor(mapping["BG"])
    assert contrast_ratio(QColor(mapping["DISABLED_BORDER"]), page) >= 1.3
    assert contrast_ratio(QColor(mapping["DISABLED_BG"]), page) >= 1.05
