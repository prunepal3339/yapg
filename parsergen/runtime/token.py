from __future__ import annotations

from dataclasses import dataclass

from parsergen.grammar import EOF


@dataclass(frozen=True, slots=True)
class Token:
    type: str
    value: str
    line: int
    column: int
    end_line: int
    end_column: int
    offset: int
    end_offset: int


def eof_token_after(tokens: tuple[Token, ...]) -> Token:
    if tokens:
        last = tokens[-1]
        return Token(
            type=EOF,
            value="",
            line=last.end_line,
            column=last.end_column,
            end_line=last.end_line,
            end_column=last.end_column,
            offset=last.end_offset,
            end_offset=last.end_offset,
        )
    return Token(
        type=EOF,
        value="",
        line=1,
        column=1,
        end_line=1,
        end_column=1,
        offset=0,
        end_offset=0,
    )
