from bec_qthemes._derive import qcolor
from bec_qthemes._main import _SIGNATURE_PROPERTY
from bec_qthemes._theme_io import write_theme_xml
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


def test_gallery_button_applies_theme_whose_name_differs_from_its_file(
    qapp, qtbot, tmp_cache, tmp_user_themes
):
    tmp_user_themes.mkdir(parents=True, exist_ok=True)
    write_theme_xml(tmp_user_themes / "beamline.xml", "Beamline Dark", {"FG": "#aabbcc"})
    window = GalleryWindow(theme="dark")
    qtbot.addWidget(window)
    buttons = {button.text(): button for button, _ in window._theme_buttons}

    buttons["Beamline Dark"].click()

    assert qapp.theme.theme == "Beamline Dark"
    assert qapp.theme.color("FG") == qcolor("#aabbcc")
    assert [button.text() for button, _ in window._theme_buttons if button.isChecked()] == [
        "Beamline Dark"
    ]
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")


def test_gallery_checks_only_the_user_theme_that_shadows_a_builtin(
    qapp, qtbot, tmp_cache, tmp_user_themes
):
    tmp_user_themes.mkdir(parents=True, exist_ok=True)
    write_theme_xml(tmp_user_themes / "dark.xml", "dark", {"FG": "#aabbcc"})
    window = GalleryWindow(theme="dark")
    qtbot.addWidget(window)

    checked = [path for button, path in window._theme_buttons if button.isChecked()]

    assert checked == [tmp_user_themes / "dark.xml"]
    qapp.setProperty(_SIGNATURE_PROPERTY, None)
    qapp.setStyleSheet("")
