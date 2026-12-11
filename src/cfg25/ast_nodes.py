"""Immutable syntax tree nodes for the Variant 25 language."""

from dataclasses import dataclass
from decimal import Decimal
from typing import TypeAlias


@dataclass(frozen=True)
class Number:
    """A numeric literal from the source language."""

    value: Decimal


@dataclass(frozen=True)
class String:
    """A string literal from the source language."""

    value: str


@dataclass(frozen=True)
class Reference:
    """A compile-time reference to a global declaration."""

    name: str
    line: int
    column: int


@dataclass(frozen=True)
class Array:
    """An ordered sequence of source-language values."""

    items: tuple["Value", ...]


Value: TypeAlias = Number | String | Reference | Array


@dataclass(frozen=True)
class Declaration:
    """A global declaration and its source location."""

    name: str
    value: Value
    line: int
    column: int


@dataclass(frozen=True)
class ResolvedDeclaration:
    """A declaration after compile-time references are evaluated."""

    name: str
    value: "ResolvedValue"


ResolvedValue: TypeAlias = Number | String | Array
