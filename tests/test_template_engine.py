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


def test_render_qss_names_every_missing_token():
    with pytest.raises(ValueError, match="FG.*MISSING"):
        render_qss({}, "color: {{ FG }}; background: {{ MISSING }};")


def test_unresolved_filter_argument_variable_raises():
    template = Template('{{ "x" | echo(color=NOT_A_VAR) }}', {"echo": lambda v, color=None: v})
    with pytest.raises(MissingTemplateVariables, match="NOT_A_VAR"):
        template.render({"FG": "#fff"})
    # lowercase literals (true/false) still pass through
    captured = {}

    def catch(value, filled=None):
        captured["filled"] = filled
        return value

    Template('{{ "x" | catch(filled=true) }}', {"catch": catch}).render({})
    assert captured["filled"] == "true"
