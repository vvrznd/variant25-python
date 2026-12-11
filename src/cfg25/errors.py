"""Errors raised by parsing, evaluation, and command-line execution."""


class ConfigError(Exception):
    """A user-facing configuration language error."""

    def __init__(
        self,
        message: str,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        """Store the message and optional source coordinates."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self) -> str:
        """Return a message with an optional source location."""
        if self.line is None or self.column is None:
            return self.message
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class ConfigSyntaxError(ConfigError):
    """A lexical or grammatical error in the source text."""


class ConfigEvaluationError(ConfigError):
    """An error while resolving compile-time constants."""
