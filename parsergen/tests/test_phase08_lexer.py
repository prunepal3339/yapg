from __future__ import annotations

import unittest

from parsergen.lexer import build_lexer_definition
from parsergen.runtime import Lexer
from parsergen.spec import LexerRule


class Phase08LexerTests(unittest.TestCase):
    def test_longest_match_wins_before_priority(self) -> None:
        lexer = Lexer(
            build_lexer_definition(
                (
                    LexerRule("IF", "if", is_regex=False, ignore=False, priority=0),
                    LexerRule("IDENT", "[a-z]+", is_regex=True, ignore=False, priority=1),
                    LexerRule(None, r"\s+", is_regex=True, ignore=True, priority=2),
                )
            )
        )

        tokens = lexer.tokenize("if iff")

        self.assertEqual([(token.type, token.value) for token in tokens], [("IF", "if"), ("IDENT", "iff")])

    def test_character_classes_and_ranges(self) -> None:
        lexer = Lexer(
            build_lexer_definition(
                (
                    LexerRule("WORD", "[a-zA-Z_][a-zA-Z0-9_]*", True, False, 0),
                    LexerRule("NUMBER", "[0-9]+", True, False, 1),
                    LexerRule(None, r"\s+", True, True, 2),
                )
            )
        )

        tokens = lexer.tokenize("abc_1 123")

        self.assertEqual([(token.type, token.value) for token in tokens], [("WORD", "abc_1"), ("NUMBER", "123")])


if __name__ == "__main__":
    unittest.main()
