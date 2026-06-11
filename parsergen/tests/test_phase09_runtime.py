from __future__ import annotations

import unittest

from parsergen import build_from_spec
from parsergen.tests.helpers import CALCULATOR_SPEC


class Phase09RuntimeTests(unittest.TestCase):
    def test_generated_lexer_and_parser_work_together(self) -> None:
        generated = build_from_spec(CALCULATOR_SPEC)

        tokens = generated.lexer.tokenize("12 + value * (7 - 3)")
        tree = generated.parser.parse(tokens)

        self.assertEqual(tokens[0].type, "NUMBER")
        self.assertEqual(tree.symbol, "Expr")
        self.assertEqual(tree.text, "12+value*(7-3)")


if __name__ == "__main__":
    unittest.main()
