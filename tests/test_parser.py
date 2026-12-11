"""Parser tests for every syntax construction in Variant 25."""

import unittest
from decimal import Decimal

from cfg25.ast_nodes import Array, Declaration, Number, Reference, String
from cfg25.errors import ConfigSyntaxError
from cfg25.parser import parse


class ParserTests(unittest.TestCase):
    """Check token forms, nesting, comments, and syntax failures."""

    def test_scientific_numbers(self) -> None:
        """Accept the scientific number forms from the task."""
        declarations = parse(
            "global a = 1e3; global b = -1.25E-2;"
        )
        self.assertEqual(declarations[0].value, Number(Decimal("1e3")))
        self.assertEqual(declarations[1].value, Number(Decimal("-1.25e-2")))

    def test_number_with_empty_fraction(self) -> None:
        """Accept a mantissa with a trailing point."""
        declaration = parse("global amount = 12.e+2;")[0]
        self.assertEqual(declaration.value, Number(Decimal("12e2")))

    def test_string_value(self) -> None:
        """Parse a q(...) string with Unicode text."""
        declaration = parse("global title = q(Привет, мир);")[0]
        self.assertEqual(declaration.value, String("Привет, мир"))

    def test_string_escapes(self) -> None:
        """Decode supported escape sequences in strings."""
        declaration = parse(r"global title = q(line\nnext\));")[0]
        self.assertEqual(declaration.value, String("line\nnext)"))

    def test_reject_empty_array(self) -> None:
        """Require at least one value in an array."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global items = <<>>;")

    def test_array_with_multiple_values(self) -> None:
        """Parse a mixed array of values."""
        declaration = parse(
            "global items = << 1e0, q(two), -3.5e+1 >>;"
        )[0]
        self.assertIsInstance(declaration.value, Array)
        self.assertEqual(len(declaration.value.items), 3)

    def test_nested_arrays(self) -> None:
        """Parse arrays nested inside arrays."""
        declaration = parse(
            "global matrix = << <<1e0, 2e0>>, <<3e0>> >>;"
        )[0]
        outer = declaration.value
        self.assertIsInstance(outer, Array)
        self.assertEqual(len(outer.items), 2)
        self.assertIsInstance(outer.items[0], Array)

    def test_reference(self) -> None:
        """Parse a reference to a named constant."""
        declaration = parse("global copy = .[origin].;")[0]
        self.assertEqual(declaration.value, Reference("origin", 1, 17))

    def test_name_can_contain_digits(self) -> None:
        """Allow digits after the first name character."""
        declaration = parse("global service2 = q(api);")[0]
        self.assertEqual(declaration.name, "service2")

    def test_line_comment(self) -> None:
        """Ignore a comment through the end of its line."""
        source = '" comment\nglobal value = 1e0;'
        self.assertEqual(len(parse(source)), 1)

    def test_block_comment(self) -> None:
        """Ignore a multi-line block comment."""
        source = "|# first\nsecond #| global value = 1e0;"
        self.assertEqual(len(parse(source)), 1)

    def test_comments_between_values(self) -> None:
        """Ignore comments inside an array."""
        source = (
            "global values = <<1e0, |# middle #| 2e0>>;"
        )
        self.assertEqual(len(parse(source)), 1)

    def test_multiple_declarations(self) -> None:
        """Parse consecutive global declarations."""
        source = "global a = 1e0; global b = q(two);"
        self.assertEqual(len(parse(source)), 2)

    def test_empty_document(self) -> None:
        """Accept an empty source document."""
        self.assertEqual(parse("  |# empty #|  "), [])

    def test_reject_integer_without_exponent(self) -> None:
        """Reject integers without an exponent."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global value = 10;")

    def test_reject_decimal_without_exponent(self) -> None:
        """Reject decimals without an exponent."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global value = 3.14;")

    def test_reject_name_starting_with_digit(self) -> None:
        """Reject names that start with a digit."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global 1name = 1e0;")

    def test_reject_name_starting_with_underscore(self) -> None:
        """Reject names outside the name rule."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global _name = 1e0;")

    def test_reject_missing_semicolon(self) -> None:
        """Require a semicolon after a declaration."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global value = 1e0")

    def test_reject_trailing_array_comma(self) -> None:
        """Reject a trailing comma in an array."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global values = <<1e0,>>;")

    def test_reject_unclosed_array(self) -> None:
        """Reject an array without its closing delimiter."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global values = <<1e0;")

    def test_reject_unclosed_string(self) -> None:
        """Reject a string without its closing parenthesis."""
        with self.assertRaises(ConfigSyntaxError):
            parse("global title = q(open;")

    def test_reject_unclosed_block_comment(self) -> None:
        """Reject a block comment without its end marker."""
        with self.assertRaises(ConfigSyntaxError):
            parse("|# not closed\nglobal a = 1e0;")

    def test_source_location_is_recorded(self) -> None:
        """Keep declaration source coordinates."""
        declaration = parse("\nglobal value = .[missing].;")[0]
        self.assertIsInstance(declaration, Declaration)
        self.assertEqual(declaration.line, 2)
        self.assertEqual(declaration.column, 8)


if __name__ == "__main__":
    unittest.main()
