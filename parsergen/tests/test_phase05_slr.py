from __future__ import annotations

import unittest

from parsergen import build_from_spec


class Phase05SLRTests(unittest.TestCase):
    def test_slr_parser_accepts_shift_reduce_input(self) -> None:
        generated = build_from_spec(
            r'''
            lexer {
                A = "a"
                B = "b"
                ignore /\s+/
            }
            parser {
                Start ::= A Start | B ;
            }
            ''',
            mode="slr",
        )

        tokens = generated.lexer.tokenize("a a b")
        tree = generated.parser.parse(tokens)

        self.assertEqual([token.type for token in tokens], ["A", "A", "B"])
        self.assertEqual(tree.symbol, "Start")
        self.assertEqual(tree.text, "aab")


if __name__ == "__main__":
    unittest.main()
