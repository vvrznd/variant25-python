"""Compile-time resolution of global constants and references."""

from .ast_nodes import (
    Array,
    Declaration,
    Number,
    Reference,
    ResolvedDeclaration,
    ResolvedValue,
    String,
    Value,
)
from .errors import ConfigEvaluationError


class ConstantResolver:
    """Resolve references, including forward references and nested arrays."""

    def __init__(self, declarations: list[Declaration]) -> None:
        """Prepare declaration lookup, result cache, and cycle tracking."""
        self.declarations = self._index_declarations(declarations)
        self.cache: dict[str, ResolvedValue] = {}
        self.active: list[str] = []

    @staticmethod
    def _index_declarations(
        declarations: list[Declaration],
    ) -> dict[str, Declaration]:
        """Create a name index and reject duplicate global declarations."""
        indexed: dict[str, Declaration] = {}
        for declaration in declarations:
            if declaration.name in indexed:
                raise ConfigEvaluationError(
                    f"повторное объявление '{declaration.name}'",
                    declaration.line,
                    declaration.column,
                )
            indexed[declaration.name] = declaration
        return indexed

    def resolve(self) -> list[ResolvedDeclaration]:
        """Resolve declarations while preserving their source order."""
        result: list[ResolvedDeclaration] = []
        for declaration in self.declarations.values():
            value = self._resolve_name(
                declaration.name,
                declaration.line,
                declaration.column,
            )
            result.append(ResolvedDeclaration(declaration.name, value))
        return result

    def _resolve_name(
        self,
        name: str,
        line: int,
        column: int,
    ) -> ResolvedValue:
        """Resolve one name and detect missing names or dependency cycles."""
        if name in self.cache:
            return self.cache[name]
        if name not in self.declarations:
            raise ConfigEvaluationError(
                f"неизвестная константа '{name}'", line, column
            )
        if name in self.active:
            chain = " -> ".join([*self.active, name])
            raise ConfigEvaluationError(
                f"циклическая зависимость констант: {chain}",
                line,
                column,
            )
        self.active.append(name)
        declaration = self.declarations[name]
        try:
            value = self._resolve_value(declaration.value)
        finally:
            self.active.pop()
        self.cache[name] = value
        return value

    def _resolve_value(self, value: Value) -> ResolvedValue:
        """Resolve references recursively inside values and arrays."""
        if isinstance(value, Reference):
            return self._resolve_name(
                value.name,
                value.line,
                value.column,
            )
        if isinstance(value, Array):
            items = (self._resolve_value(item) for item in value.items)
            return Array(tuple(items))
        return value


def resolve_constants(
    declarations: list[Declaration],
) -> list[ResolvedDeclaration]:
    """Evaluate every global declaration and return resolved values."""
    return ConstantResolver(declarations).resolve()
