"""TOML serializer tests and standard-library TOML validation."""

import tomllib
import unittest
from decimal import Decimal

from cfg25.ast_nodes import Array, Number, ResolvedDeclaration, String
from cfg25.toml_writer import dumps


class TomlWriterTests(unittest.TestCase):
    """Ensure generated output is valid TOML and preserves values."""

    def test_number_is_a_toml_float(self) -> None:
        """Serialize numbers as TOML floats."""
        output = dumps([
            ResolvedDeclaration("count", Number(Decimal("12e2")))
        ])
        parsed = tomllib.loads(output)
        self.assertEqual(parsed["count"], 1200.0)
        self.assertIn("E", output)

    def test_normalize_leading_zeros(self) -> None:
        """Normalize source numbers into valid TOML scientific notation."""
        value = Number(Decimal("001.20E+03"))
        output = dumps([ResolvedDeclaration("amount", value)])
        self.assertIn("1.20E+3", output)
        self.assertEqual(tomllib.loads(output)["amount"], 1200.0)

    def test_string_escaping(self) -> None:
        """Escape quotes and control characters safely."""
        value = 'quote: " and newline:\nnext'
        output = dumps([ResolvedDeclaration("message", String(value))])
        parsed = tomllib.loads(output)
        self.assertEqual(parsed["message"], value)

    def test_unicode_is_preserved(self) -> None:
        """Preserve Unicode in generated TOML."""
        output = dumps([ResolvedDeclaration("title", String("Привет"))])
        self.assertIn("Привет", output)
        self.assertEqual(tomllib.loads(output)["title"], "Привет")

    def test_nested_arrays(self) -> None:
        """Serialize nested arrays as TOML arrays."""
        value = Array((
            Number(Decimal("1e0")),
            Array((String("x"), Number(Decimal("2e0")))),
        ))
        output = dumps([ResolvedDeclaration("items", value)])
        parsed = tomllib.loads(output)
        self.assertEqual(parsed["items"], [1.0, ["x", 2.0]])

    def test_empty_array(self) -> None:
        """Serialize an empty TOML array."""
        output = dumps([ResolvedDeclaration("items", Array(()))])
        self.assertEqual(tomllib.loads(output), {"items": []})

    def test_empty_document(self) -> None:
        """Serialize an empty configuration."""
        self.assertEqual(dumps([]), "")
        self.assertEqual(tomllib.loads(dumps([])), {})

    def test_multiple_keys(self) -> None:
        """Serialize multiple root-level keys."""
        values = [
            ResolvedDeclaration("first", String("one")),
            ResolvedDeclaration("second", String("two")),
        ]
        parsed = tomllib.loads(dumps(values))
        self.assertEqual(parsed, {"first": "one", "second": "two"})


if __name__ == "__main__":
    unittest.main()
