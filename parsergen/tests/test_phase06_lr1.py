from __future__ import annotations

import unittest

from parsergen.grammar import Grammar, Production
from parsergen.lr import LR1Item, build_lr1_tables, closure_lr1


class Phase06LR1Tests(unittest.TestCase):
    def test_lr1_closure_propagates_first_beta_lookaheads(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(
                Production("S", ("C", "C")),
                Production("C", ("c", "C")),
                Production("C", ("d",)),
            ),
            terminals=frozenset({"c", "d"}),
            nonterminals=frozenset({"S", "C"}),
        ).with_augmented_start()

        closure = closure_lr1({LR1Item(0, 0, grammar.eof)}, grammar)
        c_lookaheads = {
            item.lookahead
            for item in closure
            if item.production(grammar).lhs == "C" and item.dot == 0
        }

        self.assertGreaterEqual(c_lookaheads, {"c", "d"})

    def test_lr1_tables_are_conflict_free_for_lr1_grammar(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(
                Production("S", ("C", "C")),
                Production("C", ("c", "C")),
                Production("C", ("d",)),
            ),
            terminals=frozenset({"c", "d"}),
            nonterminals=frozenset({"S", "C"}),
        )

        tables = build_lr1_tables(grammar)

        self.assertFalse(tables.conflicts)
        self.assertTrue(tables.action)


if __name__ == "__main__":
    unittest.main()
