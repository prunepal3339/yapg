from __future__ import annotations

import unittest

from parsergen.grammar import EBNFTransformer
from parsergen.spec import parse_specification
from parsergen.tests.helpers import CALCULATOR_SPEC


class Phase02EBNFTests(unittest.TestCase):
    def test_repetition_generates_helper_productions(self) -> None:
        spec = parse_specification(CALCULATOR_SPEC)
        grammar = EBNFTransformer().transform(spec.parser_rules)

        helper_names = [
            name for name in grammar.nonterminals if name.startswith("__ebnf_star")
        ]
        self.assertGreaterEqual(len(helper_names), 2)
        helper_productions = [
            production
            for production in grammar.productions
            if production.lhs in helper_names
        ]
        self.assertTrue(any(production.rhs == () for production in helper_productions))
        self.assertTrue(
            any(
                production.rhs[-1:] == (production.lhs,)
                for production in helper_productions
                if production.rhs
            )
        )

    def test_choice_and_sequence_lower_to_bnf_alternatives(self) -> None:
        spec = parse_specification(
            r"""
            lexer { A = "a" B = "b" C = "c" }
            parser { Start ::= (A | B) C ; }
            """
        )
        grammar = EBNFTransformer().transform(spec.parser_rules)
        start_bodies = {
            production.rhs
            for production in grammar.productions
            if production.lhs == "Start"
        }

        self.assertEqual(start_bodies, {("A", "C"), ("B", "C")})


if __name__ == "__main__":
    unittest.main()
