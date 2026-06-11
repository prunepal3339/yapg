"""Regex lexer generation with Thompson NFAs and DFA subset construction."""

from parsergen.lexer.dfa import DFA, nfa_to_dfa
from parsergen.lexer.generator import LexerDefinition, build_lexer_definition
from parsergen.lexer.nfa import AcceptInfo, NFA, NFAPattern, build_combined_nfa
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
from parsergen.lexer.regex_parser import RegexParser, literal_to_regex, parse_regex

__all__ = [
    "AcceptInfo",
    "DFA",
    "LexerDefinition",
    "NFA",
    "NFAPattern",
    "RegexAlt",
    "RegexCharClass",
    "RegexConcat",
    "RegexEmpty",
    "RegexLiteral",
    "RegexNode",
    "RegexOptional",
    "RegexParser",
    "RegexPlus",
    "RegexStar",
    "build_combined_nfa",
    "build_lexer_definition",
    "literal_to_regex",
    "nfa_to_dfa",
    "parse_regex",
]
