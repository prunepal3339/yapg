from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from parsergen.grammar import Grammar
from parsergen.lr.items import LR0Item


@dataclass(frozen=True, slots=True)
class LR0Automaton:
    grammar: Grammar
    states: tuple[frozenset[LR0Item], ...]
    transitions: dict[tuple[int, str], int]


def closure_lr0(items: frozenset[LR0Item] | set[LR0Item], grammar: Grammar) -> frozenset[LR0Item]:
    result = set(items)
    changed = True
    while changed:
        changed = False
        for item in tuple(result):
            symbol = item.next_symbol(grammar)
            if symbol is None or symbol not in grammar.nonterminals:
                continue
            for production_index in grammar.production_indices_for(symbol):
                candidate = LR0Item(production_index, 0)
                if candidate not in result:
                    result.add(candidate)
                    changed = True
    return frozenset(result)


def goto_lr0(items: frozenset[LR0Item], symbol: str, grammar: Grammar) -> frozenset[LR0Item]:
    advanced = {item.advance() for item in items if item.next_symbol(grammar) == symbol}
    if not advanced:
        return frozenset()
    return closure_lr0(advanced, grammar)


def canonical_lr0_collection(grammar: Grammar) -> LR0Automaton:
    start_state = closure_lr0({LR0Item(0, 0)}, grammar)
    states: list[frozenset[LR0Item]] = [start_state]
    state_ids: dict[frozenset[LR0Item], int] = {start_state: 0}
    transitions: dict[tuple[int, str], int] = {}
    queue: deque[frozenset[LR0Item]] = deque([start_state])
    symbols = tuple(sorted(grammar.symbols()))

    while queue:
        state = queue.popleft()
        state_id = state_ids[state]
        for symbol in symbols:
            target = goto_lr0(state, symbol, grammar)
            if not target:
                continue
            target_id = state_ids.get(target)
            if target_id is None:
                target_id = len(states)
                state_ids[target] = target_id
                states.append(target)
                queue.append(target)
            transitions[(state_id, symbol)] = target_id
    return LR0Automaton(grammar, tuple(states), transitions)
