from __future__ import annotations

import unittest

from parsergen import build_from_spec
from parsergen.diagnostics import GrammarConflictError, LexerError, ParseError
from parsergen.tests.helpers import CALCULATOR_SPEC


class Phase10DiagnosticsTests(unittest.TestCase):
    def test_lexer_reports_line_and_column(self) -> None:
        generated = build_from_spec(CALCULATOR_SPEC)

        with self.assertRaises(LexerError) as context:
            generated.lexer.tokenize("1\n@")

        self.assertIn("line 2, column 1", str(context.exception))

    def test_parser_reports_unexpected_token_and_expected_set(self) -> None:
        generated = build_from_spec(CALCULATOR_SPEC)

        with self.assertRaises(ParseError) as context:
            generated.parser.parse(generated.lexer.tokenize("1 + * 2"))

        message = str(context.exception)
        self.assertIn("Unexpected token 'STAR'", message)
        self.assertIn("NUMBER", message)

    def test_conflicts_can_raise_structured_error(self) -> None:
        with self.assertRaises(GrammarConflictError) as context:
            build_from_spec(
                r'''
                lexer {
                    NUMBER = /[0-9]+/
                    PLUS = "+"
                    ignore /\s+/
                }
                parser {
                    E ::= E PLUS E | NUMBER ;
                }
                '''
            )

        self.assertTrue(context.exception.conflicts)


if __name__ == "__main__":
    unittest.main()
