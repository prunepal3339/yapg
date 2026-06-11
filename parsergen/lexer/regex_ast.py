from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True, slots=True)
class RegexEmpty:
    pass


@dataclass(frozen=True, slots=True)
class RegexLiteral:
    char: str


@dataclass(frozen=True, slots=True)
class RegexCharClass:
    chars: frozenset[str]


@dataclass(frozen=True, slots=True)
class RegexConcat:
    parts: tuple[RegexNode, ...]


@dataclass(frozen=True, slots=True)
class RegexAlt:
    options: tuple[RegexNode, ...]


@dataclass(frozen=True, slots=True)
class RegexStar:
    expr: RegexNode


@dataclass(frozen=True, slots=True)
class RegexPlus:
    expr: RegexNode


@dataclass(frozen=True, slots=True)
class RegexOptional:
    expr: RegexNode


RegexNode: TypeAlias = (
    RegexEmpty
    | RegexLiteral
    | RegexCharClass
    | RegexConcat
    | RegexAlt
    | RegexStar
    | RegexPlus
    | RegexOptional
)
