"""Optional pyqtgraph integration: recolor existing and future plots to the theme."""

from __future__ import annotations


def apply_pyqtgraph_theme(mapping: dict[str, str]) -> None:
    """Sync pyqtgraph global config and all existing plot items with the theme.

    No-op when pyqtgraph is not installed or no QApplication exists. Uses the
    ``PLOT_*`` tokens produced by :func:`bec_qthemes._derive.normalize_mapping`.
    """
    try:
        import pyqtgraph as pg
        from qtpy.QtWidgets import QApplication
    except ImportError:
        return

    app = QApplication.instance()
    if app is None:
        return

    background_color = mapping.get("PLOT_BG", "#141414")
    foreground_color = mapping.get("PLOT_FG", "#e8ebf1")
    label_color = mapping.get("PLOT_LABEL", "#ffffff")
    axis_color = mapping.get("PLOT_AXIS", "#cccccc")

    # New plots pick the colors up from the global config...
    pg.setConfigOptions(foreground=foreground_color, background=background_color)

    # ...existing ones are updated in place. Every widget/item mutation is
    # individually guarded: live UIs can tear down plots concurrently
    # (RuntimeError "Internal C++ object already deleted"), and one dying
    # widget must not abort restyling the rest.
    axis_pen = pg.mkPen(color=axis_color)
    text_pen = pg.mkPen(color=label_color)
    for view in _graphics_views(app, pg):
        try:
            view.setBackground(background_color)
            items = view.scene().items()
        except (AttributeError, RuntimeError):
            continue
        for item in items:
            try:
                if isinstance(item, pg.PlotItem):
                    _restyle_plot_item(item, axis_pen, text_pen, label_color)
                elif isinstance(item, pg.HistogramLUTItem):
                    item.axis.setPen(axis_pen)
                    item.axis.setTextPen(text_pen)
            except RuntimeError:
                continue


def _graphics_views(app, pg) -> list:
    """Return all pyqtgraph views: plain PlotWidgets as well as GraphicsLayoutWidgets."""
    views = []
    for top in app.topLevelWidgets():
        if isinstance(top, pg.GraphicsView):
            views.append(top)
        views.extend(top.findChildren(pg.GraphicsView))
    return views


def _restyle_plot_item(plot_item, axis_pen, text_pen, label_color: str) -> None:
    for name in ("left", "right", "top", "bottom"):
        axis = plot_item.getAxis(name)
        if axis is None:
            continue
        axis.setPen(axis_pen)
        axis.setTextPen(text_pen)
        if axis.labelText:
            axis.setLabel(color=label_color)
    title_label = plot_item.titleLabel
    if title_label is not None and title_label.text:
        title_label.setText(title_label.text, color=label_color)
    legend = getattr(plot_item, "legend", None)
    if legend is not None:
        legend.setLabelTextColor(label_color)
        for _, label in getattr(legend, "items", []):
            label.setText(label.text, color=label_color)
