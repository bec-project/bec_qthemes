import pytest

from bec_qthemes._theme_io import (
    QSS_PATH,
    THEMES_PATH,
    ensure_default_user_themes,
    find_theme_file,
    list_qss_files,
    list_theme_files,
    read_theme_xml,
    write_theme_xml,
)


def test_builtin_data_paths_exist():
    assert QSS_PATH.is_file()
    assert (THEMES_PATH / "dark.xml").is_file()
    assert (THEMES_PATH / "light.xml").is_file()
    assert QSS_PATH in list_qss_files()


def test_read_builtin_themes():
    for stem in ("dark", "light"):
        name, mapping = read_theme_xml(THEMES_PATH / f"{stem}.xml")
        assert name == stem
        assert "PRIMARY" in mapping and "BG" in mapping
        assert mapping["THEME_MODE"] == stem


def test_write_read_roundtrip_and_mode_stamp(tmp_path):
    path = tmp_path / "custom.xml"
    write_theme_xml(path, "custom", {"BG": "#101010", "FG": "#eeeeee"})
    name, mapping = read_theme_xml(path)
    assert name == "custom"
    assert mapping["BG"] == "#101010"
    assert mapping["THEME_MODE"] == "dark"
    assert mapping["IS_DARK"] == "true"


def test_read_invalid_xml_raises(tmp_path):
    empty = tmp_path / "empty.xml"
    empty.write_text("")
    with pytest.raises(ValueError, match="is empty"):
        read_theme_xml(empty)

    bad_root = tmp_path / "bad.xml"
    bad_root.write_text("<nope/>")
    with pytest.raises(ValueError, match="must have root <theme>"):
        read_theme_xml(bad_root)

    broken = tmp_path / "broken.xml"
    broken.write_text("<theme")
    with pytest.raises(ValueError, match="Invalid XML"):
        read_theme_xml(broken)

    with pytest.raises(ValueError, match="Cannot read"):
        read_theme_xml(tmp_path / "missing.xml")


def test_find_theme_file_builtin_and_user_shadowing(tmp_user_themes):
    assert find_theme_file("dark") == THEMES_PATH / "dark.xml"
    assert find_theme_file("does-not-exist") is None

    write_theme_xml(tmp_user_themes / "dark.xml", "dark", {"BG": "#000000"})
    assert find_theme_file("dark") == tmp_user_themes / "dark.xml"


def test_list_theme_files_includes_user_dir(tmp_user_themes):
    builtin_count = len(list_theme_files())
    write_theme_xml(tmp_user_themes / "mine.xml", "mine", {"BG": "#000000"})
    assert len(list_theme_files()) == builtin_count + 1


def test_ensure_default_user_themes_seeds_once(tmp_user_themes):
    ensure_default_user_themes()
    seeded = sorted(p.name for p in tmp_user_themes.glob("*.xml"))
    assert seeded  # defaults were written
    (tmp_user_themes / seeded[0]).unlink()
    ensure_default_user_themes()  # must not re-seed once any theme exists
    assert sorted(p.name for p in tmp_user_themes.glob("*.xml")) == seeded[1:]
