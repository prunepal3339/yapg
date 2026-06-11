from __future__ import annotations

from parsergen.grammar import Grammar, compute_first_sets, compute_follow_sets
from parsergen.lr.automata import canonical_lr0_collection
from parsergen.lr.tables import Action, ParseTables, set_action


def build_slr_tables(grammar: Grammar) -> ParseTables:
    augmented = grammar.with_augmented_start()
    automaton = canonical_lr0_collection(augmented)
    first_sets = compute_first_sets(augmented)
    follow_sets = compute_follow_sets(augmented, first_sets)
    action: dict[tuple[int, str], Action] = {}
    goto: dict[tuple[int, str], int] = {}
    conflicts = []

    for state_id, state in enumerate(automaton.states):
        for item in state:
            production = augmented.productions[item.production_index]
            symbol = item.next_symbol(augmented)
            if symbol is not None:
                target = automaton.transitions.get((state_id, symbol))
                if target is None:
                    continue
                if symbol in augmented.terminals:
                    set_action(action, conflicts, state_id, symbol, Action.shift(target))
                elif symbol in augmented.nonterminals:
                    goto[(state_id, symbol)] = target
                continue

            if item.production_index == 0:
                set_action(action, conflicts, state_id, augmented.eof, Action.accept())
            else:
                for lookahead in follow_sets[production.lhs]:
                    set_action(
                        action,
                        conflicts,
                        state_id,
                        lookahead,
                        Action.reduce(item.production_index),
                    )

    return ParseTables(
        grammar=augmented,
        action=action,
        goto=goto,
        states=tuple(frozenset(state) for state in automaton.states),
        transitions=automaton.transitions,
        conflicts=tuple(conflicts),
    )
