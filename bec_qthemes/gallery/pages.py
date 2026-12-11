"""Widget gallery pages.

Each page is registered via :func:`gallery_page` and returns a fully built
widget tree demonstrating one family of styled widgets, including disabled
and stateful variants so the stylesheet can be inspected exhaustively.
"""

from __future__ import annotations

from typing import Callable

from qtpy.QtCore import QDate, QDateTime, Qt, QTime
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import (
    QAbstractSpinBox,
    QCalendarWidget,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDateTimeEdit,
    QDial,
    QDialogButtonBox,
    QDockWidget,
    QDoubleSpinBox,
    QFontComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QKeySequenceEdit,
    QLabel,
    QLCDNumber,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMenuBar,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QSplitter,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QTimeEdit,
    QToolBar,
    QToolBox,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from bec_qthemes import material_icon

PAGES: list[tuple[str, Callable[[], QWidget]]] = []


def gallery_page(title: str):
    """Register a page builder under the given sidebar title."""

    def decorator(builder: Callable[[], QWidget]):
        PAGES.append((title, builder))
        return builder

    return decorator


def _icon(name: str, **kwargs) -> QIcon:
    return material_icon(name, convert_to_pixmap=False, **kwargs)


def _vbox_page(*sections: QWidget) -> QWidget:
    """Wrap sections in a scrollable vertical page."""
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(16, 16, 16, 16)
    layout.setSpacing(16)
    for section in sections:
        layout.addWidget(section)
    layout.addStretch(1)

    scroll = QScrollArea()
    scroll.setProperty("frameless", True)
    scroll.setWidgetResizable(True)
    scroll.setWidget(body)
    return scroll


def _section(title: str, content: QWidget) -> QGroupBox:
    box = QGroupBox(title)
    layout = QVBoxLayout(box)
    layout.setContentsMargins(12, 12, 12, 12)
    layout.addWidget(content)
    return box


def _grid(rows: list[list[QWidget | str]]) -> QWidget:
    """Lay widgets out in a labeled grid; strings become QLabels."""
    host = QWidget()
    grid = QGridLayout(host)
    grid.setHorizontalSpacing(12)
    grid.setVerticalSpacing(8)
    for r, row in enumerate(rows):
        for c, item in enumerate(row):
            widget = QLabel(item) if isinstance(item, str) else item
            grid.addWidget(widget, r, c)
    grid.setColumnStretch(len(max(rows, key=len)), 1)
    return host


def _row(*widgets: QWidget, stretch_last: bool = True) -> QWidget:
    host = QWidget()
    box = QHBoxLayout(host)
    box.setContentsMargins(0, 0, 0, 0)
    box.setSpacing(8)
    for widget in widgets:
        box.addWidget(widget)
    if stretch_last:
        box.addStretch(1)
    return host


def _disabled(widget: QWidget) -> QWidget:
    widget.setEnabled(False)
    return widget


# --------------------------------------------------------------------------- #
# Buttons
# --------------------------------------------------------------------------- #


@gallery_page("Buttons")
def page_buttons() -> QWidget:
    def push(text: str, *, variant: str | None = None) -> QPushButton:
        button = QPushButton(text)
        if variant:
            button.setProperty("variant", variant)
        return button

    default_btn = QPushButton("Default")
    default_btn.setDefault(True)
    checked = QPushButton("Checked")
    checked.setCheckable(True)
    checked.setChecked(True)
    icon_btn = QPushButton(_icon("rocket_launch"), "With icon")

    variants = _grid(
        [
            ["plain", QPushButton("Button"), "default", default_btn, "checked", checked],
            [
                "primary",
                push("Primary", variant="primary"),
                "outline",
                push("Outline", variant="outline"),
                "ghost",
                push("Ghost", variant="ghost"),
            ],
            [
                "danger",
                push("Danger", variant="danger"),
                "success",
                push("Success", variant="success"),
                "icon",
                icon_btn,
            ],
            [
                "disabled",
                _disabled(QPushButton("Disabled")),
                "disabled primary",
                _disabled(push("Disabled", variant="primary")),
                "disabled checked",
                _disabled(push("Disabled", variant="danger")),
            ],
        ]
    )

    tool_plain = QToolButton()
    tool_plain.setToolTip("Home")
    tool_plain.setIcon(_icon("home"))
    tool_text = QToolButton()
    tool_text.setText("Text")
    tool_text.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
    tool_text.setIcon(_icon("settings"))
    tool_checked = QToolButton()
    tool_checked.setToolTip("Pin")
    tool_checked.setIcon(_icon("push_pin"))
    tool_checked.setCheckable(True)
    tool_checked.setChecked(True)

    tool_menu = QToolButton()
    menu = QMenu("menu", tool_menu)  # parented: setMenu() does not take ownership
    menu.addAction(_icon("content_copy"), "Copy")
    menu.addAction(_icon("content_paste"), "Paste")
    tool_menu.setText("Menu")
    tool_menu.setMenu(menu)
    tool_menu.setPopupMode(QToolButton.MenuButtonPopup)
    tool_instant = QToolButton()
    tool_instant.setText("Instant")
    tool_instant.setMenu(menu)
    tool_instant.setPopupMode(QToolButton.InstantPopup)

    tool_sm = QToolButton()
    tool_sm.setToolTip("Remove")
    tool_sm.setIcon(_icon("remove"))
    tool_sm.setProperty("size", "sm")
    tool_lg = QToolButton()
    tool_lg.setToolTip("Add")
    tool_lg.setIcon(_icon("add"))
    tool_lg.setProperty("size", "lg")
    tool_disabled = QToolButton()
    tool_disabled.setToolTip("Blocked")
    tool_disabled.setIcon(_icon("block"))
    tool_disabled.setEnabled(False)

    tools = _grid(
        [
            [
                "icon",
                tool_plain,
                "text+icon",
                tool_text,
                "checked",
                tool_checked,
                "disabled",
                tool_disabled,
            ],
            [
                "menu popup",
                tool_menu,
                "instant popup",
                tool_instant,
                "small",
                tool_sm,
                "large",
                tool_lg,
            ],
        ]
    )

    return _vbox_page(_section("QPushButton", variants), _section("QToolButton", tools))


# --------------------------------------------------------------------------- #
# Inputs
# --------------------------------------------------------------------------- #


@gallery_page("Text inputs")
def page_text_inputs() -> QWidget:
    plain = QLineEdit()
    plain.setPlaceholderText("Placeholder text…")
    filled = QLineEdit("Filled value")
    clearable = QLineEdit("Clearable")
    clearable.setClearButtonEnabled(True)
    read_only = QLineEdit("Read-only value")
    read_only.setReadOnly(True)
    password = QLineEdit("secret")
    password.setEchoMode(QLineEdit.Password)

    error = QLineEdit("Invalid input")
    error.setProperty("state", "error")
    warning = QLineEdit("Check this value")
    warning.setProperty("state", "warning")
    success = QLineEdit("Looks good")
    success.setProperty("state", "success")

    line_edits = _grid(
        [
            ["empty", plain, "filled", filled],
            ["clear button", clearable, "read-only", read_only],
            ["password", password, "disabled", _disabled(QLineEdit("Disabled"))],
            ["error", error, "warning", warning],
            ["success", success, "key sequence", QKeySequenceEdit()],
        ]
    )

    text_edit = QTextEdit()
    text_edit.setPlainText(
        "QTextEdit — rich text editor.\nSelect some text to see selection colors."
    )
    plain_edit = QPlainTextEdit()
    plain_edit.setPlainText("QPlainTextEdit — plain text editor.")
    disabled_edit = QTextEdit()
    disabled_edit.setPlainText("Disabled editor")
    disabled_edit.setEnabled(False)
    editors = _row(text_edit, plain_edit, disabled_edit, stretch_last=False)

    combo = QComboBox()
    combo.addItems(["Alpha", "Bravo", "Charlie", "Delta"])
    editable = QComboBox()
    editable.setEditable(True)
    editable.addItems(["Editable", "Second", "Third"])
    many = QComboBox()
    many.addItems([f"Item {i:02d}" for i in range(30)])
    disabled_combo = QComboBox()
    disabled_combo.addItems(["Disabled"])
    combos = _grid(
        [
            ["plain", combo, "editable", editable],
            ["scrolling popup", many, "disabled", _disabled(disabled_combo)],
            ["font combo", QFontComboBox(), "", QWidget()],
        ]
    )

    return _vbox_page(
        _section("QLineEdit", line_edits),
        _section("Text editors", editors),
        _section("QComboBox", combos),
    )


@gallery_page("Spin boxes & dates")
def page_spinboxes() -> QWidget:
    def spin(**kwargs) -> QSpinBox:
        box = QSpinBox()
        box.setRange(-100, 100)
        box.setValue(42)
        for key, value in kwargs.items():
            getattr(box, key)(value)
        return box

    arrows = spin()
    plus_minus = spin(setButtonSymbols=QAbstractSpinBox.PlusMinus)
    no_buttons = spin(setButtonSymbols=QAbstractSpinBox.NoButtons)
    suffixed = spin(setSuffix=" ms")
    double_box = QDoubleSpinBox()
    double_box.setDecimals(3)
    double_box.setValue(3.141)
    read_only = spin()
    read_only.setReadOnly(True)

    spins = _grid(
        [
            ["arrows", arrows, "plus/minus", plus_minus],
            ["no buttons", no_buttons, "suffix", suffixed],
            ["double", double_box, "read-only", read_only],
            ["disabled", _disabled(spin()), "", QWidget()],
        ]
    )

    date_edit = QDateEdit(QDate.currentDate())
    date_edit.setCalendarPopup(True)
    time_edit = QTimeEdit(QTime.currentTime())
    datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
    datetime_edit.setCalendarPopup(True)
    dates = _grid(
        [
            ["date (popup)", date_edit, "time", time_edit],
            ["date-time", datetime_edit, "disabled", _disabled(QDateEdit())],
        ]
    )

    return _vbox_page(
        _section("QSpinBox / QDoubleSpinBox", spins),
        _section("Date & time", dates),
        _section("QCalendarWidget", QCalendarWidget()),
    )


@gallery_page("Checks & radios")
def page_checks() -> QWidget:
    unchecked = QCheckBox("Unchecked")
    checked = QCheckBox("Checked")
    checked.setChecked(True)
    tristate = QCheckBox("Partially checked")
    tristate.setTristate(True)
    tristate.setCheckState(Qt.PartiallyChecked)
    checks = _grid(
        [
            [unchecked, checked, tristate],
            [
                _disabled(QCheckBox("Disabled")),
                _disabled(_checked_box("Disabled checked")),
                _disabled(_partial_box("Disabled partial")),
            ],
        ]
    )

    radio_a = QRadioButton("Option A")
    radio_a.setChecked(True)
    radio_b = QRadioButton("Option B")
    radio_c = QRadioButton("Option C")
    checked_disabled = QRadioButton("Disabled checked")
    checked_disabled.setAutoExclusive(False)
    checked_disabled.setChecked(True)
    radios_host = QWidget()
    radios_layout = QHBoxLayout(radios_host)
    radios_layout.setContentsMargins(0, 0, 0, 0)
    for radio in (radio_a, radio_b, radio_c):
        radios_layout.addWidget(radio)
    radios_layout.addWidget(_disabled(QRadioButton("Disabled")))
    radios_layout.addWidget(_disabled(checked_disabled))
    radios_layout.addStretch(1)

    return _vbox_page(_section("QCheckBox", checks), _section("QRadioButton", radios_host))


def _checked_box(text: str) -> QCheckBox:
    box = QCheckBox(text)
    box.setChecked(True)
    return box


def _partial_box(text: str) -> QCheckBox:
    box = QCheckBox(text)
    box.setTristate(True)
    box.setCheckState(Qt.PartiallyChecked)
    return box


@gallery_page("Sliders & progress")
def page_sliders() -> QWidget:
    def slider(orientation=Qt.Horizontal, ticks=False, value=42) -> QSlider:
        widget = QSlider(orientation)
        widget.setRange(0, 100)
        widget.setValue(value)
        if ticks:
            widget.setTickInterval(10)
            widget.setTickPosition(QSlider.TicksBelow)
        return widget

    horizontal = _grid(
        [
            ["plain", slider(), "with ticks", slider(ticks=True)],
            ["disabled", _disabled(slider()), "", QWidget()],
        ]
    )

    verticals = _row(
        slider(Qt.Vertical), slider(Qt.Vertical, value=80), _disabled(slider(Qt.Vertical))
    )
    verticals.setFixedHeight(120)

    def progress(value: int | None, text_visible: bool = True) -> QProgressBar:
        bar = QProgressBar()
        if value is None:
            bar.setRange(0, 0)  # indeterminate
        else:
            bar.setValue(value)
        bar.setTextVisible(text_visible)
        return bar

    bars = _grid(
        [
            ["0 %", progress(0), "50 %", progress(50)],
            ["100 %", progress(100), "no text", progress(75, text_visible=False)],
            ["indeterminate", progress(None), "disabled", _disabled(progress(50))],
        ]
    )

    dial = QDial()
    dial.setValue(30)
    dial.setNotchesVisible(True)
    lcd = QLCDNumber(5)
    lcd.display(80.85)
    misc = _row(dial, lcd, stretch_last=True)

    return _vbox_page(
        _section("QSlider — horizontal", horizontal),
        _section("QSlider — vertical", verticals),
        _section("QProgressBar", bars),
        _section("QDial & QLCDNumber", misc),
    )


# --------------------------------------------------------------------------- #
# Item views
# --------------------------------------------------------------------------- #


@gallery_page("Item views")
def page_views() -> QWidget:
    list_widget = QListWidget()
    list_widget.setAlternatingRowColors(True)
    for i, (icon_name, label) in enumerate(
        [
            ("folder", "Documents"),
            ("image", "Pictures"),
            ("movie", "Videos"),
            ("music_note", "Music"),
            ("download", "Downloads"),
            ("terminal", "Scripts"),
        ]
    ):
        item = QListWidgetItem(_icon(icon_name), label)
        list_widget.addItem(item)
        if i == 1:
            item.setSelected(True)
    list_widget.setFixedHeight(180)

    tree = QTreeWidget()
    tree.setHeaderLabels(["Device", "Value", "Status"])
    tree.setAlternatingRowColors(True)
    for group_name, children in [
        ("Motors", [("samx", "12.5 mm", "idle"), ("samy", "-3.1 mm", "moving")]),
        ("Detectors", [("eiger", "9.4 kHz", "armed"), ("pilatus", "—", "offline")]),
    ]:
        top = QTreeWidgetItem([group_name, "", ""])
        for child in children:
            top.addChild(QTreeWidgetItem(list(child)))
        tree.addTopLevelItem(top)
    tree.expandAll()
    tree.topLevelItem(0).child(1).setSelected(True)
    tree.setFixedHeight(200)

    table = QTableWidget(5, 4)
    table.setHorizontalHeaderLabels(["Scan", "Motor", "Points", "Status"])
    rows = [
        ("142", "samx", "101", "done"),
        ("143", "samy", "51", "done"),
        ("144", "samx", "201", "running"),
        ("145", "rotx", "360", "queued"),
        ("146", "samz", "11", "queued"),
    ]
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            table.setItem(r, c, QTableWidgetItem(value))
    table.setSortingEnabled(True)  # after filling, so rows stay intact
    table.selectRow(2)
    table.setFixedHeight(220)

    return _vbox_page(
        _section("QListWidget", list_widget),
        _section("QTreeWidget", tree),
        _section("QTableWidget (sortable)", table),
    )


# --------------------------------------------------------------------------- #
# Containers
# --------------------------------------------------------------------------- #


@gallery_page("Tabs & containers")
def page_containers() -> QWidget:
    def tab_widget(position) -> QTabWidget:
        tabs = QTabWidget()
        tabs.setTabPosition(position)
        for name in ("First", "Second", "Third"):
            page = QLabel(f"{name} page content")
            page.setAlignment(Qt.AlignCenter)
            tabs.addTab(page, name)
        tabs.setTabEnabled(2, False)
        tabs.setFixedHeight(140)
        return tabs

    tabs_north = tab_widget(QTabWidget.North)
    tabs_south = tab_widget(QTabWidget.South)
    tabs_west = tab_widget(QTabWidget.West)
    tabs_east = tab_widget(QTabWidget.East)
    tab_grid = _grid([[tabs_north, tabs_south], [tabs_west, tabs_east]])

    plain_group = QGroupBox("Plain group")
    QVBoxLayout(plain_group).addWidget(QLabel("Content"))
    flat_group = QGroupBox("Flat group")
    flat_group.setFlat(True)
    QVBoxLayout(flat_group).addWidget(QLabel("Content"))
    checkable_group = QGroupBox("Checkable group")
    checkable_group.setCheckable(True)
    QVBoxLayout(checkable_group).addWidget(QLabel("Content"))
    groups = _row(plain_group, flat_group, checkable_group, stretch_last=False)

    toolbox = QToolBox()
    for name, icon_name in [("General", "tune"), ("Display", "palette"), ("Advanced", "science")]:
        page = QLabel(f"{name} settings")
        page.setAlignment(Qt.AlignCenter)
        toolbox.addItem(page, _icon(icon_name), name)
    toolbox.setFixedHeight(220)

    splitter = QSplitter()
    for name in ("Left pane", "Center pane", "Right pane"):
        label = QLabel(name)
        label.setAlignment(Qt.AlignCenter)
        label.setFrameShape(QFrame.StyledPanel)
        splitter.addWidget(label)
    splitter.setFixedHeight(80)

    return _vbox_page(
        _section("QTabWidget — four positions", tab_grid),
        _section("QGroupBox", groups),
        _section("QToolBox", toolbox),
        _section("QSplitter", splitter),
    )


@gallery_page("Menus & bars")
def page_menus() -> QWidget:
    window = QMainWindow()
    window.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

    menu_bar = QMenuBar()
    file_menu = menu_bar.addMenu("File")
    file_menu.addAction(_icon("description"), "New").setShortcut("Ctrl+N")
    file_menu.addAction(_icon("folder_open"), "Open…").setShortcut("Ctrl+O")
    file_menu.addSeparator()
    recent = file_menu.addMenu("Open recent")
    recent.addAction("scan_142.h5")
    recent.addAction("scan_141.h5")
    file_menu.addSeparator()
    file_menu.addAction(_icon("logout"), "Quit")
    edit_menu = menu_bar.addMenu("Edit")
    toggle = edit_menu.addAction("Auto-save")
    toggle.setCheckable(True)
    toggle.setChecked(True)
    edit_menu.addAction("Preferences…").setEnabled(False)
    menu_bar.addMenu("Help")
    window.setMenuBar(menu_bar)

    toolbar = QToolBar("Main toolbar")
    toolbar.setMovable(True)
    toolbar.addAction(_icon("play_arrow"), "Run")
    toolbar.addAction(_icon("pause"), "Pause")
    stop = toolbar.addAction(_icon("stop"), "Stop")
    stop.setEnabled(False)
    toolbar.addSeparator()
    toolbar.addAction(_icon("refresh"), "Reload")
    toolbar.addWidget(QLineEdit("toolbar line edit"))
    window.addToolBar(toolbar)

    central = QLabel("Hover the menus above; right-click for a context menu.")
    central.setAlignment(Qt.AlignCenter)
    central.setContextMenuPolicy(Qt.ActionsContextMenu)
    central.addAction(_icon("content_copy"), "Copy")
    window.setCentralWidget(central)

    status = QStatusBar()
    status.showMessage("Ready — status bar message")
    status.addPermanentWidget(QLabel("scan 142"))
    window.setStatusBar(status)
    window.setMinimumHeight(320)

    host = QWidget()
    layout = QVBoxLayout(host)
    layout.setContentsMargins(16, 16, 16, 16)
    layout.addWidget(window)
    return host


@gallery_page("Dock widgets")
def page_docks() -> QWidget:
    window = QMainWindow()
    window.setDockNestingEnabled(True)

    central = QLabel("Central widget — drag the docks around")
    central.setAlignment(Qt.AlignCenter)
    window.setCentralWidget(central)

    for title, area, content in [
        ("Device list", Qt.LeftDockWidgetArea, QListWidget()),
        ("Console", Qt.BottomDockWidgetArea, QPlainTextEdit("log output…")),
        ("Properties", Qt.RightDockWidgetArea, QTextEdit("properties")),
    ]:
        dock = QDockWidget(title)
        dock.setWidget(content)
        window.addDockWidget(area, dock)
    window.setMinimumHeight(400)

    host = QWidget()
    layout = QVBoxLayout(host)
    layout.setContentsMargins(16, 16, 16, 16)
    layout.addWidget(window)
    return host


@gallery_page("Dialog buttons & text")
def page_text() -> QWidget:
    buttons = QDialogButtonBox(
        QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Apply
    )

    browser = QTextBrowser()
    browser.setOpenExternalLinks(False)
    browser.setHtml(
        "<h1>Heading 1</h1><h2>Heading 2</h2>"
        "<p>Paragraph with <b>bold</b>, <i>italic</i>, <code>code</code> and "
        "<a href='https://example.org'>a link</a>.</p>"
        "<ul><li>First bullet</li><li>Second bullet</li></ul>"
        "<pre>preformatted block</pre>"
    )
    browser.setFixedHeight(220)

    tooltip_label = QPushButton("Hover me for a tooltip")
    tooltip_label.setToolTip("Tooltip text — styled by the theme")

    return _vbox_page(
        _section("QDialogButtonBox", buttons),
        _section("Rich text (QTextBrowser)", browser),
        _section("QToolTip", _row(tooltip_label)),
    )


@gallery_page("Effects")
def page_effects() -> QWidget:
    from bec_qthemes.effects import add_elevation, animate, enable_hover_glow

    def card(title: str, text: str) -> QFrame:
        frame = QFrame()
        frame.setProperty("variant", "card")
        frame.setMinimumSize(220, 110)
        layout = QVBoxLayout(frame)
        heading = QLabel(title)
        heading.setStyleSheet("font-weight: 600;")
        body = QLabel(text)
        body.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(body)
        layout.addStretch(1)
        return frame

    glow = card("Hover glow", "Move the mouse over this card.")
    enable_hover_glow(glow)
    lifted = card("Elevation", "A soft shadow lifts this card off the page.")
    add_elevation(lifted)
    both = card("Both", "Elevation and hover glow together.")
    enable_hover_glow(both)
    add_elevation(both, level=2)

    panel = card("Animated size", "This panel slides open and closed.")
    panel.setMinimumSize(0, 0)
    panel.setMaximumHeight(120)
    toggle = QPushButton("Toggle panel")
    toggle.setProperty("variant", "primary")
    toggle.clicked.connect(
        lambda: animate(panel, b"maximumHeight", 0 if panel.maximumHeight() else 120)
    )

    return _vbox_page(
        _section("Cards", _row(glow, lifted, both, stretch_last=False)),
        _section("Motion", _row(toggle, panel, stretch_last=False)),
    )


@gallery_page("Icons")
def page_icons() -> QWidget:
    sample = [
        "home",
        "settings",
        "search",
        "menu",
        "close",
        "add",
        "remove",
        "edit",
        "delete",
        "save",
        "refresh",
        "check",
        "cancel",
        "info",
        "warning",
        "error",
        "folder",
        "download",
        "upload",
        "visibility",
        "visibility_off",
        "star",
        "favorite",
        "rocket_launch",
        "science",
        "bolt",
        "palette",
        "dark_mode",
        "light_mode",
        "monitoring",
        "precision_manufacturing",
        "biotech",
    ]
    host = QWidget()
    grid = QGridLayout(host)
    grid.setSpacing(4)
    columns = 8
    for index, name in enumerate(sample):
        cell = QToolButton()
        cell.setIcon(_icon(name))
        cell.setToolTip(name)
        cell.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        cell.setAutoRaise(True)
        cell.setMinimumWidth(110)
        # Long names are elided to the cell; the tooltip carries the full name
        cell.setText(cell.fontMetrics().elidedText(name, Qt.ElideMiddle, 104))
        grid.addWidget(cell, index // columns, index % columns)

    filled_row = QWidget()
    filled_layout = QHBoxLayout(filled_row)
    filled_layout.setContentsMargins(0, 0, 0, 0)
    for name in ("favorite", "star", "home", "settings"):
        for filled in (False, True):
            cell = QToolButton()
            cell.setIcon(_icon(name, filled=filled))
            cell.setToolTip(f"{name} filled={filled}")
            filled_layout.addWidget(cell)
    filled_layout.addStretch(1)

    return _vbox_page(
        _section("material_icon() — outlined set (palette-colored)", host),
        _section("Outlined vs filled", filled_row),
    )


@gallery_page("Plots (pyqtgraph)")
def page_plots() -> QWidget:
    try:
        import numpy as np
        import pyqtgraph as pg
    except ImportError:
        placeholder = QLabel("pyqtgraph is not installed — plot styling not shown.")
        placeholder.setAlignment(Qt.AlignCenter)
        return placeholder

    layout_widget = pg.GraphicsLayoutWidget()
    plot = layout_widget.addPlot(title="Waveform")
    x = np.linspace(0, 4 * np.pi, 300)
    plot.addLegend()
    plot.plot(x, np.sin(x), pen=pg.mkPen(width=2), name="sin")
    plot.plot(x, np.cos(x) * 0.6, pen=pg.mkPen("#B53565", width=2), name="cos")
    plot.setLabel("bottom", "angle", units="rad")
    plot.setLabel("left", "amplitude")
    image_plot = layout_widget.addPlot(title="Image")
    image = pg.ImageItem(np.random.normal(size=(64, 64)))
    image_plot.addItem(image)
    layout_widget.setMinimumHeight(360)

    return _vbox_page(_section("pyqtgraph — themed via apply_theme()", layout_widget))
