"""High-level compilation pipeline for Variant 25 source text."""

from .evaluator import resolve_constants
from .parser import parse
from .toml_writer import dumps


def compile_source(source: str) -> str:
    """Parse, resolve, and serialize a source document as TOML."""
    declarations = parse(source)
    resolved = resolve_constants(declarations)
    return dumps(resolved)
