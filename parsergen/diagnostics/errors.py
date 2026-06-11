from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class SourceLocation:
    """A zero-based offset plus one-based line and column."""

    line: int
    column: int
    offset: int

    def display(self) -> str:
        return f"line {self.line}, column {self.column}"


class ParserGenError(Exception):
    """Base class for all parser generator errors."""


class SpecSyntaxError(ParserGenError):
    """Raised when the specification language cannot be parsed."""

    def __init__(self, message: str, location: SourceLocation) -> None:
        self.location = location
        super().__init__(f"{message} at {location.display()}")


class LexerError(ParserGenError):
    """Raised by generated lexers when no token rule matches input."""

    def __init__(self, message: str, location: SourceLocation) -> None:
        self.location = location
        super().__init__(f"{message} at {location.display()}")


class ParseError(ParserGenError):
    """Raised by generated parsers on unexpected tokens."""

    def __init__(
        self,
        token_type: str,
        token_value: str,
        line: int,
        column: int,
        expected: Iterable[str],
    ) -> None:
        self.token_type = token_type
        self.token_value = token_value
        self.line = line
        self.column = column
        self.expected = frozenset(expected)
        expected_display = ", ".join(sorted(self.expected)) or "<none>"
        super().__init__(
            f"Unexpected token {token_type!r} ({token_value!r}) at "
            f"line {line}, column {column}; expected one of: {expected_display}"
        )


@dataclass(frozen=True, slots=True)
class Conflict:
    """A parser-table conflict detected during LR table construction."""

    kind: str
    state: int
    symbol: str
    existing: str
    incoming: str

    def display(self) -> str:
        return (
            f"{self.kind} conflict in state {self.state} on {self.symbol!r}: "
            f"{self.existing} vs {self.incoming}"
        )


class GrammarConflictError(ParserGenError):
    """Raised when conflict-free parser tables are requested but not possible."""

    def __init__(self, conflicts: Iterable[Conflict]) -> None:
        self.conflicts = tuple(conflicts)
        message = "\n".join(conflict.display() for conflict in self.conflicts)
        super().__init__(message or "Grammar conflicts were detected")
