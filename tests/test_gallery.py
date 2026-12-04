from bec_qthemes._main import _SIGNATURE_PROPERTY
from bec_qthemes.gallery import GalleryWindow
from bec_qthemes.gallery.pages import PAGES


def test_gallery_covers_all_pages(qapp, qtbot, tmp_cache):
    assert len(PAGES) >= 10
    window = GalleryWindow(theme="dark")
    qtbot.addWidget(window)
    assert window.stack.count() == len(PAGES)
    assert window.sidebar.count() == len(PAGES)
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_gallery_screenshot_mode(qapp, qtbot, tmp_path, tmp_cache):
    window = GalleryWindow(theme="dark")
    qtbot.addWidget(window)
    window.show()
    saved = window.capture_all_pages(tmp_path / "shots", ["dark", "light"])
    assert len(saved) == 2 * len(PAGES)
    assert all(path.exists() and path.stat().st_size > 0 for path in saved)
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")
