from __future__ import annotations

import unittest

from parsergen.spec import Choice, Sequence, Terminal, ZeroOrMore, parse_specification
from parsergen.tests.helpers import CALCULATOR_SPEC


class Phase01SpecParserTests(unittest.TestCase):
    def test_parses_lexer_and_parser_sections(self) -> None:
        spec = parse_specification(CALCULATOR_SPEC)

        self.assertEqual(spec.start_symbol, "Expr")
        self.assertEqual(len(spec.lexer_rules), 9)
        self.assertEqual(len(spec.parser_rules), 3)
        self.assertEqual(spec.lexer_rules[0].name, "NUMBER")
        self.assertTrue(spec.lexer_rules[0].is_regex)
        self.assertTrue(spec.lexer_rules[-1].ignore)

    def test_builds_ebnf_ast_nodes(self) -> None:
        spec = parse_specification(CALCULATOR_SPEC)
        expr_rule = spec.parser_rules[0]

        self.assertIsInstance(expr_rule.expr, Sequence)
        sequence = expr_rule.expr
        self.assertEqual(len(sequence.elements), 2)
        self.assertIsInstance(sequence.elements[1], ZeroOrMore)
        repeated = sequence.elements[1]
        self.assertIsInstance(repeated.expr, Sequence)
        repeated_sequence = repeated.expr
        self.assertIsInstance(repeated_sequence.elements[0], Choice)
        choice = repeated_sequence.elements[0]
        self.assertEqual(choice.options, (Terminal("PLUS"), Terminal("MINUS")))

    def test_parser_string_literals_resolve_to_lexer_tokens(self) -> None:
        spec = parse_specification(
            r"""
            lexer { PLUS = "+" NUMBER = /[0-9]+/ ignore /\s+/ }
            parser { Expr ::= NUMBER "+" NUMBER ; }
            """
        )

        expr = spec.parser_rules[0].expr
        self.assertIsInstance(expr, Sequence)
        self.assertEqual(expr.elements[1], Terminal("PLUS"))


if __name__ == "__main__":
    unittest.main()
