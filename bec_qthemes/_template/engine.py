"""Minimal jinja-like template engine for QSS: ``{{ value | filter(...) }}``."""

from __future__ import annotations

import re
from dataclasses import dataclass

from bec_qthemes._util import multi_replace


@dataclass(frozen=True)
class _Placeholder:
    match_text: str
    value: str | int | float
    filters: tuple[str, ...]


def _split_outside_quotes(text: str, separator: str) -> list[str]:
    """Split on ``separator`` characters that are not inside quotes."""
    parts: list[str] = []
    current = ""
    quote_char: str | None = None
    for char in text:
        if quote_char is None and char in ("'", '"'):
            quote_char = char
            current += char
        elif char == quote_char:
            quote_char = None
            current += char
        elif char == separator and quote_char is None:
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return parts


class MissingTemplateVariables(ValueError):
    """Raised when a template references variables absent from the mapping."""

    def __init__(self, names: list[str]):
        self.names = sorted(set(names))
        super().__init__(f"Unresolved template variables: {self.names}")


class Template:
    """Renders ``{{ ... }}`` placeholders with variable lookup and filters."""

    _PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}", re.S)

    def __init__(self, text: str, filters: dict):
        self._target_text = text
        self._filters = filters
        self._vars: dict[str, str] = {}

    @staticmethod
    def _to_py_value(text: str):
        try:
            return int(text)
        except ValueError:
            try:
                return float(text)
            except ValueError:
                return text

    @classmethod
    def _parse_placeholders(cls, text: str) -> set[_Placeholder]:
        placeholders: set[_Placeholder] = set()
        for match in re.finditer(cls._PLACEHOLDER_RE, text):
            match_text = match.group()
            content = match_text[2:-2].strip()
            parts = _split_outside_quotes(content, "|")
            value = cls._to_py_value(parts[0].strip())
            filters = tuple(part.strip() for part in parts[1:])
            placeholders.add(_Placeholder(match_text, value, filters))
        return placeholders

    def _run_filter(self, value, filter_text: str):
        name, _, arg_text = filter_text.partition("(")
        name = name.strip()
        if name not in self._filters:
            raise ValueError(f"Unknown template filter: {name!r}")
        if not arg_text:
            return self._filters[name](value)

        arguments: dict[str, str] = {}
        for arg_part in _split_outside_quotes(arg_text.rstrip(")"), ","):
            arg_part = arg_part.strip()
            if not arg_part:
                continue
            key, separator, raw = arg_part.partition("=")
            if not separator:
                raise ValueError(f"Filter argument without '=': {arg_part!r} in {filter_text!r}")
            raw = raw.strip()
            if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in ("'", '"'):
                raw = raw[1:-1]
            elif raw in self._vars:
                raw = str(self._vars[raw])
            elif raw.isidentifier() and raw.isupper():
                # ALL_CAPS tokens are variable references by convention; a typo
                # must not silently become a literal string (e.g. an icon fill).
                raise MissingTemplateVariables([raw])
            arguments[key.strip()] = raw
        return self._filters[name](value, **arguments)

    def render(self, replacements: dict) -> str:
        """Render all placeholders; collect every missing variable before failing."""
        self._vars = replacements
        placeholders = self._parse_placeholders(self._target_text)
        missing: list[str] = []
        new_replacements: dict[str, str] = {}
        for placeholder in placeholders:
            value = placeholder.value
            if isinstance(value, str) and value:
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]  # quoted string literal
                else:
                    if value not in replacements:
                        missing.append(value)
                        continue
                    value = replacements[value]
            for filter_text in placeholder.filters:
                value = self._run_filter(value, filter_text)
            new_replacements[placeholder.match_text] = str(value)
        if missing:
            raise MissingTemplateVariables(missing)
        return multi_replace(self._target_text, new_replacements)
