from __future__ import annotations

from collections import defaultdict

from parsergen.grammar import Grammar
from parsergen.lr.items import LR1Item
from parsergen.lr.lr1 import LR1Automaton, build_lr1_tables_from_automaton, canonical_lr1_collection
from parsergen.lr.tables import ParseTables


def merge_lr1_states(automaton: LR1Automaton) -> LR1Automaton:
    core_to_group: dict[frozenset[tuple[int, int]], int] = {}
    old_to_new: dict[int, int] = {}
    grouped_items: list[set[LR1Item]] = []

    for state_id, state in enumerate(automaton.states):
        core = frozenset(item.core() for item in state)
        group_id = core_to_group.get(core)
        if group_id is None:
            group_id = len(grouped_items)
            core_to_group[core] = group_id
            grouped_items.append(set())
        old_to_new[state_id] = group_id
        grouped_items[group_id].update(state)

    transitions: dict[tuple[int, str], int] = {}
    nondeterministic_targets: defaultdict[tuple[int, str], set[int]] = defaultdict(set)
    for (old_source, symbol), old_target in automaton.transitions.items():
        source = old_to_new[old_source]
        target = old_to_new[old_target]
        nondeterministic_targets[(source, symbol)].add(target)

    for key, targets in nondeterministic_targets.items():
        transitions[key] = min(targets)

    return LR1Automaton(
        grammar=automaton.grammar,
        states=tuple(frozenset(items) for items in grouped_items),
        transitions=transitions,
    )


def build_lalr_tables(grammar: Grammar) -> ParseTables:
    augmented = grammar.with_augmented_start()
    lr1_automaton = canonical_lr1_collection(augmented)
    lalr_automaton = merge_lr1_states(lr1_automaton)
    return build_lr1_tables_from_automaton(lalr_automaton)
