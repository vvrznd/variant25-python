"""Serializer that converts resolved values into valid TOML text."""

import json
from decimal import Decimal

from .ast_nodes import Array, Number, ResolvedDeclaration, String


def _format_number(value: Decimal) -> str:
    """Write every source number as a valid TOML floating-point value."""
    return format(value, "E")


def _format_value(value: Number | String | Array) -> str:
    """Serialize one resolved value, including nested arrays."""
    if isinstance(value, Number):
        return _format_number(value.value)
    if isinstance(value, String):
        return json.dumps(value.value, ensure_ascii=False)
    items = [_format_value(item) for item in value.items]
    return "[" + ", ".join(items) + "]"


def dumps(declarations: list[ResolvedDeclaration]) -> str:
    """Return a TOML document preserving declaration order."""
    lines = [
        f"{item.name} = {_format_value(item.value)}"
        for item in declarations
    ]
    return "\n".join(lines) + ("\n" if lines else "")
