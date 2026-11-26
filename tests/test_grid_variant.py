"""Grid trees (variant="grid"): cell editors keep a focus edge and labels stay readable."""

import pytest
from qtpy.QtWidgets import QComboBox, QLabel, QLineEdit, QTreeWidget, QTreeWidgetItem

from bec_qthemes import apply_theme
from bec_qthemes._derive import contrast_ratio
from bec_qthemes._main import _SIGNATURE_PROPERTY


@pytest.fixture(autouse=True)
def _reset_applied_state(qapp, tmp_cache):
    yield
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def _grid_tree(qtbot, cell_widget):
    tree = QTreeWidget()
    tree.setProperty("variant", "grid")
    tree.setHeaderLabels(["Name", "Value"])
    item = QTreeWidgetItem(tree, ["row"])
    tree.setItemWidget(item, 1, cell_widget)
    tree.resize(320, 120)
    qtbot.addWidget(tree)
    tree.show()
    qtbot.waitExposed(tree)
    return tree


def _count_pixels(widget, color) -> int:
    image = widget.grab().toImage()
    name = color.name()
    return sum(
        image.pixelColor(x, y).name() == name
        for x in range(image.width())
        for y in range(image.height())
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("editor_type", [QLineEdit, QComboBox], ids=["line_edit", "combo"])
def test_grid_cell_editor_shows_a_focus_edge(qapp, qtbot, theme, editor_type):
    apply_theme(theme)
    editor = editor_type()
    tree = _grid_tree(qtbot, editor)
    focus_ring = qapp.theme.color("FOCUS_RING")
    assert _count_pixels(editor, focus_ring) == 0

    editor.setFocus()
    qtbot.waitUntil(editor.hasFocus, timeout=1000)
    qapp.processEvents()

    assert _count_pixels(editor, focus_ring) > 0
    tree.close()


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_grid_labels_keep_text_contrast_on_every_row_state(qapp, qtbot, theme):
    apply_theme(theme)
    label = QLabel("Model")
    tree = _grid_tree(qtbot, label)
    text = label.palette().color(label.foregroundRole())

    assert text == qapp.theme.color("FG")
    for background in (
        "FIELD_BG",
        "TREE_HOVER_BG",
        "TREE_SELECTED_BG",
        "TREE_SELECTED_HOVER_BG",
        "TREE_SELECTED_INACTIVE_BG",
    ):
        assert contrast_ratio(text, qapp.theme.color(background)) >= 4.5, background
    tree.close()
