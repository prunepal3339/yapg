from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from parsergen.lexer.dfa import DFA, nfa_to_dfa
from parsergen.lexer.nfa import AcceptInfo, NFAPattern, build_combined_nfa
from parsergen.lexer.regex_parser import literal_to_regex, parse_regex
from parsergen.spec import LexerRule


@dataclass(frozen=True, slots=True)
class LexerDefinition:
    dfa: DFA
    token_names: frozenset[str]


def build_lexer_definition(rules: Iterable[LexerRule]) -> LexerDefinition:
    patterns: list[NFAPattern] = []
    token_names: set[str] = set()
    for rule in rules:
        if not rule.ignore and rule.name is None:
            msg = "Non-ignore lexer rule must have a token name"
            raise ValueError(msg)
        ast = parse_regex(rule.pattern) if rule.is_regex else literal_to_regex(rule.pattern)
        accept = AcceptInfo(rule.name, rule.priority, rule.ignore)
        patterns.append(NFAPattern(ast, accept))
        if rule.name is not None:
            token_names.add(rule.name)
    nfa = build_combined_nfa(tuple(patterns))
    return LexerDefinition(dfa=nfa_to_dfa(nfa), token_names=frozenset(token_names))
