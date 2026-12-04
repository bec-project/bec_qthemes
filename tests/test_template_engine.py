import pytest

from bec_qthemes._render import render_qss
from bec_qthemes._template.engine import MissingTemplateVariables, Template


def _render(text: str, variables: dict, filters: dict | None = None) -> str:
    return Template(text, filters or {}).render(variables)


def test_plain_variable_substitution():
    assert _render("color: {{ FG }};", {"FG": "#fff"}) == "color: #fff;"


def test_quoted_string_literal_passthrough():
    assert _render('{{ "hello" }}', {}) == "hello"


def test_quoted_string_containing_pipe_is_not_split():
    result = _render('{{ "a|b" | upper }}', {}, {"upper": lambda v: v.upper()})
    assert result == "A|B"


def test_filter_chain_and_arguments():
    filters = {"wrap": lambda v, prefix="", suffix="": f"{prefix}{v}{suffix}"}
    result = _render('{{ NAME | wrap(prefix="<", suffix=">") }}', {"NAME": "x"}, filters)
    assert result == "<x>"


def test_filter_argument_with_comma_inside_quotes():
    captured = {}

    def catch(value, **kwargs):
        captured.update(kwargs)
        return value

    _render('{{ "icon" | catch(size="24,24", color=FG) }}', {"FG": "#abc"}, {"catch": catch})
    assert captured == {"size": "24,24", "color": "#abc"}


def test_unquoted_argument_resolves_variable():
    filters = {"echo": lambda v, color=None: f"{v}:{color}"}
    assert _render('{{ "i" | echo(color=PRIMARY) }}', {"PRIMARY": "#123"}, filters) == "i:#123"


def test_missing_variables_collected_into_one_error():
    with pytest.raises(MissingTemplateVariables) as excinfo:
        _render("{{ A }} {{ B }} {{ A }}", {})
    assert excinfo.value.names == ["A", "B"]


def test_unknown_filter_raises_value_error():
    with pytest.raises(ValueError, match="Unknown template filter"):
        _render("{{ X | nope }}", {"X": "1"})


def test_numeric_placeholder_values():
    assert _render("{{ 42 | double }}", {}, {"double": lambda v: v * 2}) == "84"


def test_render_qss_supports_legacy_percent_placeholders():
    assert render_qss({"FG": "#fff"}, "color: %%FG%%;") == "color: #fff;"


def test_render_qss_raises_on_unresolved_percent_placeholder():
    with pytest.raises(ValueError, match="Unresolved stylesheet placeholders"):
        render_qss({}, "color: %%MISSING%%;")


def test_render_qss_mixed_syntaxes():
    result = render_qss({"A": "1", "B": "2"}, "a: %%A%%; b: {{ B }};")
    assert result == "a: 1; b: 2;"
