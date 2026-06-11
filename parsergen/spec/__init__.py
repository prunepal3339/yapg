"""Specification-language parsing."""

from parsergen.spec.ast import (
    Choice,
    Expression,
    LexerRule,
    NonTerminal,
    OneOrMore,
    Optional,
    Rule,
    Sequence,
    Specification,
    Terminal,
    ZeroOrMore,
)
from parsergen.spec.parser import SpecificationParser, parse_specification

__all__ = [
    "Choice",
    "Expression",
    "LexerRule",
    "NonTerminal",
    "OneOrMore",
    "Optional",
    "Rule",
    "Sequence",
    "Specification",
    "SpecificationParser",
    "Terminal",
    "ZeroOrMore",
    "parse_specification",
]
