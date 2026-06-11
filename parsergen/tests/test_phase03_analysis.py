from __future__ import annotations

import unittest

from parsergen.grammar import EPSILON, Grammar, Production, compute_first_sets, compute_follow_sets


class Phase03AnalysisTests(unittest.TestCase):
    def test_first_sets_include_nullable_paths(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(
                Production("S", ("A", "B")),
                Production("A", ("a",)),
                Production("A", ()),
                Production("B", ("b",)),
            ),
            terminals=frozenset({"a", "b"}),
            nonterminals=frozenset({"S", "A", "B"}),
        )

        first = compute_first_sets(grammar)

        self.assertEqual(first["A"], {"a", EPSILON})
        self.assertEqual(first["S"], {"a", "b"})

    def test_follow_sets_propagate_suffix_and_start_eof(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(
                Production("S", ("A", "B")),
                Production("A", ("a",)),
                Production("A", ()),
                Production("B", ("b",)),
            ),
            terminals=frozenset({"a", "b"}),
            nonterminals=frozenset({"S", "A", "B"}),
        )

        first = compute_first_sets(grammar)
        follow = compute_follow_sets(grammar, first)

        self.assertEqual(follow["S"], {"$"})
        self.assertEqual(follow["A"], {"b"})
        self.assertEqual(follow["B"], {"$"})


if __name__ == "__main__":
    unittest.main()
