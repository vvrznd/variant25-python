"""Lark-based parser for the educational configuration language."""

from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError

from .ast_nodes import Array, Declaration, Number, Reference, String
from .errors import ConfigSyntaxError


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
NEXT_CHARACTER_OFFSET = 1
ESCAPE_SEQUENCE_LENGTH = 2


@lru_cache(maxsize=1)
def _get_parser() -> Lark:
    """Load and cache the Lark grammar once per process."""
    return Lark.open(
        str(GRAMMAR_PATH),
        parser="lalr",
        start="start",
        propagate_positions=True,
    )


class AstBuilder(Transformer):
    """Convert Lark parse trees into immutable syntax tree nodes."""

    def start(self, children: list[object]) -> list[Declaration]:
        """Return all top-level global declarations."""
        return list(children)

    def number(self, children: list[object]) -> Number:
        """Build a numeric literal using exact decimal arithmetic."""
        token = str(children[0])
        try:
            return Number(Decimal(token))
        except InvalidOperation as error:
            raise ValueError(f"некорректное число: {token}") from error

    def string(self, children: list[object]) -> String:
        """Build a string literal and decode supported escapes."""
        token = str(children[0])
        return String(_decode_string(token[2:-1]))

    def array(self, children: list[object]) -> Array:
        """Build an array, including nested arrays."""
        return Array(tuple(item for item in children if item is not None))

    def reference(self, children: list[object]) -> Reference:
        """Build a source-located compile-time reference."""
        token = children[0]
        return Reference(str(token), token.line, token.column)

    def global_decl(self, children: list[object]) -> Declaration:
        """Build one named global declaration."""
        token, value = children
        return Declaration(
            name=str(token),
            value=value,
            line=token.line,
            column=token.column,
        )


def _decode_string(value: str) -> str:
    """Decode the escape sequences supported inside q(...) strings."""
    escapes = {
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "\\": "\\",
        "(": "(",
        ")": ")",
    }
    result: list[str] = []
    index = 0
    while index < len(value):
        char = value[index]
        if char == "\\" and index + NEXT_CHARACTER_OFFSET < len(value):
            next_char = value[index + 1]
            result.append(escapes.get(next_char, "\\" + next_char))
            index += ESCAPE_SEQUENCE_LENGTH
            continue
        result.append(char)
        index += 1
    return "".join(result)


def _syntax_message(error: UnexpectedInput, source: str) -> str:
    """Format a compact and useful Lark syntax diagnostic."""
    expected = sorted(getattr(error, "expected", []) or [])
    detail = "ожидался корректный элемент языка"
    if expected:
        detail = "ожидалось: " + ", ".join(expected[:6])
    context = error.get_context(source, span=30).strip()
    if context:
        return f"{detail}\n{context}"
    return detail


def parse(source: str) -> list[Declaration]:
    """Parse source text and return its top-level declarations."""
    parser = _get_parser()
    try:
        tree = parser.parse(source)
        return AstBuilder().transform(tree)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(
            _syntax_message(error, source),
            error.line,
            error.column,
        ) from error
    except VisitError as error:
        original = error.orig_exc
        raise ConfigSyntaxError(str(original)) from original
