from __future__ import annotations

from dataclasses import dataclass, field

from parsergen.lexer.regex_ast import (
    RegexAlt,
    RegexCharClass,
    RegexConcat,
    RegexEmpty,
    RegexLiteral,
    RegexNode,
    RegexOptional,
    RegexPlus,
    RegexStar,
)

EPSILON_TRANSITION: str | None = None


@dataclass(frozen=True, slots=True)
class AcceptInfo:
    token_type: str | None
    priority: int
    ignore: bool


@dataclass(frozen=True, slots=True)
class NFAPattern:
    ast: RegexNode
    accept: AcceptInfo


@dataclass(frozen=True, slots=True)
class NFA:
    start: int
    transitions: dict[int, dict[str | None, set[int]]]
    accepts: dict[int, AcceptInfo]
    state_count: int


@dataclass(frozen=True, slots=True)
class _Fragment:
    start: int
    accept: int


@dataclass
class _NFABuilder:
    transitions: dict[int, dict[str | None, set[int]]] = field(default_factory=dict)
    accepts: dict[int, AcceptInfo] = field(default_factory=dict)
    _state_count: int = 0

    def new_state(self) -> int:
        state = self._state_count
        self._state_count += 1
        self.transitions.setdefault(state, {})
        return state

    def add_transition(self, source: int, symbol: str | None, target: int) -> None:
        self.transitions.setdefault(source, {}).setdefault(symbol, set()).add(target)

    def build(self, ast: RegexNode) -> _Fragment:
        if isinstance(ast, RegexEmpty):
            start = self.new_state()
            accept = self.new_state()
            self.add_transition(start, EPSILON_TRANSITION, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexLiteral):
            start = self.new_state()
            accept = self.new_state()
            self.add_transition(start, ast.char, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexCharClass):
            start = self.new_state()
            accept = self.new_state()
            for char in ast.chars:
                self.add_transition(start, char, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexConcat):
            if not ast.parts:
                return self.build(RegexEmpty())
            fragment = self.build(ast.parts[0])
            for part in ast.parts[1:]:
                next_fragment = self.build(part)
                self.add_transition(fragment.accept, EPSILON_TRANSITION, next_fragment.start)
                fragment = _Fragment(fragment.start, next_fragment.accept)
            return fragment
        if isinstance(ast, RegexAlt):
            start = self.new_state()
            accept = self.new_state()
            for option in ast.options:
                fragment = self.build(option)
                self.add_transition(start, EPSILON_TRANSITION, fragment.start)
                self.add_transition(fragment.accept, EPSILON_TRANSITION, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexStar):
            start = self.new_state()
            accept = self.new_state()
            fragment = self.build(ast.expr)
            self.add_transition(start, EPSILON_TRANSITION, accept)
            self.add_transition(start, EPSILON_TRANSITION, fragment.start)
            self.add_transition(fragment.accept, EPSILON_TRANSITION, fragment.start)
            self.add_transition(fragment.accept, EPSILON_TRANSITION, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexPlus):
            start = self.new_state()
            accept = self.new_state()
            fragment = self.build(ast.expr)
            self.add_transition(start, EPSILON_TRANSITION, fragment.start)
            self.add_transition(fragment.accept, EPSILON_TRANSITION, fragment.start)
            self.add_transition(fragment.accept, EPSILON_TRANSITION, accept)
            return _Fragment(start, accept)
        if isinstance(ast, RegexOptional):
            start = self.new_state()
            accept = self.new_state()
            fragment = self.build(ast.expr)
            self.add_transition(start, EPSILON_TRANSITION, accept)
            self.add_transition(start, EPSILON_TRANSITION, fragment.start)
            self.add_transition(fragment.accept, EPSILON_TRANSITION, accept)
            return _Fragment(start, accept)
        msg = f"Unsupported regex node: {ast!r}"
        raise TypeError(msg)

    def finish(self, start: int) -> NFA:
        return NFA(
            start=start,
            transitions=self.transitions,
            accepts=self.accepts,
            state_count=self._state_count,
        )


def build_combined_nfa(patterns: tuple[NFAPattern, ...]) -> NFA:
    builder = _NFABuilder()
    start = builder.new_state()
    for pattern in patterns:
        fragment = builder.build(pattern.ast)
        builder.add_transition(start, EPSILON_TRANSITION, fragment.start)
        builder.accepts[fragment.accept] = pattern.accept
    return builder.finish(start)
