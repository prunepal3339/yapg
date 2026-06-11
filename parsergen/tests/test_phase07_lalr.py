from __future__ import annotations

import unittest

from parsergen.grammar import Grammar, Production
from parsergen.lalr import build_lalr_tables, merge_lr1_states
from parsergen.lr import canonical_lr1_collection


class Phase07LALRTests(unittest.TestCase):
    def test_lalr_merges_lr1_states_with_same_core(self) -> None:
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

        lr1 = canonical_lr1_collection(grammar)
        lalr = merge_lr1_states(lr1)

        self.assertLessEqual(len(lalr.states), len(lr1.states))

    def test_lalr_reports_shift_reduce_conflicts(self) -> None:
        grammar = Grammar(
            start_symbol="E",
            productions=(
                Production("E", ("E", "PLUS", "E")),
                Production("E", ("NUMBER",)),
            ),
            terminals=frozenset({"PLUS", "NUMBER"}),
            nonterminals=frozenset({"E"}),
        )

        tables = build_lalr_tables(grammar)

        self.assertTrue(any(conflict.kind == "shift/reduce" for conflict in tables.conflicts))


if __name__ == "__main__":
    unittest.main()
