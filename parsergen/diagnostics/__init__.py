"""Diagnostics and structured errors for parsergen."""

from parsergen.diagnostics.errors import (
    Conflict,
    GrammarConflictError,
    LexerError,
    ParseError,
    ParserGenError,
    SourceLocation,
    SpecSyntaxError,
)

__all__ = [
    "Conflict",
    "GrammarConflictError",
    "LexerError",
    "ParseError",
    "ParserGenError",
    "SourceLocation",
    "SpecSyntaxError",
]
