from __future__ import annotations

import unittest

from parsergen.grammar import Grammar, Production
from parsergen.lr import LR0Item, canonical_lr0_collection, closure_lr0, goto_lr0


class Phase04LR0Tests(unittest.TestCase):
    def test_closure_adds_nonterminal_productions(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(Production("S", ("A",)), Production("A", ("a",))),
            terminals=frozenset({"a"}),
            nonterminals=frozenset({"S", "A"}),
        ).with_augmented_start()

        closure = closure_lr0({LR0Item(0, 0)}, grammar)

        self.assertIn(LR0Item(1, 0), closure)
        self.assertIn(LR0Item(2, 0), closure)

    def test_goto_and_canonical_collection(self) -> None:
        grammar = Grammar(
            start_symbol="S",
            productions=(Production("S", ("A",)), Production("A", ("a",))),
            terminals=frozenset({"a"}),
            nonterminals=frozenset({"S", "A"}),
        ).with_augmented_start()
        start = closure_lr0({LR0Item(0, 0)}, grammar)

        target = goto_lr0(start, "A", grammar)
        automaton = canonical_lr0_collection(grammar)

        self.assertIn(LR0Item(1, 1), target)
        self.assertGreaterEqual(len(automaton.states), 4)


if __name__ == "__main__":
    unittest.main()
