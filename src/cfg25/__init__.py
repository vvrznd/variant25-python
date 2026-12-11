"""Translator for educational configuration language, Variant 25."""

from .compiler import compile_source
from .errors import ConfigError, ConfigEvaluationError, ConfigSyntaxError

__all__ = [
    "compile_source",
    "ConfigError",
    "ConfigEvaluationError",
    "ConfigSyntaxError",
]
