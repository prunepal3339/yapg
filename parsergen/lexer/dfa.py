from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from parsergen.lexer.nfa import EPSILON_TRANSITION, AcceptInfo, NFA


@dataclass(frozen=True, slots=True)
class DFA:
    start: int
    transitions: dict[int, dict[str, int]]
    accepts: dict[int, AcceptInfo]


def nfa_to_dfa(nfa: NFA) -> DFA:
    start_set = _epsilon_closure(nfa, frozenset({nfa.start}))
    state_ids: dict[frozenset[int], int] = {start_set: 0}
    transitions: dict[int, dict[str, int]] = {}
    accepts: dict[int, AcceptInfo] = {}
    queue: deque[frozenset[int]] = deque([start_set])
    alphabet = _alphabet(nfa)

    start_accept = _choose_accept(nfa, start_set)
    if start_accept is not None:
        accepts[0] = start_accept

    while queue:
        state_set = queue.popleft()
        state_id = state_ids[state_set]
        transitions.setdefault(state_id, {})
        for symbol in alphabet:
            moved = _move(nfa, state_set, symbol)
            if not moved:
                continue
            target_set = _epsilon_closure(nfa, moved)
            target_id = state_ids.get(target_set)
            if target_id is None:
                target_id = len(state_ids)
                state_ids[target_set] = target_id
                queue.append(target_set)
                accept = _choose_accept(nfa, target_set)
                if accept is not None:
                    accepts[target_id] = accept
            transitions[state_id][symbol] = target_id
    return DFA(start=0, transitions=transitions, accepts=accepts)


def _alphabet(nfa: NFA) -> tuple[str, ...]:
    symbols = {
        symbol
        for state_transitions in nfa.transitions.values()
        for symbol in state_transitions
        if symbol is not EPSILON_TRANSITION
    }
    return tuple(sorted(symbols))


def _epsilon_closure(nfa: NFA, states: frozenset[int]) -> frozenset[int]:
    result = set(states)
    stack = list(states)
    while stack:
        state = stack.pop()
        for target in nfa.transitions.get(state, {}).get(EPSILON_TRANSITION, set()):
            if target not in result:
                result.add(target)
                stack.append(target)
    return frozenset(result)


def _move(nfa: NFA, states: frozenset[int], symbol: str) -> frozenset[int]:
    result: set[int] = set()
    for state in states:
        result.update(nfa.transitions.get(state, {}).get(symbol, set()))
    return frozenset(result)


def _choose_accept(nfa: NFA, states: frozenset[int]) -> AcceptInfo | None:
    accepts = [nfa.accepts[state] for state in states if state in nfa.accepts]
    if not accepts:
        return None
    return min(accepts, key=lambda accept: accept.priority)
