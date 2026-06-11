from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True, slots=True)
class Terminal:
    name: str


@dataclass(frozen=True, slots=True)
class NonTerminal:
    name: str


@dataclass(frozen=True, slots=True)
class Sequence:
    elements: tuple[Expression, ...]


@dataclass(frozen=True, slots=True)
class Choice:
    options: tuple[Expression, ...]


@dataclass(frozen=True, slots=True)
class Optional:
    expr: Expression


@dataclass(frozen=True, slots=True)
class ZeroOrMore:
    expr: Expression


@dataclass(frozen=True, slots=True)
class OneOrMore:
    expr: Expression


Expression: TypeAlias = (
    Terminal | NonTerminal | Sequence | Choice | Optional | ZeroOrMore | OneOrMore
)


@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    expr: Expression


@dataclass(frozen=True, slots=True)
class LexerRule:
    name: str | None
    pattern: str
    is_regex: bool
    ignore: bool
    priority: int


@dataclass(frozen=True, slots=True)
class Specification:
    lexer_rules: tuple[LexerRule, ...]
    parser_rules: tuple[Rule, ...]

    @property
    def start_symbol(self) -> str:
        if not self.parser_rules:
            msg = "Specification has no parser rules"
            raise ValueError(msg)
        return self.parser_rules[0].name
