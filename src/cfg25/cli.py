"""Command-line interface for the Variant 25 translator."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from .compiler import compile_source
from .errors import ConfigError


def _arguments() -> argparse.Namespace:
    """Read command-line options."""
    parser = argparse.ArgumentParser(
        prog="cfg25",
        description="Преобразование учебного языка варианта 25 в TOML.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="путь к выходному TOML-файлу",
    )
    return parser.parse_args()


def _write_atomically(path: Path, content: str) -> None:
    """Write output through a temporary file to avoid partial results."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            delete=False,
        ) as temporary:
            temporary.write(content)
            temporary_name = temporary.name
        os.replace(temporary_name, path)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.remove(temporary_name)


def main() -> int:
    """Read standard input and write a translated TOML file."""
    args = _arguments()
    output_path = Path(args.output)
    try:
        source = sys.stdin.read()
        result = compile_source(source)
        _write_atomically(output_path, result)
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
        return 3
    print(f"TOML сохранён: {output_path}", file=sys.stderr)
    return 0
