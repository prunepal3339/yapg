from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from parsergen.diagnostics import GrammarConflictError
from parsergen.grammar import EBNFTransformer, Grammar
from parsergen.lalr import build_lalr_tables
from parsergen.lexer import build_lexer_definition
from parsergen.lr import build_lr1_tables, build_slr_tables
from parsergen.runtime.lexer import Lexer
from parsergen.runtime.parser import Parser
from parsergen.spec import Specification, parse_specification

ParserMode = Literal["slr", "lr1", "lalr"]


@dataclass(frozen=True, slots=True)
class GeneratedParser:
    specification: Specification
    grammar: Grammar
    lexer: Lexer
    parser: Parser


def build_from_spec(
    text: str,
    *,
    mode: ParserMode = "lalr",
    allow_conflicts: bool = False,
) -> GeneratedParser:
    specification = parse_specification(text)
    grammar = EBNFTransformer().transform(
        specification.parser_rules,
        start_symbol=specification.start_symbol,
    )
    lexer = Lexer(build_lexer_definition(specification.lexer_rules))

    if mode == "slr":
        tables = build_slr_tables(grammar)
    elif mode == "lr1":
        tables = build_lr1_tables(grammar)
    elif mode == "lalr":
        tables = build_lalr_tables(grammar)
    else:
        msg = f"Unknown parser mode: {mode}"
        raise ValueError(msg)

    if tables.conflicts and not allow_conflicts:
        raise GrammarConflictError(tables.conflicts)
    return GeneratedParser(specification=specification, grammar=grammar, lexer=lexer, parser=Parser(tables))
