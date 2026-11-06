from pathlib import Path

import pytest

from bec_qthemes import clear_svg_cache, material_icon
from bec_qthemes._template import filter as template_filter
from bec_qthemes._template.filter import _PATH_MEMO, material_icon_path, material_icon_url


def test_material_icon_reexport_produces_pixmap(qapp):
    pixmap = material_icon("home", size=(16, 16))
    assert not pixmap.isNull()


def test_material_icon_url_writes_cached_svg(qapp, tmp_cache):
    url = material_icon_url("home", size="20,20", color="#ff0000")
    assert url.startswith("url(") and url.endswith(".svg)")
    svg_path = url[4:-1]
    with open(svg_path, encoding="utf-8") as f:
        content = f.read()
    assert 'fill="#ff0000"' in content
    assert 'width="20"' in content
    # Second call is memoized to the same path
    assert material_icon_url("home", size="20,20", color="#ff0000") == url


def test_material_icon_url_unknown_icon_returns_empty(qapp, tmp_cache):
    assert material_icon_url("definitely_not_an_icon_xyz") == ""


def test_material_icon_url_rgba_color(qapp, tmp_cache):
    url = material_icon_url("home", size="16,16", color="rgba(96, 137, 239, 22%)")
    assert url.startswith("url(")


def test_material_icon_path_strips_url_wrapper(qapp, tmp_cache):
    path = material_icon_path("home", size="16,16")
    assert not path.startswith("url(")
    assert path.endswith(".svg")


def test_clear_svg_cache_removes_files_and_memo(qapp, tmp_cache):
    material_icon_url("home", size="16,16", color="#00ff00")
    assert any(tmp_cache.rglob("*.svg"))
    assert _PATH_MEMO
    clear_svg_cache()
    assert not any(tmp_cache.rglob("*.svg"))
    assert not _PATH_MEMO


def test_clear_svg_cache_specific_theme(qapp, tmp_cache):
    previous = qapp.property("theme")
    qapp.setProperty("theme", "alpha")
    material_icon_url("home", size="16,16")
    qapp.setProperty("theme", "beta")
    material_icon_url("home", size="16,16")
    clear_svg_cache("alpha")
    assert not (tmp_cache / "alpha").exists()
    assert (tmp_cache / "beta").exists()
    qapp.setProperty("theme", previous)


def test_icon_files_are_written_atomically(tmp_path, monkeypatch):
    target = tmp_path / "sub" / "icon.svg"
    template_filter._write_atomic(target, "<svg/>")
    assert target.read_text() == "<svg/>"
    assert [path.name for path in target.parent.iterdir()] == ["icon.svg"]

    def fail(*_):
        raise OSError("disk full")

    monkeypatch.setattr(template_filter.os, "replace", fail)
    with pytest.raises(OSError):
        template_filter._write_atomic(target, "<svg>new</svg>")
    assert target.read_text() == "<svg/>"
    assert [path.name for path in target.parent.iterdir()] == ["icon.svg"]


def test_bad_rotate_argument_returns_empty_url():
    assert template_filter.material_icon_url("home", rotate="x") == ""


def test_icons_survive_an_unwritable_cache(tmp_path, tmp_cache, monkeypatch):
    real_write = template_filter._write_atomic
    fallback = tmp_path / "fallback"

    def write(path, text):
        if fallback not in path.parents:
            raise PermissionError("read-only file system")
        real_write(path, text)

    monkeypatch.setattr(template_filter, "_write_atomic", write)
    monkeypatch.setattr(template_filter, "_fallback_cache_dir", lambda: fallback, raising=False)
    url = template_filter.material_icon_url("home", color="#ff0000")
    assert url.startswith(f"url({fallback}")
    assert Path(url[4:-1]).is_file()
