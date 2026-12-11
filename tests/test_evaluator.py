"""Compile-time constant resolution tests."""

import unittest
from decimal import Decimal

from cfg25.ast_nodes import Array, Number, String
from cfg25.errors import ConfigEvaluationError
from cfg25.evaluator import resolve_constants
from cfg25.parser import parse


class EvaluatorTests(unittest.TestCase):
    """Check constant substitution, nesting, and semantic errors."""

    def test_resolve_number_reference(self) -> None:
        """Substitute a reference to a number."""
        source = "global base = 2e1; global copy = .[base].;"
        result = resolve_constants(parse(source))
        self.assertEqual(result[1].value, Number(Decimal("2e1")))

    def test_resolve_string_reference(self) -> None:
        """Substitute a reference to a string."""
        source = "global name = q(worker); global alias = .[name].;"
        result = resolve_constants(parse(source))
        self.assertEqual(result[1].value, String("worker"))

    def test_resolve_array_reference(self) -> None:
        """Substitute a reference to an array."""
        source = (
            "global tags = <<q(a), q(b)>>; "
            "global copy = .[tags].;"
        )
        result = resolve_constants(parse(source))
        self.assertEqual(result[1].value, result[0].value)

    def test_resolve_nested_array_reference(self) -> None:
        """Resolve references inside nested arrays."""
        source = (
            "global base = <<1e0, 2e0>>; "
            "global matrix = <<.[base]., <<3e0>>>>;"
        )
        result = resolve_constants(parse(source))
        value = result[1].value
        self.assertIsInstance(value, Array)
        self.assertEqual(value.items[0], result[0].value)
        self.assertIsInstance(value.items[1], Array)

    def test_forward_reference(self) -> None:
        """Resolve a constant declared later in the source."""
        source = "global first = .[later].; global later = 8e0;"
        result = resolve_constants(parse(source))
        self.assertEqual(result[0].value, Number(Decimal("8e0")))

    def test_reject_unknown_reference(self) -> None:
        """Reject a reference to an unknown name."""
        with self.assertRaises(ConfigEvaluationError):
            resolve_constants(parse("global value = .[missing].;"))

    def test_reject_duplicate_declaration(self) -> None:
        """Reject repeated global names."""
        source = "global value = 1e0; global value = 2e0;"
        with self.assertRaises(ConfigEvaluationError):
            resolve_constants(parse(source))

    def test_reject_direct_cycle(self) -> None:
        """Reject a constant that references itself."""
        with self.assertRaises(ConfigEvaluationError):
            resolve_constants(parse("global value = .[value].;"))

    def test_reject_indirect_cycle(self) -> None:
        """Reject a cycle across multiple constants."""
        source = "global a = .[b].; global b = .[a].;"
        with self.assertRaises(ConfigEvaluationError):
            resolve_constants(parse(source))

    def test_cache_keeps_output_order(self) -> None:
        """Preserve source order after cached evaluation."""
        source = "global a = .[b].; global b = 2e0;"
        result = resolve_constants(parse(source))
        self.assertEqual([item.name for item in result], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
