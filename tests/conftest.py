import pytest


@pytest.fixture(autouse=True)
def tmp_user_themes(tmp_path, monkeypatch):
    """Isolate every test from the real user themes dir (~/.config/bec_qthemes).

    Without this, a user theme shadowing a builtin (by design for apply_theme)
    would make test results depend on the developer's machine.
    """
    themes_dir = tmp_path / "user_themes"
    monkeypatch.setattr("bec_qthemes._util.user_themes_dir", lambda: themes_dir)
    monkeypatch.setattr("bec_qthemes._theme_io.user_themes_dir", lambda: themes_dir)
    return themes_dir


@pytest.fixture()
def tmp_cache(tmp_path, monkeypatch):
    """Redirect the SVG cache root into a temporary directory."""
    cache_root = tmp_path / "cache_base" / ".cache" / "bec_qthemes" / "vtest"

    def _cache_root(_version: str):
        return cache_root

    monkeypatch.setattr("bec_qthemes._util.get_cache_root_path", _cache_root)
    monkeypatch.setattr("bec_qthemes._cache.get_cache_root_path", _cache_root)
    monkeypatch.setattr("bec_qthemes._template.filter.get_cache_root_path", _cache_root)
    # In-memory path memo would leak cached paths between tests
    from bec_qthemes._template import filter as template_filter

    template_filter._PATH_MEMO.clear()
    yield cache_root
    template_filter._PATH_MEMO.clear()
