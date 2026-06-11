from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from parsergen.grammar import Grammar, compute_first_sets, first_of_sequence
from parsergen.lr.items import LR1Item
from parsergen.lr.tables import Action, ParseTables, set_action


@dataclass(frozen=True, slots=True)
class LR1Automaton:
    grammar: Grammar
    states: tuple[frozenset[LR1Item], ...]
    transitions: dict[tuple[int, str], int]


def closure_lr1(items: frozenset[LR1Item] | set[LR1Item], grammar: Grammar) -> frozenset[LR1Item]:
    first_sets = compute_first_sets(grammar)
    result = set(items)
    changed = True
    while changed:
        changed = False
        for item in tuple(result):
            production = item.production(grammar)
            symbol = item.next_symbol(grammar)
            if symbol is None or symbol not in grammar.nonterminals:
                continue
            beta = production.rhs[item.dot + 1 :]
            lookahead_sequence = beta + (item.lookahead,)
            lookaheads = first_of_sequence(lookahead_sequence, first_sets)
            for production_index in grammar.production_indices_for(symbol):
                for lookahead in lookaheads:
                    candidate = LR1Item(production_index, 0, lookahead)
                    if candidate not in result:
                        result.add(candidate)
                        changed = True
    return frozenset(result)


def goto_lr1(items: frozenset[LR1Item], symbol: str, grammar: Grammar) -> frozenset[LR1Item]:
    advanced = {item.advance() for item in items if item.next_symbol(grammar) == symbol}
    if not advanced:
        return frozenset()
    return closure_lr1(advanced, grammar)


def canonical_lr1_collection(grammar: Grammar) -> LR1Automaton:
    start_state = closure_lr1({LR1Item(0, 0, grammar.eof)}, grammar)
    states: list[frozenset[LR1Item]] = [start_state]
    state_ids: dict[frozenset[LR1Item], int] = {start_state: 0}
    transitions: dict[tuple[int, str], int] = {}
    queue: deque[frozenset[LR1Item]] = deque([start_state])
    symbols = tuple(sorted(grammar.symbols()))

    while queue:
        state = queue.popleft()
        state_id = state_ids[state]
        for symbol in symbols:
            target = goto_lr1(state, symbol, grammar)
            if not target:
                continue
            target_id = state_ids.get(target)
            if target_id is None:
                target_id = len(states)
                state_ids[target] = target_id
                states.append(target)
                queue.append(target)
            transitions[(state_id, symbol)] = target_id
    return LR1Automaton(grammar, tuple(states), transitions)


def build_lr1_tables(grammar: Grammar) -> ParseTables:
    augmented = grammar.with_augmented_start()
    automaton = canonical_lr1_collection(augmented)
    return build_lr1_tables_from_automaton(automaton)


def build_lr1_tables_from_automaton(automaton: LR1Automaton) -> ParseTables:
    grammar = automaton.grammar
    action: dict[tuple[int, str], Action] = {}
    goto: dict[tuple[int, str], int] = {}
    conflicts = []

    for state_id, state in enumerate(automaton.states):
        for item in state:
            symbol = item.next_symbol(grammar)
            if symbol is not None:
                target = automaton.transitions.get((state_id, symbol))
                if target is None:
                    continue
                if symbol in grammar.terminals:
                    set_action(action, conflicts, state_id, symbol, Action.shift(target))
                elif symbol in grammar.nonterminals:
                    goto[(state_id, symbol)] = target
                continue

            if item.production_index == 0 and item.lookahead == grammar.eof:
                set_action(action, conflicts, state_id, grammar.eof, Action.accept())
            elif item.production_index != 0:
                set_action(
                    action,
                    conflicts,
                    state_id,
                    item.lookahead,
                    Action.reduce(item.production_index),
                )

    return ParseTables(
        grammar=grammar,
        action=action,
        goto=goto,
        states=tuple(frozenset(state) for state in automaton.states),
        transitions=automaton.transitions,
        conflicts=tuple(conflicts),
    )
