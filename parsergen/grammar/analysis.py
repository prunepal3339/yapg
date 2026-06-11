from __future__ import annotations

from parsergen.grammar.bnf import EPSILON, Grammar

FirstSets = dict[str, set[str]]
FollowSets = dict[str, set[str]]


def compute_first_sets(grammar: Grammar) -> FirstSets:
    first: FirstSets = {symbol: set() for symbol in grammar.nonterminals}
    for terminal in grammar.terminals:
        first[terminal] = {terminal}
    first[grammar.eof] = {grammar.eof}

    changed = True
    while changed:
        changed = False
        for production in grammar.productions:
            before = len(first[production.lhs])
            first[production.lhs].update(first_of_sequence(production.rhs, first))
            if len(first[production.lhs]) != before:
                changed = True
    return first


def first_of_sequence(symbols: tuple[str, ...], first_sets: FirstSets) -> set[str]:
    if not symbols:
        return {EPSILON}

    result: set[str] = set()
    for symbol in symbols:
        symbol_first = first_sets.get(symbol, {symbol})
        result.update(symbol_first - {EPSILON})
        if EPSILON not in symbol_first:
            return result
    result.add(EPSILON)
    return result


def compute_follow_sets(grammar: Grammar, first_sets: FirstSets | None = None) -> FollowSets:
    first = first_sets or compute_first_sets(grammar)
    follow: FollowSets = {nonterminal: set() for nonterminal in grammar.nonterminals}
    follow[grammar.start_symbol].add(grammar.eof)

    changed = True
    while changed:
        changed = False
        for production in grammar.productions:
            rhs = production.rhs
            for index, symbol in enumerate(rhs):
                if symbol not in grammar.nonterminals:
                    continue
                suffix = rhs[index + 1 :]
                suffix_first = first_of_sequence(suffix, first)
                before = len(follow[symbol])
                follow[symbol].update(suffix_first - {EPSILON})
                if EPSILON in suffix_first:
                    follow[symbol].update(follow[production.lhs])
                if len(follow[symbol]) != before:
                    changed = True
    return follow
